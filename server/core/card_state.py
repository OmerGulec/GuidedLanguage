"""A card as its answers left it, and when it is asked again.

A word that was never typed into its sentence is asked again within two months. Typed right at the
end of a long interval, and then read right, it is away for as long as its memory lasts, a year at
most (013)."""

from collections.abc import Set
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from core.days import study_day
from core.memory import Memory, review
from core.settings import Settings


@dataclass(frozen=True, slots=True)
class CardState:
    # Fed by the card's own answers, and a gap card's by those from the word's spelling (013).
    memory: Memory
    # When the card itself was last answered.
    asked: datetime
    learned: date
    graduated: bool
    passed: bool
    lapses: int
    suspended: bool
    # The most it may be away, however long its memory lasts; None where nothing limits it.
    longest_interval: timedelta | None = None

    @property
    def due(self) -> datetime:
        if self.longest_interval is None:
            return self.memory.due
        return min(self.memory.due, self.asked + self.longest_interval)


@dataclass(frozen=True, slots=True)
class Typed:
    """The last time a word was typed into its sentence. It is no answer to a card, so that a miss
    fails nothing."""

    at: datetime
    passed: bool


def answered(
    previous: CardState | None,
    passed: bool,
    at: datetime,
    settings: Settings,
    start: Memory | None = None,
    longest_interval: timedelta | None = None,
) -> CardState:
    """The card after an answer. One asked for the first time starts from the memory given, or
    from none."""
    day = study_day(at, settings)
    if previous is None:
        return CardState(
            memory=review(start, passed, at, settings),
            asked=at,
            learned=day,
            graduated=False,
            passed=passed,
            lapses=0,
            suspended=False,
            longest_interval=longest_interval,
        )

    overdue = study_day(previous.memory.due, settings) < day
    lapses = previous.lapses + (previous.graduated and not passed and not overdue)
    return CardState(
        memory=review(previous.memory, passed, at, settings),
        asked=at,
        learned=previous.learned,
        graduated=previous.graduated or (passed and day > previous.learned),
        passed=passed,
        lapses=lapses,
        suspended=previous.suspended or lapses >= settings.lapses_before_suspension,
        longest_interval=longest_interval,
    )


def earned_interval(
    item: str,
    typed: Typed | None,
    last_asked: datetime | None,
    gaps: Set[str],
    settings: Settings,
) -> timedelta:
    """The longest a word may be away after an answer from its spelling: a year once it was typed
    right since it was last asked so, or where it has no sentence to be typed into."""
    typed_right = typed is not None and typed.passed and _since(typed, last_asked)
    if typed_right or item not in gaps:
        return timedelta(days=settings.longest_interval_days)
    return timedelta(days=settings.untyped_interval_days)


def waits_for_typing(held: CardState, typed: Typed | None, day: date, settings: Settings) -> bool:
    """Whether a word's card that is due lets the word be typed first: at the end of a long
    interval, unless it was typed since. It waits no longer than some days past the date its
    memory sets, so that a word nobody has time to type is still read."""
    long = held.due - held.asked >= timedelta(days=settings.untyped_interval_days)
    last_day = study_day(held.memory.due, settings) + timedelta(days=settings.typing_wait_days)
    return long and not (typed is not None and _since(typed, held.asked)) and day <= last_day


def _since(typed: Typed, asked: datetime | None) -> bool:
    return asked is None or typed.at > asked
