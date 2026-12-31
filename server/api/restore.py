"""Puts a saved copy of a learner's answers into an account:
`uv run python -m api.restore EMAIL FILE`. Events have ids, so doing it twice changes nothing
(013), and settings are taken only where the learner has not changed any in the account."""

import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import assert_never

from pydantic import ValidationError

import console
from api.copies import Copy
from api.settings import as_made
from store.accounts import account_by_email
from store.database import open_database
from store.events import write_stored
from store.paths import USERS
from store.settings import read_settings, write_settings


@dataclass(frozen=True, slots=True)
class Restored:
    added: int
    # In the account before, so left as they were.
    already: int
    settings: bool


@dataclass(frozen=True, slots=True)
class NoAccount:
    pass


def restore(db: sqlite3.Connection, email: str, copy: Copy) -> Restored | NoAccount:
    account = account_by_email(db, email)
    if account is None:
        return NoAccount()
    added = write_stored(db, account, copy.events)
    taken = copy.settings is not None and as_made(read_settings(db, account))
    if copy.settings is not None and taken:
        write_settings(db, account, copy.settings.model_dump_json())
    return Restored(added, len(copy.events) - added, taken)


def main(email: str, file: Path) -> None:
    try:
        copy = Copy.model_validate_json(file.read_bytes())
    except ValidationError as error:
        sys.exit(f"{file} is no copy this version of the app can read: {error.errors()[0]['msg']}")
    result = restore(open_database(USERS), email, copy)
    match result:
        case Restored(added=added, already=already, settings=settings):
            print(f"{added} events put back, {already} already there")
            print("settings put back" if settings else "settings left as they were")
        case NoAccount():
            sys.exit(f"no account has {email}; make one with python -m api.accounts")
        case _:
            assert_never(result)


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case [email, file]:
            main(email, Path(file))
        case _:
            sys.exit("usage: python -m api.restore EMAIL FILE")
