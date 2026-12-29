"""How often a question was answered right the first time. One that nearly always is catches
nothing, and goes."""

from collections.abc import Iterable

from core.cards import CLOZE, SPELLING, Card
from core.events import Event, Missed, Payload, Retracted, Reviewed


def typed_at_first_try(events: Iterable[Event]) -> list[bool]:
    """Whether each word typed so far was right at the first try, in the order they were asked.
    Once 95 of the first 100 are, typing goes (docs/typing.md)."""
    return [
        said.passed and said.answer is not None and "\n" not in said.answer
        for said in _said(events)
        if isinstance(said, Reviewed)
        and said.method == "typed"
        and Card.parse(said.card).rung == CLOZE
    ]


def read_at_first_sight(events: Iterable[Event]) -> list[bool]:
    """Whether each other spelling asked so far was read right the first time, but for those a
    learner had said they missed in a text. Once 19 of the first 20 are, their cards go (009)."""
    seen: set[str] = set()
    right: list[bool] = []
    for said in _said(events):
        match said:
            case Missed(item=item, spelling=spelling):
                seen.add(Card((item,), spelling, SPELLING).id)
            case Reviewed(card=card, passed=passed) if Card.parse(card).rung == SPELLING:
                if card not in seen:
                    right.append(passed)
                seen.add(card)
            case _:
                pass
    return right


def _said(events: Iterable[Event]) -> list[Payload]:
    """What was not undone, in order."""
    events = sorted(events, key=lambda event: (event.at, event.id))
    undone = {e.payload.event for e in events if isinstance(e.payload, Retracted)}
    return [event.payload for event in events if event.id not in undone]
