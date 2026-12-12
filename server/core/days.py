from datetime import date, datetime, time, timedelta

from core.settings import Settings


def study_day(at: datetime, settings: Settings) -> date:
    local = at.astimezone(settings.zone)
    return (local - timedelta(hours=settings.day_start_hour)).date()


def end_of(day: date, settings: Settings) -> datetime:
    return datetime.combine(
        day + timedelta(days=1), time(settings.day_start_hour), tzinfo=settings.zone
    )


def next_boundary(at: datetime, settings: Settings) -> datetime:
    return end_of(study_day(at, settings), settings)
