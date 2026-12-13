"""The study session, one step at a time, in two parts (005, 013).

Reviews is practice of what was learned on earlier days, re-teaching included. New is the day's
new items: every item's page first, then, once all are met, each one's card in the order met,
then the cards missed there. The client shows a step, posts what happened as events and asks
for the next; it holds no learning logic (003). A step is one member of a closed union, so a new
kind of step, such as an explanation step or a listening card, is a new member that every
handler must take.
"""

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Annotated, Literal

import numpy as np
from fastapi import APIRouter, Depends
from numpy.typing import NDArray
from pydantic import BaseModel, Field

from api.library import (
    GrammarView,
    Library,
    PassageView,
    Viewer,
    WordView,
    item_view,
    passage_view,
)
from api.server import Server
from api.settings import Readings, core_settings, learner_settings
from core.candidates import offered_item
from core.cards import Card, Goal
from core.days import next_boundary, study_day
from core.pack import Column
from core.passages import card_passages, columns_showing, examples, showing
from core.plan import Plan, Situation, plan
from core.settings import Settings
from core.state import State
from core.unknowns import unknowns
from core.values import values
from store.texts import read_page

# v1 has the Reader goal only (docs/v1.md); other goals arrive as a setting, and their rungs as
# new members here.
GOAL: Goal = "reader"
type ReaderRung = Literal["recognize", "sentence"]
EXAMPLES = 3
# Sentences weighed for a word's first meeting, to find one that shows it as listed.
MEETING_CHOICES = 10

type Part = Literal["reviews", "new"]


class CardStep(BaseModel):
    kind: Literal["card"] = "card"
    card: str
    rung: ReaderRung
    # What the card shows of a word: its spelling, or its reading for a word learned in kana.
    spelling: str | None
    item: WordView | GrammarView
    passage: PassageView | None
    # A grammar card marks its form until the card graduates (004).
    marked: bool


class Mark(BaseModel):
    start: int
    end: int


class Example(BaseModel):
    passage: PassageView
    # Where the item taught appears in it.
    marks: list[Mark]


class PageStep(BaseModel):
    kind: Literal["page"] = "page"
    reason: Literal["new", "reteach"]
    item: WordView | GrammarView
    examples: list[Example]


class MeetingStep(BaseModel):
    """A new word met in a passage where it is the only unknown, where the library allows (004)."""

    kind: Literal["meeting"] = "meeting"
    spelling: str
    item: WordView
    passage: PassageView | None
    # How the passage writes the word, when not as the dictionary lists it: しろ for する.
    form: str | None
    # The line the learner chose to learn it from with Learn this, a second example (009).
    chosen_in: PassageView | None


class DoneStep(BaseModel):
    kind: Literal["done"] = "done"


type Step = Annotated[CardStep | PageStep | MeetingStep | DoneStep, Field(discriminator="kind")]


class Next(BaseModel):
    step: Step
    # Steps the part still holds, the one shown included.
    left: int


def routes(server: Server, library: Library, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/study")

    @router.get("/next")
    def next_step(
        account: Annotated[int, Depends(signed_in)],
        part: Part,
        sound: bool = False,
        keyboard: bool = False,
    ) -> Next:
        day = planned(server, library, account, Situation(sound, keyboard))
        steps = sequence(part, day, library)
        first = steps[0] if steps else None
        return Next(step=_step(first, day, library), left=len(steps))

    return router


@dataclass(frozen=True, slots=True)
class Day:
    """A learner's plan now, with what it was made from."""

    plan: Plan
    state: State
    settings: Settings
    study_day: date
    # Values and unknowns for reading, at the next study-day boundary (013).
    reading: NDArray[np.float64]
    unknown: NDArray[np.float64]
    readings: Readings

    @property
    def viewer(self) -> Viewer:
        return Viewer(self.state, self.reading, self.readings, self.settings)


def planned(server: Server, library: Library, account: int, situation: Situation) -> Day:
    learner = learner_settings(server, account)
    settings = core_settings(learner)
    state = server.learners.state(account, settings)
    now = server.clock()
    reading = values(state, library.pack, settings, next_boundary(now, settings), "reading")
    unknown = unknowns(reading, library.pack)
    today = plan(state, library.pack, library.ranking, GOAL, situation, settings, now)
    return Day(today, state, settings, study_day(now, settings), reading, unknown, learner.readings)


@dataclass(frozen=True, slots=True)
class Ask:
    card: str


@dataclass(frozen=True, slots=True)
class Teach:
    item: str
    reason: Literal["new", "reteach"]


@dataclass(frozen=True, slots=True)
class Meet:
    offer: str


def sequence(part: Part, day: Day, library: Library) -> list[Ask | Teach | Meet]:
    """What the part still holds, in order."""
    today, state = day.plan, day.state

    def learned_today(card: str) -> bool:
        held = state.cards.get(card)
        return held is not None and held.learned == day.study_day

    cards = [*today.reviews, *today.later]
    if part == "reviews":
        return [
            *(Teach(item, "reteach") for item in today.reteach),
            *(Ask(card) for card in cards if not learned_today(card)),
        ]

    pages: list[Ask | Teach | Meet] = []
    for offer in today.new:
        item = offered_item(offer, library.ranking)
        if item in state.introduced:
            continue
        pages.append(Teach(item, "new") if item in library.pack.grammar else Meet(offer))
    checks = [Ask(offer) for offer in today.new if offer not in library.pack.grammar]
    retries = [Ask(card) for card in cards if learned_today(card)]
    return [*pages, *checks, *retries]


def item_of(step: Ask | Teach | Meet, library: Library) -> str:
    match step:
        case Ask(card=card):
            return Card.parse(card).items[0]
        case Teach(item=item):
            return item
        case Meet(offer=offer):
            return offered_item(offer, library.ranking)


def _step(
    first: Ask | Teach | Meet | None, day: Day, library: Library
) -> CardStep | PageStep | MeetingStep | DoneStep:
    state, reading, unknown = day.state, day.reading, day.unknown

    def passage_of(card: str) -> PassageView | None:
        chosen = card_passages(
            [card], state, reading, unknown, library.pack, library.columns, library.eligible
        )
        passage = chosen[card]
        if passage is None:
            return None
        return passage_view(library, passage, day.viewer, Card.parse(card).items[0])

    match first:
        case Ask(card=card):
            parsed = Card.parse(card)
            held = state.cards.get(card)
            view = _view(library, parsed.items[0], day)
            grammar = isinstance(view, GrammarView)
            return CardStep(
                card=card,
                rung=_reader_rung(parsed),
                spelling=None if isinstance(view, GrammarView) else _spelling(parsed, view),
                item=view,
                passage=passage_of(card),
                marked=grammar and (held is None or not held.graduated),
            )
        case Teach(item=item, reason=reason):
            return PageStep(
                reason=reason,
                item=_view(library, item, day),
                examples=_examples(item, day, library),
            )
        case Meet(offer=offer):
            card = Card.parse(offer)
            view = _view(library, card.items[0], day)
            assert isinstance(view, WordView), f"{offer} is met as a word"
            passage = _meeting_passage(card, view, day, library)
            return MeetingStep(
                spelling=_spelling(card, view),
                item=view,
                passage=passage,
                form=None if passage is None else _form(passage, view),
                chosen_in=_chosen_in(view, passage, day, library),
            )
        case None:
            return DoneStep()


def _meeting_passage(card: Card, word: WordView, day: Day, library: Library) -> PassageView | None:
    column = library.columns.get(Column(word.id, card.spelling))
    if column is None:
        return None
    found = examples(
        [column], MEETING_CHOICES, day.reading, day.unknown, library.pack, library.eligible
    )
    views = (passage_view(library, passage, day.viewer, None) for passage in found)
    return clearest([view for view in views if view is not None], word)


def _chosen_in(
    word: WordView, meeting: PassageView | None, day: Day, library: Library
) -> PassageView | None:
    """The line a word was chosen from with Learn this, unless it is met there anyway."""
    choice = day.state.chosen.get(word.id)
    if choice is None or (meeting is not None and choice.passage == meeting.id):
        return None
    return passage_view(library, choice.passage, day.viewer, None)


def clearest(passages: Sequence[PassageView], word: WordView) -> PassageView | None:
    """The passage that shows a word most plainly to someone meeting it: as the dictionary lists
    it, in a sentence whose translation says what it means. Among equals, the first."""

    def clarity(passage: PassageView) -> int:
        return (_form(passage, word) is None) * 2 + _says(passage.translation, word.meaning)

    return max(passages, key=clarity, default=None)


def _says(translation: str | None, meaning: Sequence[str]) -> bool:
    """Whether a translation uses one of the glosses of a word's main meaning."""
    if translation is None:
        return False
    glosses = (gloss.removeprefix("to ").strip() for gloss in meaning)
    return any(re.search(rf"\b{re.escape(g)}\b", translation, re.IGNORECASE) for g in glosses if g)


def _form(passage: PassageView, word: WordView) -> str | None:
    """How a passage writes a word, when not as the dictionary lists it."""
    listed = {*word.spellings, *word.readings}
    written = [passage.text[s.start : s.end] for s in passage.spans if word.id in s.items]
    return next((w for w in written if w not in listed), None)


def _examples(item: str, day: Day, library: Library) -> list[Example]:
    pack = library.pack
    columns = columns_showing(item, pack)
    page = read_page(library.db(), item)
    cited = (
        []
        if page is None
        else [pack.passage_index[p] for p in page.examples if p in pack.passage_index]
    )
    found = examples(columns, EXAMPLES, day.reading, day.unknown, pack, library.eligible, cited)
    taught = showing(item, pack)

    shown: list[Example] = []
    for passage in found:
        view = passage_view(library, passage, day.viewer, None)
        assert view is not None, f"{passage} was chosen but is missing"
        marks = [
            Mark(start=span.start, end=span.end)
            for span in view.spans
            if taught.intersection(span.items)
        ]
        shown.append(Example(passage=view, marks=marks))
    return shown


def _reader_rung(card: Card) -> ReaderRung:
    match card.rung:
        case "recognize" | "sentence" as rung:
            return rung
        case rung:
            raise AssertionError(f"{rung} is not a rung of the Reader goal")


def _spelling(card: Card, word: WordView) -> str:
    return card.spelling or word.readings[0]


def _view(library: Library, item: str, day: Day) -> WordView | GrammarView:
    view = item_view(library, item, day.viewer)
    assert view is not None, f"the plan offered {item}, which the pack lacks"
    return view
