"""Each account's learning history (013)."""

import json
import sqlite3
from collections.abc import Iterable
from dataclasses import asdict
from datetime import datetime

from pydantic import TypeAdapter

from core.events import (
    Chosen,
    Event,
    Exercised,
    Introduced,
    LookedUp,
    Marked,
    Missed,
    Payload,
    Read,
    Retracted,
    Reviewed,
    Skipped,
    Unchosen,
)
from store.database import transaction

# The shape events are written in; older shapes are upgraded when read.
VERSION = 2
# Answers of earlier versions are from before a word had to be typed ahead of a long interval, and
# keep the dates they set (013).
FIRST_TO_LIMIT_INTERVALS = 2
_KINDS: tuple[type[Payload], ...] = (
    Introduced,
    Reviewed,
    LookedUp,
    Read,
    Exercised,
    Missed,
    Skipped,
    Chosen,
    Unchosen,
    Marked,
    Retracted,
)
_ADAPTERS = {kind.__name__: TypeAdapter[Payload](kind) for kind in _KINDS}


def append(db: sqlite3.Connection, account: int, events: Iterable[Event], arrived: datetime) -> int:
    """Add events, ignoring any whose id the account already has; returns how many were new."""
    rows = [
        (
            account,
            e.id,
            e.at.isoformat(),
            arrived.isoformat(),
            e.origin,
            VERSION,
            type(e.payload).__name__,
            json.dumps(asdict(e.payload), ensure_ascii=False),
        )
        for e in events
    ]
    with transaction(db):
        before = db.total_changes
        db.executemany(
            "INSERT OR IGNORE INTO events"
            " (account, id, at, arrived, origin, version, kind, payload)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            rows,
        )
        return db.total_changes - before


def history(db: sqlite3.Connection, account: int, after: int = 0) -> list[tuple[int, Event]]:
    """The account's events after a sequence number, each with its own, in arrival order."""
    rows = db.execute(
        "SELECT sequence, id, at, origin, version, kind, payload FROM events"
        " WHERE account = ? AND sequence > ? ORDER BY sequence",
        (account, after),
    )
    return [
        (
            sequence,
            Event(
                id,
                datetime.fromisoformat(at),
                origin,
                _ADAPTERS[kind].validate_json(payload),
                limits_intervals=version >= FIRST_TO_LIMIT_INTERVALS,
            ),
        )
        for sequence, id, at, origin, version, kind, payload in rows
    ]


def reads_wrong(db: sqlite3.Connection) -> dict[str, int]:
    """The texts learners said read wrong, each with how many of them said so, for the next
    cleaning of its source; a skip undone does not count."""
    rows = db.execute(
        "SELECT json_extract(s.payload, '$.text'), COUNT(DISTINCT s.account) FROM events s"
        " WHERE s.kind = 'Skipped' AND json_extract(s.payload, '$.reason') = 'reads-wrong'"
        " AND NOT EXISTS (SELECT 1 FROM events r WHERE r.account = s.account"
        " AND r.kind = 'Retracted' AND json_extract(r.payload, '$.event') = s.id)"
        " GROUP BY 1"
    )
    return dict(rows.fetchall())
