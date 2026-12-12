"""The reader (005, 009): the text with the longest stretch the learner can read, or a sentence on
its own until enough texts are readable, read on past the day's amount.

The client shows what is offered with everything a tap needs, posts lookups, misses, the lines read
and the texts skipped as events, and asks for the next.
"""

from collections.abc import Callable
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from api.library import Library, PassageView, TextView, passage_view, text_view
from api.server import Server
from api.study import Day, planned
from core.plan import Situation, next_passages
from core.reading import next_text
from core.stretches import longest_stretches


class StretchView(BaseModel):
    """The lines a stretch spans, the last included."""

    first: int
    last: int


class TextOffer(BaseModel):
    kind: Literal["text"] = "text"
    text: TextView
    stretch: StretchView
    # The line the page opens on: the one before the stretch, which sets it in context (005).
    start: int


class SentenceOffer(BaseModel):
    kind: Literal["sentence"] = "sentence"
    passage: PassageView


type Offer = Annotated[TextOffer | SentenceOffer, Field(discriminator="kind")]


class Reading(BaseModel):
    # None once nothing is left that may be shown.
    offer: Offer | None
    # Sentences left in the day's reading.
    left: int


def routes(server: Server, library: Library, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/reader")

    @router.get("/next")
    def next_reading(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Reading:
        day = planned(server, library, account, Situation(sound, keyboard))
        return Reading(offer=_offer(day, library), left=len(day.plan.passages["reading"]))

    return router


def _offer(day: Day, library: Library) -> TextOffer | SentenceOffer | None:
    stretches = longest_stretches(day.reading, day.unknown, library.pack)
    stretch = next_text(stretches, library.pack, day.state)
    if stretch is not None:
        text = text_view(library, library.pack.texts[stretch.text], day.viewer)
        if text is None:
            raise LookupError(f"text {stretch.text} is in the pack's index but not its texts")
        return TextOffer(
            text=text,
            stretch=StretchView(first=stretch.first, last=stretch.last),
            start=max(0, stretch.first - 1),
        )

    read = day.state.read["reading"].keys()
    found = next_passages(day.unknown, library.pack, read, library.eligible, 1)
    view = None if not found else passage_view(library, found[0], day.viewer, None)
    return None if view is None else SentenceOffer(passage=view)
