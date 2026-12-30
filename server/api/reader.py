"""The reader (005, 009): the text with the longest stretch the learner can read, or a sentence on
its own until enough texts are readable, read on past the day's amount.

The client shows what is offered with everything a tap needs, posts lookups, misses, words chosen
or marked known, the lines read and the texts skipped as events, and asks for the next.
"""

from collections.abc import Callable, Mapping
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from api.library import (
    GrammarView,
    Library,
    PassageView,
    TextView,
    WordView,
    passage_view,
    text_view,
)
from api.questions import Questions
from api.server import Server
from api.study import Day, planned
from core.pack import Column
from core.passages import only_unknown
from core.plan import Situation
from core.reading import lines_read, next_passages, next_text
from core.state import MOST_WAITING, waiting
from core.stretches import Stretch, longest_stretches
from store.texts import read_passage

# What the entry of an item the learner has not met offers (docs/reading.md). A word: Learn this,
# where a translated sentence shows it as the only unknown and fewer than twenty chosen words wait
# ("learnable"); that it was chosen; that twenty wait ("full"); or no sentence to teach it from
# ("unteachable"); and I know this in every case. Neither for grammar, which is taught in its
# authored order and placed by its own check (009, 014), nor for a word in Latin letters, which
# counts as known (013).
type Unmet = Literal["learnable", "chosen", "full", "unteachable", "grammar", "latin"]


class StretchView(BaseModel):
    """The lines a stretch spans, the last included."""

    first: int
    last: int


class TextOffer(BaseModel):
    """A text whole, and the stretch in it the learner reads; the page shows a few lines around
    the stretch as context (005)."""

    kind: Literal["text"] = "text"
    text: TextView
    stretch: StretchView
    # Asked once the text is first read, where they have been written for it.
    questions: Questions | None = None


class SentenceOffer(BaseModel):
    kind: Literal["sentence"] = "sentence"
    passage: PassageView


type Offer = Annotated[TextOffer | SentenceOffer, Field(discriminator="kind")]


class Start(BaseModel):
    # The first line of what Reading offers next; None once nothing is left that may be shown.
    line: str | None


class Reading(BaseModel):
    # None once nothing is left that may be shown.
    offer: Offer | None
    # Words left in the day's reading.
    left: int
    # The items of the offer the learner has not met: neither introduced nor marked.
    unmet: dict[str, Unmet]


def routes(
    server: Server,
    library: Library,
    signed_in: Callable[..., int],
    questions: Mapping[str, Questions],
) -> APIRouter:
    router = APIRouter(prefix="/api/reader")

    @router.get("/next")
    def next_reading(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Reading:
        day = planned(server, library, account, Situation(sound, keyboard))
        offer = _offer(day, library, questions)
        return Reading(
            offer=offer, left=day.plan.reading["reading"], unmet=unmet(_items(offer), day, library)
        )

    @router.get("/start")
    def start(account: Annotated[int, Depends(signed_in)]) -> Start:
        """How the next reading starts, for Today to show ahead of it."""
        day = planned(server, library, account, Situation(sound=False, keyboard=False))
        return Start(line=_first_line(_next(day, library), library))

    return router


def _next(day: Day, library: Library) -> Stretch | str | None:
    """The stretch to read next, or a sentence on its own by its passage."""
    state, pack = day.state, library.pack
    stretches = longest_stretches(day.reading, day.unknown, pack, lines_read(state))
    stretch = next_text(stretches, pack, state, day.study_day)
    if stretch is not None:
        return stretch
    read = state.read["reading"].keys()
    found = next_passages(day.unknown, pack, read, library.eligible, 1)
    return found[0] if found else None


def _first_line(next: Stretch | str | None, library: Library) -> str | None:
    if isinstance(next, Stretch):
        pack = library.pack
        next = pack.passages[pack.text_lines[pack.text_starts[next.text] + next.first]]
    passage = None if next is None else read_passage(library.db(), next)
    return None if passage is None else passage.text


def _offer(
    day: Day, library: Library, questions: Mapping[str, Questions]
) -> TextOffer | SentenceOffer | None:
    match _next(day, library):
        case Stretch() as stretch:
            text = text_view(library, library.pack.texts[stretch.text], day.viewer)
            if text is None:
                raise LookupError(f"text {stretch.text} is in the pack's index but not its texts")
            read_before = text.id in day.state.texts_read["reading"]
            return TextOffer(
                text=text,
                stretch=StretchView(first=stretch.first, last=stretch.last),
                questions=None if read_before else questions.get(text.id),
            )
        case str(passage):
            view = passage_view(library, passage, day.viewer, None)
            return None if view is None else SentenceOffer(passage=view)
        case None:
            return None


def _items(offer: TextOffer | SentenceOffer | None) -> Mapping[str, WordView | GrammarView]:
    match offer:
        case TextOffer(text=text):
            return text.items
        case SentenceOffer(passage=passage):
            return passage.items
        case None:
            return {}


def unmet(
    items: Mapping[str, WordView | GrammarView], day: Day, library: Library
) -> dict[str, Unmet]:
    """What each item the learner has not met offers."""
    state = day.state
    views = {
        id: view
        for id, view in items.items()
        if id not in state.introduced and id not in state.marks
    }
    # A sentence must show a word in the spelling it is taught in, or in the one it sounds like.
    spellings = library.ranking.spellings
    columns = {
        id: {
            library.columns[column]
            for column in (Column(id, spellings.get(id)), Column(id, None))
            if column in library.columns
        }
        for id, view in views.items()
        if isinstance(view, WordView) and id in library.ranking.teachable
    }
    shown = [column for found in columns.values() for column in found]
    can_teach = only_unknown(shown, day.reading, day.unknown, library.pack, library.eligible)
    full = len(waiting(state)) >= MOST_WAITING

    def offered(id: str, view: WordView | GrammarView) -> Unmet:
        if isinstance(view, GrammarView):
            return "grammar"
        if Column(id, spellings.get(id)) in library.pack.latin:
            return "latin"
        if id in state.chosen:
            return "chosen"
        if can_teach.isdisjoint(columns.get(id, ())):
            return "unteachable"
        return "full" if full else "learnable"

    return {id: offered(id, view) for id, view in views.items()}
