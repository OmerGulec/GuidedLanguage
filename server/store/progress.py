"""What each finished study day came to, kept so that it is worked out once (005)."""

import sqlite3
from collections.abc import Iterable
from datetime import date

from store.database import transaction


def has_day(db: sqlite3.Connection, account: int, day: date, basis: str) -> bool:
    """Whether the day is kept and was worked out from the same as now."""
    row = db.execute(
        "SELECT 1 FROM progress WHERE account = ? AND day = ? AND basis = ?",
        (account, day.isoformat(), basis),
    ).fetchone()
    return row is not None


def write_days(db: sqlite3.Connection, days: Iterable[tuple[int, date, str, str]]) -> None:
    """Each account's day with its basis and its value, in place of what was kept of it."""
    rows = [(account, day.isoformat(), basis, value) for account, day, basis, value in days]
    with transaction(db):
        db.executemany("INSERT OR REPLACE INTO progress VALUES (?, ?, ?, ?)", rows)


def read_days(db: sqlite3.Connection, account: int, first: date, before: date) -> list[str]:
    """The values of the days kept from the first one on, in order."""
    rows = db.execute(
        "SELECT value FROM progress WHERE account = ? AND day >= ? AND day < ? ORDER BY day",
        (account, first.isoformat(), before.isoformat()),
    )
    return [value for (value,) in rows]
