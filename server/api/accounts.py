"""An account from the command line: `uv run python -m api.accounts EMAIL` asks for a password twice
and makes the account, or gives one that is there a new password, since the app sends no mail.
Accounts are made on the first screen too (docs/start.md)."""

import sqlite3
import sys
from collections.abc import Callable
from datetime import datetime
from getpass import getpass
from typing import Literal

import console
from api.app import now
from store.accounts import account_by_email, create_account, set_password
from store.database import open_database
from store.paths import USERS


def new_password(ask: Callable[[str], str]) -> str | None:
    """The password, when typed twice the same; None when empty or the two differ. Nothing
    shows as it is typed."""
    password = ask("Password: ")
    if not password or ask("Again: ") != password:
        return None
    return password


def keep(
    db: sqlite3.Connection, email: str, password: str, at: datetime
) -> Literal["made", "changed"]:
    """The account with this password, made where there is none."""
    account = account_by_email(db, email)
    if account is None:
        create_account(db, email, password, at)
        return "made"
    set_password(db, account, password)
    return "changed"


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case [email]:
            db = open_database(USERS)
            there = account_by_email(db, email) is not None
            print(
                f"{email} has an account: its new password" if there else f"a new account, {email}"
            )
            password = new_password(getpass)
            if password is None:
                raise SystemExit("nothing changed: the password was empty or the two differed")
            match keep(db, email, password, now()):
                case "made":
                    print("the account is made")
                case "changed":
                    print("the password is changed; sign in again on every device")
        case _:
            raise SystemExit("usage: api.accounts EMAIL")
