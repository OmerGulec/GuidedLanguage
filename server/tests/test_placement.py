import sqlite3
from pathlib import Path

import pytest

from api.placement import MarkedKnown, NoAccount, NotGrammar, mark_known
from core.settings import Settings
from core.state import derive
from store.accounts import create_account
from store.database import open_database
from store.events import history
from store.pack import read_grammar
from tests.history import at
from tests.packs import FIXTURE

EMAIL = "owner@example.com"


@pytest.fixture
def db(tmp_path: Path) -> sqlite3.Connection:
    return open_database(tmp_path / "users.sqlite")


def test_named_uses_and_formations_are_marked_known_by_hand_once_and_systems_never(
    db: sqlite3.Connection,
) -> None:
    other = create_account(db, "other@example.com", "password", at(1, 9))
    owner = create_account(db, EMAIL, "password", at(1, 9))
    assert owner is not None and other is not None
    grammar = read_grammar(FIXTURE)

    named = ["da", "masu-stem", "adjective-classes", "da"]
    first = mark_known(db, EMAIL, named, grammar, at(1, 9))
    again = mark_known(db, EMAIL, ["da"], grammar, at(5, 9))

    assert first == MarkedKnown(added=2, already=0, systems=["adjective-classes"])
    assert again == MarkedKnown(added=0, already=1, systems=[])
    state = derive([event for _, event in history(db, owner)], Settings())
    marks = {item: (mark.reason, mark.at) for item, mark in state.marks.items()}
    assert marks == {"da": ("hand", at(1, 9)), "masu-stem": ("hand", at(1, 9))}
    assert history(db, other) == []


def test_nothing_is_marked_when_a_name_is_not_grammar_or_no_account_has_the_email(
    db: sqlite3.Connection,
) -> None:
    owner = create_account(db, EMAIL, "password", at(1, 9))
    assert owner is not None
    grammar = read_grammar(FIXTURE)

    strangers = mark_known(db, EMAIL, ["da", "w:1198180", "dda"], grammar, at(1, 9))
    nobody = mark_known(db, "nobody@example.com", ["da"], grammar, at(1, 9))

    assert strangers == NotGrammar(["w:1198180", "dda"])
    assert nobody == NoAccount()
    assert history(db, owner) == []
