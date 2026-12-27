import sqlite3
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest

from api.learners import Learners
from core.events import Event, Introduced, Payload, Retracted, Reviewed
from core.state import derive
from store.accounts import create_account
from store.database import open_database
from store.events import append, history
from tests.history import TOKYO, at

CARD = "w:1@分かる/recognize"
GAPS = {"w:1"}


@pytest.fixture
def db(tmp_path: Path) -> sqlite3.Connection:
    return open_database(tmp_path / "users.sqlite")


def test_the_kept_state_always_equals_deriving_the_whole_history(db: sqlite3.Connection) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    learners = Learners(lambda: db, GAPS)
    count = 0

    def add(day: int, payload: Payload) -> None:
        nonlocal count
        count += 1
        when = at(day, 9) + timedelta(minutes=count)
        append(db, owner, [Event(f"e{count}", when, "ours", payload)], at(9, 9))
        everything = [event for _, event in history(db, owner)]
        assert learners.state(owner, TOKYO) == derive(everything, TOKYO, GAPS)

    add(1, Introduced("w:1", "new"))
    add(1, Reviewed(CARD, passed=True, method="self"))
    add(3, Reviewed(CARD, passed=True, method="self"))
    add(2, Reviewed(CARD, passed=False, method="self"))
    add(4, Reviewed(CARD, passed=True, method="self"))
    add(4, Retracted("e5"))
    add(5, Reviewed(CARD, passed=True, method="self"))
    add(20, Reviewed(CARD, passed=True, method="self"))
    # Away for long now, which the words that can be typed are not.
    add(80, Reviewed(CARD, passed=True, method="self"))
    assert learners.state(owner, TOKYO) != derive([e for _, e in history(db, owner)], TOKYO)

    later_day = replace(TOKYO, day_start_hour=TOKYO.day_start_hour + 6)
    everything = [event for _, event in history(db, owner)]
    assert learners.state(owner, later_day) == derive(everything, later_day, GAPS)
    assert learners.state(owner, later_day) != derive(everything, TOKYO, GAPS)


def test_an_answer_stored_before_words_were_typed_keeps_the_date_it_set(
    db: sqlite3.Connection,
) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    learners = Learners(lambda: db, GAPS)
    days = (1, 2, 6, 20, 70)
    answers = [Event(f"e{d}", at(d, 9), "ours", Reviewed(CARD, True, "choice")) for d in days]
    append(db, owner, answers, at(70, 9))
    limited = learners.state(owner, TOKYO).cards[CARD]
    assert limited.due < limited.memory.due

    db.execute("UPDATE events SET version = 1")
    before = Learners(lambda: db, GAPS).state(owner, TOKYO).cards[CARD]
    assert before.due == before.memory.due == limited.memory.due
