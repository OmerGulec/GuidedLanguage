"""Each learner's state, kept in memory so a request does not replay their whole history."""

import sqlite3
import threading
from collections.abc import Callable, Iterable, Iterator, Sequence, Set
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from hashlib import blake2b
from itertools import groupby

from core.days import study_day
from core.events import Event, Introduced, Marked, Retracted, Reviewed
from core.settings import Settings
from core.state import EMPTY, State, advance
from store.events import history

A_DAY = timedelta(days=1)
# Bytes of a name that no two histories share by chance.
NAME_SIZE = 16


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
    # The first study day something was done here, and not only brought along by an import.
    first: date | None
    # Names the events applied: the same ones in the same order have the same name.
    applied: str
    # What was held as that day began, and nothing of the days before it; none before any.
    before: Kept | None = None

    def morning(self, day: date) -> Morning:
        if self.day is None or self.day < day:
            return Morning(self.state, ())
        return self.began


NOTHING = Kept(EMPTY, Settings(), 0, None, None, Morning(EMPTY, ()), None, "")

# Told of a learner as a study day ended, with the first day something was done here and the next
# day anything happened on.
type DayEnded = Callable[[Kept, date, date], None]
# Opened for each account whose history is gone through, and closed once that is done.
type Recording = Callable[[int], AbstractContextManager[DayEnded]]


def unrecorded(account: int) -> AbstractContextManager[DayEnded]:
    return nullcontext(lambda kept, first, until: None)


class Learners:
    def __init__(
        self,
        db: Callable[[], sqlite3.Connection],
        gaps: Set[str],
        recording: Recording = unrecorded,
    ) -> None:
        """`gaps` names the words that have a sentence to be typed into. `recording` is told of
        every day that has ended, on the way to now, so that none needs a replay of its own."""
        self._db = db
        self._gaps = gaps
        self._recording = recording
        self._held: dict[int, Kept] = {}
        self._lock = threading.Lock()

    def state(self, account: int, settings: Settings) -> State:
        return self.kept(account, settings).state

    def kept(self, account: int, settings: Settings, today: date | None = None) -> Kept:
        """Advanced with new events only when they all come after what it holds and retract
        nothing. An undo on the last day there is, or an event late on it, derives that day again;
        an import of older history, one later still or other settings derive everything (013).
        Where today is given, every day before it is told of as ended, also those since
        anything happened, which only a clock can tell."""
        with self._lock:
            held = self._held.get(account)
            if held is not None and held.settings != settings:
                held = None
            new = history(self._db(), account, 0 if held is None else held.sequence)
            if held is not None and not new and today is None:
                return held

            events = [event for _, event in new]
            if held is not None and not _extends(held, events):
                if held.before is not None and _on_last_day(held, events):
                    held, events = held.before, [*held.began.events, *events]
                else:
                    held, new = None, history(self._db(), account)
                    events = [event for _, event in new]
            kept = replace(NOTHING, settings=settings) if held is None else held
            with self._recording(account) as day_ended:
                for after in self._days(kept, not_undone(events)):
                    assert after.day is not None and after.before is not None
                    # An import may bring events of the first day here, ahead of what is done on it.
                    begins = after.day != kept.day or kept.first is None
                    if after.first is not None and begins:
                        day_ended(after.before, after.first, after.day)
                    kept = after
                if today is not None and kept.first is not None:
                    day_ended(kept, kept.first, today)
            kept = replace(kept, sequence=new[-1][0] if new else kept.sequence)
            self._held[account] = kept
            return kept

    def _days(self, held: Kept, events: Sequence[Event]) -> Iterator[Kept]:
        """What is held, advanced with events in order that all come after it, as each study day
        that has any ended. All that an import brought from before the first day here is one step,
        since nothing is asked of how those days ended."""
        if not events:
            return
        settings = held.settings

        def day_of(event: Event) -> date:
            return study_day(event.at, settings)

        first = held.first or next((day_of(e) for e in events if not brought_along(e)), None)
        # The last day stands apart in any case, since it may be today.
        apart = first or day_of(events[-1])
        for _, step in groupby(events, lambda event: max(day_of(event), apart - A_DAY)):
            happened = tuple(step)
            day = day_of(happened[-1])
            if day == held.day:
                began = Morning(held.began.state, (*held.began.events, *happened))
                before = held.before
            else:
                began = Morning(held.state, happened)
                before = replace(held, before=None, first=None if first == day else first)
            held = replace(
                held,
                state=advance(held.state, happened, settings, self._gaps),
                latest=_order(happened[-1]),
                day=day,
                began=began,
                first=first,
                applied=_named(held.applied, happened),
                before=before,
            )
            yield held


def brought_along(event: Event) -> bool:
    """Whether an import brought it from another app, and it was not done here."""
    match event.payload:
        case Reviewed(method="import") | Introduced(reason="import") | Marked(reason="import"):
            return True
        case _:
            return False


def _named(before: str, events: Iterable[Event]) -> str:
    """One event at a time, so that events that arrive together or apart come to the same name."""
    for event in events:
        before = blake2b((before + event.id).encode(), digest_size=NAME_SIZE).hexdigest()
    return before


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


def _on_last_day(held: Kept, events: list[Event]) -> bool:
    """Whether events change nothing of the days before the last one there is."""
    since = {event.id for event in (*held.began.events, *events)}

    def changes_it_alone(event: Event) -> bool:
        if isinstance(event.payload, Retracted) and event.payload.event not in since:
            return False
        return held.day is not None and study_day(event.at, held.settings) >= held.day

    return all(map(changes_it_alone, events))


def _order(event: Event) -> tuple[datetime, str]:
    return event.at, event.id
