import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

import pytest

from api.learners import DayEnded, Learners, not_undone
from core.events import Event, Introduced, Payload, Retracted, Reviewed
from core.state import State, derive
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


def test_an_undo_today_derives_the_day_again_and_not_the_years_before(
    db: sqlite3.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    learners, read_from = Learners(lambda: db, GAPS), list[int]()

    def watched(db: sqlite3.Connection, account: int, after: int = 0) -> list[tuple[int, Event]]:
        read_from.append(after)
        return history(db, account, after)

    monkeypatch.setattr("api.learners.history", watched)

    def arrive(*events: Event) -> None:
        append(db, owner, events, at(9, 9))
        held, afresh = learners.kept(owner, TOKYO), Learners(lambda: db, GAPS).kept(owner, TOKYO)
        assert replace(held, before=None) == replace(afresh, before=None)
        # The second is the one derived afresh.
        derived.append(read_from[-2] == 0)

    def answered(id: str, day: int, hour: int) -> Event:
        return Event(id, at(day, hour), "ours", Reviewed(CARD, passed=False, method="self"))

    derived: list[bool] = []
    arrive(Event("met", at(1, 8), "ours", Introduced("w:1", "new")), answered("e1", 1, 9))
    arrive(answered("e5", 5, 9), answered("e6", 5, 10))
    arrive(Event("undo", at(5, 11), "ours", Retracted("e6")))
    arrive(answered("earlier today", 5, 8))
    arrive(Event("undo the first", at(5, 12), "ours", Retracted("e5")))
    assert derived == [True, False, False, False, False]

    # What changes the days before can't be told from today alone.
    arrive(Event("undo another day", at(5, 13), "ours", Retracted("e1")))
    arrive(answered("late", 3, 9))
    assert derived[-2:] == [True, True]


def test_the_eve_of_the_first_day_here_is_told_though_an_import_has_events_of_that_day(
    db: sqlite3.Connection,
) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    told: list[tuple[date, date, State]] = []

    @contextmanager
    def recording(account: int) -> Generator[DayEnded]:
        yield lambda kept, first, until: told.append((first, until, kept.state))

    def days_told(learners: Learners) -> list[tuple[date, date, State]]:
        told.clear()
        learners.kept(owner, TOKYO)
        return [*told]

    def reviewed(id: str, day: int, hour: int, method: Literal["choice", "import"]) -> Event:
        return Event(id, at(day, hour), "ours", Reviewed(CARD, passed=True, method=method))

    learners = Learners(lambda: db, GAPS, recording)
    append(db, owner, [reviewed("brought", 2, 8, "import")], at(2, 8))
    assert days_told(learners) == []
    append(db, owner, [reviewed("first", 2, 9, "choice")], at(2, 9))
    eve = days_told(learners)
    assert eve == days_told(Learners(lambda: db, GAPS, recording)) and len(eve) == 1


def test_the_first_day_here_moves_when_what_was_done_on_it_is_undone(
    db: sqlite3.Connection,
) -> None:
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    assert owner is not None
    brought = Event("brought", at(1, 8), "renshuu", Reviewed(CARD, passed=True, method="import"))
    first = Event("first", at(2, 9), "ours", Reviewed(CARD, passed=True, method="choice"))
    append(db, owner, [brought, first], at(2, 9))
    learners = Learners(lambda: db, GAPS)
    assert learners.kept(owner, TOKYO).first == at(2, 9).date()

    # The undo is then the first thing done here.
    append(db, owner, [Event("undo", at(3, 9), "ours", Retracted("first"))], at(3, 9))
    afresh = Learners(lambda: db, GAPS).kept(owner, TOKYO)
    assert learners.kept(owner, TOKYO).first == afresh.first == at(3, 9).date()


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
