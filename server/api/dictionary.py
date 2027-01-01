"""The Dictionary (005, docs/dictionary.md): everything there is to learn and where each item stands
with the learner, search, and each item's page. Looking records nothing."""

from collections.abc import Callable, Iterable, Sequence
from datetime import date
from itertools import islice
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from api.entries import COURSE_WORDS, GrammarRow, Index, ItemRow, Shelf, WordRow
from api.library import GrammarView, Library, WordView, item_view, meanings
from api.reader import Unmet, unmet
from api.server import Server
from api.settings import core_settings, learner_settings
from api.standing import Standing, Standings, WhatNext
from api.study import Day, Example, Met, met, planned, shown_examples
from core.candidates import new_items, offered_item
from core.cards import FIRST_RUNGS, Card
from core.days import study_day
from core.plan import Plan, Situation
from core.state import State, waiting
from langs.ja.lookup import Place

# The parts words are listed in: from one place among the most common to another, then the words
# past the course's last.
PARTS = ((1, 500), (501, 1000), (1001, 2000), (2001, COURSE_WORDS), (COURSE_WORDS + 1, None))
# An item is often missed from this many misses among its last answers; the most missed are listed.
FEWEST_MISSES = 3
MOST_MISSED = 50
# Words found that are shown at once, and grammar points.
MOST_FOUND = 30
# Longer than any word, and as long a sentence as is read at once.
LONGEST_TYPED = 200
# A tap and a glance need neither sound nor a keyboard.
SITUATION = Situation(sound=False, keyboard=False)

type Show = Literal["all", "learned", "held", "fading", "missed", "coming"]


class Counts(BaseModel):
    held: int
    fading: int
    missed: int
    # Of words, those of the course and those chosen past it.
    coming: int


class Overview(BaseModel):
    words: Counts
    grammar: Counts
    # How much of the grammar counted as learned has yet to have its lesson.
    came_along: int
    # How many items have been missed often enough to list.
    often: int


class WordPart(BaseModel):
    first: int
    last: int | None
    rows: list[WordRow]


class WordList(BaseModel):
    parts: list[WordPart]
    # Those New brings on its next day.
    next: list[str]


class GrammarSection(BaseModel):
    title: str
    rows: list[GrammarRow]
    # Whether the learner is here: a lesson that comes next is, or with none left, the last one
    # that came.
    current: bool


class GrammarList(BaseModel):
    sections: list[GrammarSection]
    # Those whose lesson comes next.
    next: list[str]
    # Whether it holds learned grammar that has yet to have its lesson.
    came_along: bool


class OftenMissed(BaseModel):
    row: ItemRow
    # Of its last answers.
    missed: int


class WordThere(BaseModel):
    """A word of a sentence, and the spelling it has there; None where that is kana."""

    row: WordRow
    spelling: str | None


class Found(BaseModel):
    # Written, read or meaning exactly what was typed.
    whole: list[ItemRow]
    # The words it may be a form of, where kana fits several.
    may_be: list[ItemRow]
    # What it is made of, in the order it stands, but for the word it may be.
    made_of: list[ItemRow]
    # What it is a part of.
    within: list[ItemRow]
    # How many more there are than are shown.
    more: int
    # Of a sentence, its words in the order they stand, and what in it is in no dictionary.
    sentence: list[WordThere]
    lacking: list[str]


# When New brings a word the learner chose; "paused" while they have set it to bring none.
type Comes = Literal["today", "tomorrow", "later", "paused"]


class Added(BaseModel):
    """A word the learner chose to learn, as they last told of it."""

    passage: str | None
    spelling: str | None
    sentence: str | None
    meaning: str | None
    source: str | None
    met: Met | None
    # When New brings it; None once it was asked, or marked known, after which it can't be taken
    # back.
    comes: Comes | None


class Stands(BaseModel):
    """How an item's last answers went, and what comes of it next."""

    asked: int
    missed: int
    # The day of the last answer.
    last: date | None
    next: WhatNext
    # The cards that fail when the learner says they forgot it; none where that is not offered.
    forgotten_by: list[str]


class WordItem(BaseModel):
    kind: Literal["word"] = "word"
    row: WordRow
    item: WordView
    stands: Stands
    examples: list[Example]
    # What a word not met offers, as in the reader; None once met.
    unmet: Unmet | None
    # None for a word that came by itself.
    added: Added | None
    # What the dictionary says it means, for the learner to say which it was where they met it; none
    # where there is one meaning, or a page that says which matters.
    meanings: list[str]


class GrammarItem(BaseModel):
    kind: Literal["grammar"] = "grammar"
    row: GrammarRow
    item: GrammarView
    stands: Stands
    examples: list[Example]
    builds_on: list[GrammarRow]
    leads_to: list[GrammarRow]
    # The other uses of its form that were met, and how many are to come (006).
    other_uses: list[GrammarRow]
    other_uses_coming: int


type Item = Annotated[WordItem | GrammarItem, Field(discriminator="kind")]


def routes(
    server: Server, library: Library, listed: Index, signed_in: Callable[..., int]
) -> APIRouter:
    router = APIRouter(prefix="/api/dictionary")

    def seen_by(account: Annotated[int, Depends(signed_in)]) -> Shelf:
        settings = core_settings(learner_settings(server, account))
        state = server.learners.state(account, settings)
        return Shelf(library, listed, Standings(state, library.ranking, settings, server.clock()))

    def today(account: int) -> Day:
        return planned(server, library, account, SITUATION)

    @router.get("")
    def overview(shelf: Annotated[Shelf, Depends(seen_by)]) -> Overview:
        return Overview(
            words=_counts(shelf, shelf.words()),
            grammar=_counts(shelf, shelf.grammar()),
            came_along=len(shelf.standings.came_along),
            often=len(_often_missed(shelf)),
        )

    @router.get("/words")
    def word_list(
        account: Annotated[int, Depends(signed_in)],
        shelf: Annotated[Shelf, Depends(seen_by)],
        show: Show = "all",
    ) -> WordList:
        coming = next_words(today(account), library) if _shows(show, "coming") else []
        return WordList(parts=_parts(shelf, show, coming), next=coming)

    @router.get("/grammar")
    def grammar_list(
        account: Annotated[int, Depends(signed_in)],
        shelf: Annotated[Shelf, Depends(seen_by)],
        show: Show = "all",
    ) -> GrammarList:
        coming = _next_lessons(shelf, today(account).morning.state)
        sections = _sections(shelf, show, coming)
        shown = (row.id for section in sections for row in section.rows)
        return GrammarList(
            sections=sections,
            next=coming,
            came_along=not shelf.standings.came_along.isdisjoint(shown),
        )

    @router.get("/often-missed")
    def often_missed(shelf: Annotated[Shelf, Depends(seen_by)]) -> list[OftenMissed]:
        answers = shelf.standings.state.answers
        return [
            OftenMissed(row=shelf.row(item), missed=answers[item].missed)
            for item in _often_missed(shelf)
        ]

    @router.get("/search")
    def search(
        typed: Annotated[str, Query(max_length=LONGEST_TYPED)],
        shelf: Annotated[Shelf, Depends(seen_by)],
    ) -> Found:
        return _found(typed, shelf)

    # The id of a word that is only in a text may hold a slash.
    @router.get("/items/{id:path}")
    def item(
        id: str,
        account: Annotated[int, Depends(signed_in)],
        shelf: Annotated[Shelf, Depends(seen_by)],
    ) -> Item | None:
        """None where the Dictionary has no such item."""
        return _item(id, shelf, today(account)) if shelf.lists(id) else None

    return router


def _counts(shelf: Shelf, items: Iterable[str]) -> Counts:
    counts: dict[Standing, int] = {"held": 0, "fading": 0, "missed": 0, "coming": 0}
    for item in items:
        counts[shelf.standings.standing(item)] += 1
    return Counts(**counts)


def _shows(show: Show, standing: Standing | None) -> bool:
    """Whether a list holds items of a standing; a system, which has none, is only where
    everything is."""
    match show:
        case "all":
            return True
        case "learned":
            return standing not in ("coming", None)
        case _:
            return standing == show


def _parts(shelf: Shelf, show: Show, coming: Sequence[str]) -> list[WordPart]:
    """The words of a list, the most common first; the words to come start with the next day's,
    and fading ones with those most likely forgotten."""
    standings = shelf.standings
    ids = [id for id in shelf.words() if _shows(show, standings.standing(id))]
    if show == "coming":
        ids.sort(key=lambda id: id not in coming)
    if show == "fading":
        ids.sort(key=lambda id: standings.learned[id])

    def holds(first: int, last: int | None, id: str) -> bool:
        place = shelf.index.place.get(id, COURSE_WORDS + 1)
        return first <= place and (last is None or place <= last)

    parts = [
        WordPart(
            first=first,
            last=last,
            rows=[shelf.word_row(id) for id in ids if holds(first, last, id)],
        )
        for first, last in PARTS
    ]
    return [part for part in parts if part.rows]


def next_words(day: Day, library: Library) -> list[str]:
    """The words New holds today, or once those are met, those of the day after."""

    def words(plan: Plan) -> list[str]:
        cards = [Card.parse(offer) for offer in plan.new if offer not in library.pack.grammar]
        first = [card.items[0] for card in cards if card.rung in FIRST_RUNGS]
        return [item for item in first if item not in library.pack.grammar]

    return words(day.plan) or words(day.tomorrow().plan)


def _next_lessons(shelf: Shelf, began: State) -> list[str]:
    """The lessons that come next: those of grammar brought along, or where none waits, those New
    can offer."""
    standings, ranking = shelf.standings, shelf.library.ranking
    offers = new_items(standings.state, began, ranking)
    offered = (offered_item(offer, ranking) for offer in offers)
    waiting = standings.lessons or (item for item in offered if item in ranking.grammar)
    return list(islice(waiting, standings.settings.lessons_per_day))


def _sections(shelf: Shelf, show: Show, coming: Sequence[str]) -> list[GrammarSection]:
    came = [item for item in shelf.standings.state.taught if item in shelf.index.grammar]
    here = frozenset(coming or came[-1:])
    sections = [
        GrammarSection(
            title=section.title,
            rows=[
                row
                for row in map(shelf.grammar_row, filter(shelf.lists, section.items))
                if _shows(show, row.standing)
            ],
            current=not here.isdisjoint(section.items),
        )
        for section in shelf.index.sections
    ]
    return [section for section in sections if section.rows]


def _often_missed(shelf: Shelf) -> list[str]:
    """The items missed most of their last answers, the latest asked first among equals."""
    answers = shelf.standings.state.answers
    often = [
        item
        for item, given in answers.items()
        if given.missed >= FEWEST_MISSES and shelf.lists(item)
    ]
    often.sort(key=lambda item: (answers[item].missed, answers[item].at, item), reverse=True)
    return often[:MOST_MISSED]


def _found(typed: str, shelf: Shelf) -> Found:
    hits = shelf.index.search.find(typed)
    whole, may_be, made_of, within = (
        list(filter(shelf.lists, found))
        for found in (hits.whole, hits.may_be, hits.made_of, hits.within)
    )
    words = [item for item in (*whole, *within) if item in shelf.index.words]
    grammar = [item for item in (*whole, *within) if item in shelf.index.grammar]
    shown = {*words[:MOST_FOUND], *grammar[:MOST_FOUND]}
    return Found(
        whole=[shelf.row(item) for item in whole if item in shown],
        may_be=[shelf.row(item) for item in may_be],
        made_of=[shelf.row(item) for item in made_of],
        within=[shelf.row(item) for item in within if item in shown],
        more=len(words) + len(grammar) - len(shown),
        sentence=[
            _there(shelf.word_row(word), place.spelling)
            for place in hits.sentence
            for word in _alike(place, shelf)
        ],
        lacking=hits.lacking,
    )


def _there(row: WordRow, spelling: str | None) -> WordThere:
    """Written as the sentence has it, though the word is listed in kana or was learned in another
    spelling: 辛い is からい there, and 先 is no word of 三年前."""
    if spelling is not None:
        read = row.reading or row.written
        row = row.model_copy(update={"written": spelling, "reading": read})
    return WordThere(row=row, spelling=spelling)


def _alike(place: Place, shelf: Shelf) -> list[str]:
    """The word a sentence has, with every other that is written so: 辛い is からい and つらい. In
    kana there are too many, so the most common stands for them."""
    words = [id for id in place.words if shelf.lists(id)]
    written = [id for id in words if place.spelling in shelf.index.words[id].spellings]
    return written or words[:1]


def _added(id: str, shelf: Shelf, day: Day) -> Added | None:
    state = day.state
    choice = state.chosen.get(id)
    if choice is None:
        return None
    return Added(
        passage=choice.passage,
        spelling=choice.spelling,
        sentence=choice.sentence,
        meaning=choice.meaning,
        source=choice.source,
        met=met(shelf.library, shelf.word_row(id).written, choice),
        comes=_comes(id, day) if id in waiting(state) else None,
    )


def _comes(id: str, day: Day) -> Comes:
    def holds(plan: Plan) -> bool:
        return any(id in Card.parse(offer).items for offer in plan.new if "/" in offer)

    if holds(day.plan):
        return "today"
    if day.settings.chosen_per_day == 0 or day.settings.new_budget == 0:
        return "paused"
    return "tomorrow" if holds(day.tomorrow().plan) else "later"


def _meanings(id: str, shelf: Shelf) -> list[str]:
    if id in shelf.library.word_pages.by_word:
        return []
    every = ["; ".join(meaning) for meaning in meanings(shelf.library, shelf.index.words[id])]
    return every if len(every) > 1 else []


def _item(id: str, shelf: Shelf, day: Day) -> WordItem | GrammarItem:
    library = shelf.library
    view = item_view(library, id, day.viewer)
    stands, examples = _stands(id, shelf.standings), shown_examples(id, day, library)
    match view:
        case WordView():
            return WordItem(
                row=shelf.word_row(id),
                item=view,
                stands=stands,
                examples=examples,
                unmet=None if shelf.standings.met(id) else unmet({id: view}, day, library)[id],
                added=_added(id, shelf, day),
                meanings=_meanings(id, shelf),
            )
        case GrammarView():
            grammar = library.pack.grammar
            other_uses = _other_uses(id, shelf)
            met = [use for use in other_uses if shelf.standings.met(use)]

            def rows(items: Iterable[str]) -> list[GrammarRow]:
                return [shelf.grammar_row(item) for item in items if shelf.lists(item)]

            return GrammarItem(
                row=shelf.grammar_row(id),
                item=view,
                stands=stands,
                examples=examples,
                builds_on=rows(grammar[id].prerequisites),
                leads_to=rows(i for i in shelf.index.grammar if id in grammar[i].prerequisites),
                other_uses=rows(met),
                other_uses_coming=len(other_uses) - len(met),
            )
        case None:
            raise LookupError(f"the Dictionary lists {id}, which the pack lacks")


def _stands(item: str, standings: Standings) -> Stands:
    answers = standings.state.answers.get(item)
    return Stands(
        asked=0 if answers is None else len(answers.passed),
        missed=0 if answers is None else answers.missed,
        last=None if answers is None else study_day(answers.at, standings.settings),
        next=standings.next(item),
        forgotten_by=standings.forgotten_by(item),
    )


def _other_uses(item: str, shelf: Shelf) -> list[str]:
    listed = shelf.index.grammar
    form = listed[item].form
    uses = [i for i, named in listed.items() if form is not None and named.form == form]
    return [use for use in uses if use != item and shelf.lists(use)]
