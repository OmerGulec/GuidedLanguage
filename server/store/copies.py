"""When each account last saved a copy of its answers (005)."""

import sqlite3
from datetime import datetime


def record_copy(db: sqlite3.Connection, account: int, saved: datetime) -> None:
    db.execute(
        "INSERT INTO copies VALUES (?, ?)"
        " ON CONFLICT (account) DO UPDATE SET saved = excluded.saved",
        (account, saved.isoformat()),
    )


def last_copy(db: sqlite3.Connection, account: int) -> datetime | None:
    row = db.execute("SELECT saved FROM copies WHERE account = ?", (account,)).fetchone()
    return None if row is None else datetime.fromisoformat(row[0])
