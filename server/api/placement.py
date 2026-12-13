"""Grammar a learner already reads, marked known by hand (014):
`uv run python -m api.placement EMAIL ITEM...` names the items by id."""

import sqlite3
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import assert_never

import console
from api.app import now
from api.events import ORIGIN
from core.events import Event, Marked
from core.pack import GrammarItem
from store.accounts import account_by_email
from store.database import open_database
from store.events import append
from store.pack import read_grammar
from store.paths import PACK, USERS


@dataclass(frozen=True, slots=True)
class MarkedKnown:
    added: int
    # Named before, so not marked again.
    already: int
    # A system is always known (009), so it is never marked.
    systems: list[str]


@dataclass(frozen=True, slots=True)
class NotGrammar:
    items: list[str]


@dataclass(frozen=True, slots=True)
class NoAccount:
    pass


def mark_known(
    db: sqlite3.Connection,
    email: str,
    items: Sequence[str],
    grammar: Mapping[str, GrammarItem],
    at: datetime,
) -> MarkedKnown | NotGrammar | NoAccount:
    """Every grammar use and formation named, Marked known by hand; nothing at all if any item
    is not grammar. Each item's mark has one id, so naming it again adds nothing."""
    strangers = [item for item in items if item not in grammar]
    if strangers:
        return NotGrammar(strangers)
    account = account_by_email(db, email)
    if account is None:
        return NoAccount()

    named = list(dict.fromkeys(items))
    systems = [item for item in named if grammar[item].kind == "system"]
    marks = [
        Event(f"marked-known/{item}", at, ORIGIN, Marked(item, "known", "hand"))
        for item in named
        if item not in systems
    ]
    added = append(db, account, marks, at)
    return MarkedKnown(added, len(marks) - added, systems)


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case [email, *items] if items:
            result = mark_known(open_database(USERS), email, items, read_grammar(PACK), now())
        case _:
            sys.exit("usage: python -m api.placement EMAIL ITEM...")
    match result:
        case MarkedKnown(added=added, already=already, systems=systems):
            print(f"{added} marked known, {already} already were")
            if systems:
                print("always known, so not marked:", ", ".join(systems))
        case NotGrammar(items=strangers):
            sys.exit(f"not grammar in the pack, so nothing marked: {', '.join(strangers)}")
        case NoAccount():
            sys.exit(f"no account has {email}; make one with python -m api.accounts")
        case _:
            assert_never(result)
