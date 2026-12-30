"""Each account's learning history (013)."""

import json
import sqlite3
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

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


@dataclass(frozen=True, slots=True)
class StoredEvent:
    id: str
    at: str
    arrived: str
    origin: str
    # The shape it was written in, which also says by which rules it is replayed (013).
    version: int
    kind: str
    payload: dict[str, Any]


@dataclass(frozen=True, slots=True)
class Answers:
    """How many reviews were answered, and how many of them an import brought along."""

    total: int
    brought_along: int


def append(db: sqlite3.Connection, account: int, events: Iterable[Event], arrived: datetime) -> int:
    """Add events, ignoring any whose id the account already has; returns how many were new."""
    return write_stored(
        db,
        account,
        (
            StoredEvent(
                e.id,
                e.at.isoformat(),
                arrived.isoformat(),
                e.origin,
                VERSION,
                type(e.payload).__name__,
                asdict(e.payload),
            )
            for e in events
        ),
    )


def write_stored(db: sqlite3.Connection, account: int, events: Iterable[StoredEvent]) -> int:
    """Add events in the shape they were stored in, ignoring any whose id the account already has;
    returns how many were new."""
    rows = [
        (
            account,
            e.id,
            e.at,
            e.arrived,
            e.origin,
            e.version,
            e.kind,
            json.dumps(e.payload, ensure_ascii=False),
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


def read_stored(db: sqlite3.Connection, account: int) -> list[StoredEvent]:
    """In the order they arrived in."""
    rows = db.execute(
        "SELECT id, at, arrived, origin, version, kind, payload FROM events"
        " WHERE account = ? ORDER BY sequence",
        (account,),
    )
    return [StoredEvent(*row, payload=json.loads(payload)) for *row, payload in rows]


def readable(event: StoredEvent) -> bool:
    """Whether it is one this version of the app wrote or an earlier one did."""
    if event.version > VERSION or event.kind not in _ADAPTERS:
        return False
    try:
        instants = datetime.fromisoformat(event.at), datetime.fromisoformat(event.arrived)
        _ADAPTERS[event.kind].validate_python(event.payload)
    except ValueError:
        return False
    return all(instant.tzinfo is not None for instant in instants)


def count_answers(db: sqlite3.Connection, account: int) -> Answers:
    """Those undone do not count."""
    total, brought_along = db.execute(
        "SELECT COUNT(*), COALESCE(SUM(json_extract(payload, '$.method') = 'import'), 0)"
        " FROM events WHERE account = :account AND kind = 'Reviewed' AND id NOT IN"
        " (SELECT json_extract(payload, '$.event') FROM events"
        " WHERE account = :account AND kind = 'Retracted')",
        {"account": account},
    ).fetchone()
    return Answers(total, brought_along)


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
