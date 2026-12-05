from datetime import UTC, datetime, timedelta

from core.days import study_day
from core.events import Marked
from core.settings import Settings
from tests.dev import ending_yesterday
from tests.history import event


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
