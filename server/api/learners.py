"""Each learner's state, kept in memory so a request does not replay their whole history."""

import sqlite3
import threading
from collections.abc import Callable, Iterable, Sequence, Set
from dataclasses import dataclass, replace
from datetime import date, datetime

from core.days import study_day
from core.events import Event, Retracted
from core.settings import Settings
from core.state import EMPTY, State, advance
from store.events import history


@dataclass(frozen=True, slots=True)
class Morning:
    """A learner as a study day began, and what happened on it since, in order."""

    state: State
    events: tuple[Event, ...]


@dataclass(frozen=True, slots=True)
class Kept:
    state: State
    # Derivation applies the current settings to the whole history (013).
    settings: Settings
    # The last event applied, in arrival order and in replay order; None before any.
    sequence: int
    latest: tuple[datetime, str] | None
    # The study day of the last event, and how that day began.
    day: date | None
    began: Morning

    def morning(self, day: date) -> Morning:
        if self.day is None or self.day < day:
            return Morning(self.state, ())
        return self.began


class Learners:
    def __init__(self, db: Callable[[], sqlite3.Connection], gaps: Set[str]) -> None:
        """`gaps` names the words that have a sentence to be typed into."""
        self._db = db
        self._gaps = gaps
        self._held: dict[int, Kept] = {}
        self._lock = threading.Lock()

    def state(self, account: int, settings: Settings) -> State:
        return self.kept(account, settings).state

    def kept(self, account: int, settings: Settings) -> Kept:
        """Advanced with new events only when they all come after what it holds and retract
        nothing; an undo, an import of older history, a late event or other settings re-derive
        (013)."""
        with self._lock:
            held = self._held.get(account)
            if held is not None and held.settings != settings:
                held = None
            new = history(self._db(), account, 0 if held is None else held.sequence)
            if held is not None and not new:
                return held

            if held is not None and not _extends(held, [event for _, event in new]):
                held, new = None, history(self._db(), account)
            if held is None:
                held = Kept(EMPTY, settings, 0, None, None, Morning(EMPTY, ()))
            sequence = new[-1][0] if new else 0
            kept = self._gone_on(held, not_undone(event for _, event in new))
            kept = replace(kept, sequence=sequence)
            self._held[account] = kept
            return kept

    def _gone_on(self, held: Kept, events: Sequence[Event]) -> Kept:
        """What is held, advanced with events in order that all come after it."""
        if not events:
            return held
        settings, last = held.settings, events[-1]
        day = study_day(last.at, settings)
        since = tuple(event for event in events if study_day(event.at, settings) == day)
        if day == held.day:
            before, began = held.state, Morning(held.began.state, (*held.began.events, *since))
        else:
            earlier = events[: len(events) - len(since)]
            before = advance(held.state, earlier, settings, self._gaps)
            began = Morning(before, since)
        state = advance(before, since, settings, self._gaps)
        return replace(held, state=state, latest=_order(last), day=day, began=began)


def not_undone(events: Iterable[Event]) -> list[Event]:
    """What still holds of what happened, in the order it is replayed in."""
    ordered = sorted(events, key=_order)
    undone = {event.payload.event for event in ordered if isinstance(event.payload, Retracted)}
    return [event for event in ordered if event.id not in undone]


def _extends(held: Kept, events: list[Event]) -> bool:
    return all(
        (held.latest is None or _order(e) > held.latest) and not isinstance(e.payload, Retracted)
        for e in events
    )


def _order(event: Event) -> tuple[datetime, str]:
    return event.at, event.id
