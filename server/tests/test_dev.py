import os
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from core.days import study_day
from core.events import Event, Marked
from core.settings import Settings
from store.accounts import account_of, sign_in
from store.database import open_database
from store.events import history
from tests.dev import EMAIL, LEARNERS, PASSWORD, ending_yesterday, fingerprint, learner_database
from tests.history import event
from tests.packs import FIXTURE
from tests.server import NOW

LEARNER = "second-day"


def test_a_history_ends_on_the_study_day_before_today_even_before_the_day_starts() -> None:
    settings = Settings()
    # Past midnight but before the day starts: the study day is still the 4th.
    early = datetime(2026, 12, 5, settings.day_start_hour - 1, tzinfo=UTC)
    history = [
        event(datetime(2026, 11, 19, 22, tzinfo=UTC), Marked("w:1", "known", "hand")),
        event(datetime(2026, 11, 20, 10, tzinfo=UTC), Marked("w:2", "known", "hand")),
    ]

    moved = ending_yesterday(history, early, settings)

    assert study_day(moved[-1].at, settings) == study_day(early, settings) - timedelta(days=1)
    assert moved[1].at - moved[0].at == history[1].at - history[0].at


def test_a_learner_is_simulated_once_while_the_pack_and_the_code_stay_the_same(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = events_in(learner_database(LEARNER, FIXTURE, tmp_path, NOW))

    def simulated_again(*_: object) -> None:
        raise AssertionError("simulated again")

    monkeypatch.setitem(LEARNERS, LEARNER, simulated_again)
    again = events_in(learner_database(LEARNER, FIXTURE, tmp_path, NOW))

    assert first
    assert again == first


def test_another_pack_or_learner_is_simulated_anew(tmp_path: Path) -> None:
    pack = tmp_path / "pack.sqlite"
    pack.write_bytes(b"pack")
    kept = fingerprint(LEARNER, pack)

    rebuilt = pack.stat().st_mtime + 1
    os.utime(pack, (rebuilt, rebuilt))

    assert fingerprint(LEARNER, pack) != kept
    assert fingerprint("three-months", pack) != fingerprint(LEARNER, pack)


def events_in(path: Path) -> list[Event]:
    with closing(open_database(path)) as db:
        token = sign_in(db, EMAIL, PASSWORD, NOW)
        account = None if token is None else account_of(db, token, NOW)
        assert account is not None
        return [found for _, found in history(db, account)]
