import sqlite3
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest

from api.learners import Learners, not_undone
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


def test_the_morning_is_all_that_came_before_the_day_whatever_order_it_arrives_in(
    db: sqlite3.Connection,
) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    learners = Learners(lambda: db, GAPS)
    today = 5

    def arrive(*events: Event) -> None:
        append(db, owner, events, at(9, 9))
        everything = not_undone(event for _, event in history(db, owner))
        for day in (today, today + 1):
            morning = learners.kept(owner, TOKYO).morning(at(day, 9).date())
            earlier = [e for e in everything if e.at < at(day, TOKYO.day_start_hour)]
            assert morning.state == derive(earlier, TOKYO, GAPS)
            assert morning.events == tuple(e for e in everything if e not in earlier)

    def answered(id: str, day: int, hour: int, passed: bool = True) -> Event:
        return Event(id, at(day, hour), "ours", Reviewed(CARD, passed, method="self"))

    arrive(Event("met", at(1, 8), "ours", Introduced("w:1", "new")), answered("e1", 1, 9))
    # Several days at once, as from a device that was offline, then more of the last of them.
    arrive(answered("e3", 3, 9), answered("e4", 4, 9), answered("e5", today, 9, passed=False))
    arrive(answered("e6", today, 10))
    # Before the day starts it is still the day before.
    arrive(answered("late", today, TOKYO.day_start_hour - 1, passed=False))
    arrive(Event("undo", at(today, 11), "ours", Retracted("e5")))
    arrive(Event("undo late", at(today, 12), "ours", Retracted("late")))
    arrive(answered("e7", today, 13))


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
