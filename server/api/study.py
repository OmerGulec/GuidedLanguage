"""The study session, one step at a time, in three parts (005, 013).

Lessons is grammar credited from elsewhere, with what it builds on: each one's page, once, before
any review of it, then its card (014). Reviews is practice of what was learned on earlier days,
re-teaching included. New is the day's new items: every item's page first, then, once all are met,
the other spellings of known words, which no page comes before (004), each new item's card in the
order met, and the cards missed there. The client shows a step, posts what
happened as events and asks for the next; it holds no learning logic (003). A step is one member of
a closed union, so a new kind of step, such as an explanation step or a listening card, is a new
member that every handler must take.
"""

import re
from collections.abc import Callable, Sequence, Set
from dataclasses import dataclass, replace
from datetime import date, datetime
from functools import cached_property, partial
from typing import Annotated, Literal

import numpy as np
from fastapi import APIRouter, Depends
from numpy.typing import NDArray
from pydantic import BaseModel, Field

from api.learners import Morning
from api.library import (
    GrammarView,
    Library,
    PassageView,
    Viewer,
    WordView,
    item_view,
    listed,
    passage_view,
    word_view,
)
from api.server import Server
from api.settings import core_settings, learner_settings
from api.word_pages import Narrower, Spelling, WordPage, as_choices
from core.candidates import learned_in, offered_item
from core.cards import CLOZE, FIRST_RUNGS, GAP, NEW_RUNGS, RECOGNIZE, SPELLING, Card, Goal
from core.days import next_boundary, study_day
from core.events import Event, Reviewed
from core.pack import Column
from core.passages import card_passages, columns_showing, examples, showing
from core.plan import Plan, Situation, plan, readable_gaps
from core.settings import Settings
from core.state import Choice, State, advance, begun_by_lesson
from core.unknowns import unknowns
from core.values import Values, values
from langs.ja.analyser import is_kana
from store.texts import read_page, read_passage
from store.word_lists import is_from_list

# v1 has the Reader goal only (docs/v1.md); other goals arrive as a setting, and their rungs as
# new members here. `cloze` is asked of every learner before a word is away for long (013).
GOAL: Goal = "reader"
type ReaderRung = Literal["recognize", "spelling", "gap", "cloze", "sentence"]
EXAMPLES = 3
# Sentences weighed for a word's first meeting, to find one that shows it as listed.
MEETING_CHOICES = 10

# One letter of a word in kanji.
KANJI = "[\u3400-\u9fff々]"

type Part = Literal["lessons", "reviews", "new"]


# Lesson: grammar credited from elsewhere, or what it builds on, taught before its reviews (014).
type PageReason = Literal["new", "reteach", "lesson"]


class Wrong(BaseModel):
    text: str
    # Why it is wrong here, where that was written.
    why: str | None


class Pick(BaseModel):
    """A question answered by picking: the right choice and the wrong ones, in no order."""

    asks: Literal["reading", "meaning", "word"]
    right: str
    wrong: list[Wrong]


class Mark(BaseModel):
    start: int
    end: int


class Met(BaseModel):
    """Where the learner met a word they added."""

    # Their own sentence, and where the word stands in it.
    sentence: str | None
    marks: list[Mark]
    # Where it is from, as they put it.
    source: str | None


class CardStep(BaseModel):
    kind: Literal["card"] = "card"
    card: str
    rung: ReaderRung
    # What the card shows of a word: its spelling, or its reading for a word learned in kana. A
    # card that leaves it out of a sentence shows it once answered.
    spelling: str | None
    item: WordView | GrammarView
    passage: PassageView | None
    # Whether it is the first question on a word of a list the learner pasted.
    from_list: bool
    # Whether a grammar card's question marks its form, as it does until the card graduates; its
    # answer always does (004).
    marked: bool
    # What the learner picks, all of it right for a pass; none where they type the word, or mark
    # themselves (004).
    picks: list[Pick]
    # What the learner types: the word, into its sentence; or how it is read, of a word nothing was
    # written for, after which they mark its meaning themselves (004). None where they type nothing.
    types: Literal["word", "reading"] | None
    # Where the word is left out of the passage.
    gap: Mark | None
    # Days until the card comes back if it is passed now; of a typing question, until the word can
    # be read, whatever was typed.
    back_in: int
    met: Met | None


class Example(BaseModel):
    passage: PassageView
    # Where the item taught appears in it.
    marks: list[Mark]


class PageStep(BaseModel):
    kind: Literal["page"] = "page"
    reason: PageReason
    item: WordView | GrammarView
    # How the page writes a word; none for grammar.
    spelling: str | None
    examples: list[Example]


class MeetingStep(BaseModel):
    """A new word met in a passage where it is the only unknown, where the library allows (004)."""

    kind: Literal["meeting"] = "meeting"
    spelling: str
    item: WordView
    passage: PassageView | None
    # How the passage writes the word, when not as the dictionary lists it: しろ for する.
    form: str | None
    # The line the learner chose to learn it from with Learn this, a second example (009); or where
    # they met it outside the library.
    chosen_in: PassageView | None
    met: Met | None
    # Whether they chose it, which can still be taken back.
    added: bool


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
        listed = partial(is_from_list, server.db(), account)
        return Next(step=_step(first, day, library, listed), left=len(steps))

    return router


@dataclass(frozen=True)
class Day:
    """A learner's day as it stands now."""

    state: State
    settings: Settings
    situation: Situation
    now: datetime
    study_day: date
    morning: Morning
    library: Library

    @cached_property
    def plan(self) -> Plan:
        return self._planned(self.settings)

    def _planned(self, settings: Settings) -> Plan:
        library, readable = self.library, self._readable_gaps
        return plan(
            self.state,
            library.pack,
            library.ranking,
            GOAL,
            self.situation,
            settings,
            self.now,
            readable,
        )

    @cached_property
    def _readable_gaps(self) -> Set[str]:
        lines, ranking = self.library.gap_lines, self.library.ranking
        at = next_boundary(self.now, self.settings)
        held = values(
            self.morning.state, lines, ranking.spellings, self.settings, at, "reading"
        ).counted
        return readable_gaps(unknowns(held, lines), lines, ranking.gaps)

    @cached_property
    def values(self) -> Values:
        """For reading, at the next study-day boundary, as the unknowns are (013)."""
        pack, spellings = self.library.pack, self.library.ranking.spellings
        at = next_boundary(self.now, self.settings)
        return values(self.state, pack, spellings, self.settings, at, "reading")

    @cached_property
    def unknown(self) -> NDArray[np.float64]:
        return unknowns(self.values.counted, self.library.pack)

    @property
    def reading(self) -> NDArray[np.float64]:
        return self.values.counted

    @property
    def viewer(self) -> Viewer:
        return Viewer(self.state, self.values, self.settings)

    def begun(self, card: str) -> bool:
        """Whether a card is a new item's, first asked today. A word's gap card starts days
        after the word was met, so it is practice from the first, and so is that of grammar
        taught in Lessons, and one a miss in a text began."""
        by_lesson = begun_by_lesson(Card.parse(card), self.state)
        return self.first_asked_today(card) and not by_lesson

    def first_asked_today(self, card: str) -> bool:
        held, parsed = self.state.cards.get(card), Card.parse(card)
        new = parsed.rung in NEW_RUNGS and card not in self.state.begun_by_miss
        first_today = held is not None and held.learned == self.study_day
        return new and first_today and not self._checks_mark(parsed)

    def _checks_mark(self, card: Card) -> bool:
        """Whether a card's first answer checked what the learner had marked known, which makes it a
        review and not a new item's (014). One that failed withdrew the mark."""
        if card.rung not in FIRST_RUNGS or begun_by_lesson(card, self.state):
            return False
        marks, withdrawn = self.state.marks, self.state.withdrawn
        return any(
            withdrawn.get(item) == self.study_day
            or (item in marks and marks[item].status == "known")
            for item in card.items
        )

    @cached_property
    def may_ask(self) -> Sequence[str]:
        """The cards the reviews may still ask today, those past the day's limit too that may move
        in: an answer lets its item's other cards wait, and the next in line takes the place."""
        limit = self.settings.review_cap + len(self.plan.reviews)
        return self._planned(replace(self.settings, review_cap=limit)).reviews

    def tomorrow(self) -> Day:
        """The next study day as it begins, if nothing more is done on this one."""
        begins = next_boundary(self.now, self.settings)
        return replace(
            self,
            now=begins,
            study_day=study_day(begins, self.settings),
            morning=Morning(self.state, ()),
        )


def planned(server: Server, library: Library, account: int, situation: Situation) -> Day:
    settings = core_settings(learner_settings(server, account))
    kept = server.learners.kept(account, settings)
    now = server.clock()
    day = study_day(now, settings)
    return Day(kept.state, settings, situation, now, day, kept.morning(day), library)


@dataclass(frozen=True, slots=True)
class Ask:
    card: str


@dataclass(frozen=True, slots=True)
class Teach:
    item: str
    reason: PageReason


@dataclass(frozen=True, slots=True)
class Meet:
    offer: str


def sequence(part: Part, day: Day, library: Library) -> list[Ask | Teach | Meet]:
    """What the part still holds, in order."""
    today, state = day.plan, day.state
    if part == "lessons":
        return [
            *(Teach(item, "lesson") for item in today.lessons),
            *map(Ask, today.checks),
        ]

    cards = [offer for offer in today.new if offer not in library.pack.grammar]
    checks = [card for card in cards if Card.parse(card).rung in FIRST_RUNGS]
    spellings = [card for card in cards if Card.parse(card).rung == SPELLING]
    if part == "reviews":
        unlocked = [card for card in cards if card not in checks and card not in spellings]
        practice = [*today.reviews, *unlocked, *today.later]
        return [
            *(Teach(item, "reteach") for item in today.reteach),
            *(Ask(card) for card in practice if not day.begun(card)),
        ]

    pages: list[Ask | Teach | Meet] = []
    for offer in today.new:
        item = offered_item(offer, library.ranking)
        if item in state.introduced or (offer in cards and offer not in checks):
            continue
        pages.append(Teach(item, "new") if item in library.pack.grammar else Meet(offer))
    retries = [card for card in (*today.reviews, *today.later) if day.begun(card)]
    # Another spelling is asked with no page before it: the learner may read it already (009).
    return [*pages, *(Ask(card) for card in (*spellings, *checks, *retries))]


def item_of(step: Ask | Teach | Meet, library: Library) -> str:
    match step:
        case Ask(card=card):
            return Card.parse(card).items[0]
        case Teach(item=item):
            return item
        case Meet(offer=offer):
            return offered_item(offer, library.ranking)


def _step(
    first: Ask | Teach | Meet | None, day: Day, library: Library, listed: Callable[[str], bool]
) -> CardStep | PageStep | MeetingStep | DoneStep:
    """`listed` tells whether a word came from a list the learner pasted."""
    match first:
        case Ask(card=card):
            return _card_step(card, day, library, listed)
        case Teach(item=item, reason=reason):
            spelling = None if item in library.pack.grammar else _missed_in(item, day, library)
            view = _view(library, item, spelling, day)
            return PageStep(
                reason=reason,
                item=view,
                spelling=None if isinstance(view, GrammarView) else spelling or view.readings[0],
                examples=shown_examples(item, day, library),
            )
        case Meet(offer=offer):
            card = Card.parse(offer)
            view = _view(library, card.items[0], card.spelling, day)
            assert isinstance(view, WordView), f"{offer} is met as a word"
            passage = _meeting_passage(card, view, day, library)
            return MeetingStep(
                spelling=card.spelling or view.readings[0],
                item=view,
                passage=passage,
                form=None if passage is None else _form(passage, view),
                chosen_in=_chosen_in(view, passage, day, library),
                met=told(card.spelling or view.readings[0], day.state.chosen.get(view.id)),
                added=view.id in day.state.chosen,
            )
        case None:
            return DoneStep()


def _card_step(id: str, day: Day, library: Library, listed: Callable[[str], bool]) -> CardStep:
    card, held = Card.parse(id), day.state.cards.get(id)
    item = card.items[0]
    view = _view(library, item, card.spelling, day)
    grammar = isinstance(view, GrammarView)
    page, other = library.word_pages.by_word.get(item), library.word_pages.spellings.get(item)
    gap = page.gap if page is not None and card.rung in (GAP, CLOZE) else None
    chosen = _card_passage(id, day, library) if gap is None else gap.passage
    offered = picks(card, page, other)
    return CardStep(
        card=id,
        rung=_reader_rung(card),
        spelling=None if isinstance(view, GrammarView) else _spelling(card, view, day, library),
        item=view,
        passage=None if chosen is None else passage_view(library, chosen, day.viewer, item),
        from_list=card.rung == RECOGNIZE and held is None and listed(item),
        marked=grammar and (held is None or not held.graduated),
        picks=offered,
        types=None if grammar else _types(card, offered),
        gap=None if gap is None else Mark(start=gap.start, end=gap.end),
        back_in=_back_in(id, day, library),
        met=None
        if isinstance(view, GrammarView)
        else met(library, card.spelling or view.readings[0], day.state.chosen.get(item)),
    )


def _types(card: Card, offered: Sequence[Pick]) -> Literal["word", "reading"] | None:
    if card.rung == CLOZE:
        return "word"
    unwritten = card.rung == RECOGNIZE and not offered
    return "reading" if unwritten and card.spelling is not None else None


def met(library: Library, written: str, choice: Choice | None) -> Met | None:
    """Where a learner met a word they added, in a line of ours or as they told; None where neither
    is known."""
    said = told(written, choice)
    if choice is None or choice.passage is None or choice.sentence is not None:
        return said
    line = read_passage(library.db(), choice.passage)
    if line is None:
        return said
    return Met(sentence=line.text, marks=_found_in(line.text, written), source=choice.source)


def told(written: str, choice: Choice | None) -> Met | None:
    """What a learner said of where they met a word; None where they said nothing."""
    if choice is None or (choice.sentence is None and choice.source is None):
        return None
    marks = [] if choice.sentence is None else _found_in(choice.sentence, written)
    return Met(sentence=choice.sentence, marks=marks, source=choice.source)


def _found_in(sentence: str, written: str) -> list[Mark]:
    """Where a sentence has a word: by itself, within a longer run of kanji (結界 in 結界魔法), or
    as much of it as doesn't inflect, the 食べ of 食べた."""
    if written == "":
        return []
    ways = [_by_itself(written)]
    # One kanji within a run is another word: 見 in 意見.
    if len(written) > 1:
        ways.append(re.escape(written))
    stems = (written[:end] for end in range(len(written) - 1, 0, -1))
    ways += [
        _by_itself(stem) for stem in stems if is_kana(written[len(stem) :]) and not is_kana(stem)
    ]
    found = next(filter(None, (re.search(way, sentence) for way in ways)), None)
    return [] if found is None else [Mark(start=found.start(), end=found.end())]


def _by_itself(written: str) -> str:
    """A pattern for a word where no kanji beside one of its own makes it a part of another."""
    before = rf"(?<!{KANJI})" if re.match(KANJI, written) else ""
    after = rf"(?!{KANJI})" if re.match(KANJI, written[-1]) else ""
    return f"{before}{re.escape(written)}{after}"


def _card_passage(card: str, day: Day, library: Library) -> str | None:
    pack, columns, eligible = library.pack, library.columns, library.eligible
    chosen = card_passages([card], day.state, day.reading, day.unknown, pack, columns, eligible)
    return chosen[card]


def picks(card: Card, page: WordPage | None, other: Spelling | None = None) -> list[Pick]:
    """What a word's card asks to pick (004): from its meaning, the word; from its spelling, how
    it is read and what it means, or in kana, what it means; in another spelling than it was
    learned in, how it is read, and what it means where that is less. None in a kanji spelling
    nothing was written for, whose reading it would leave unasked."""
    if other is not None and card.spelling == other.spelling:
        reading = Pick(asks="reading", right=other.reading, wrong=_wrong(other.wrong_readings))
        if card.rung == SPELLING:
            return [reading] if other.narrower is None else [reading, _meaning(other.narrower)]
        return [] if page is None else [reading, _meaning(other.narrower or page)]
    if page is None or card.rung == SPELLING:
        return []
    if card.rung == GAP:
        assert page.gap is not None, f"{card.id} was asked without a gap question"
        others = [Wrong(text=other.form, why=other.why) for other in page.gap.others]
        return [Pick(asks="word", right=page.gap.answer, wrong=others)]
    if card.rung == CLOZE:
        return []

    in_kana = card.spelling is None
    if not in_kana and card.spelling != page.word:
        return []
    if in_kana or page.word == page.reading:
        return [_meaning(page)]
    reading = Pick(asks="reading", right=page.reading, wrong=_wrong(page.wrong_readings))
    return [reading, _meaning(page)]


def _meaning(of: WordPage | Narrower) -> Pick:
    right, *wrong = as_choices(of.means, of.wrong_meanings)
    return Pick(asks="meaning", right=right, wrong=_wrong(wrong))


def _wrong(texts: Sequence[str]) -> list[Wrong]:
    return [Wrong(text=text, why=None) for text in texts]


def _back_in(card: str, day: Day, library: Library) -> int:
    if Card.parse(card).rung == CLOZE:
        return day.settings.spacing_days
    passed = Event("passed now", day.now, "ours", Reviewed(card, passed=True, method="self"))
    due = advance(day.state, [passed], day.settings, library.ranking.gaps.keys()).cards[card].due
    return (study_day(due, day.settings) - day.study_day).days


def _meeting_passage(card: Card, word: WordView, day: Day, library: Library) -> PassageView | None:
    """The sentence written down to meet the word in, in the spelling it is met in where there is
    one, or the clearest the library has."""
    page = library.word_pages.by_word.get(word.id)
    other = library.word_pages.spellings.get(word.id)
    so_written = None if other is None or other.spelling != card.spelling else other.passage
    for passage in (so_written, None if page is None else page.passage):
        if passage is not None and passage in library.pack.passage_index:
            return passage_view(library, passage, day.viewer, None)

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
    if choice is None or choice.passage is None:
        return None
    if meeting is not None and choice.passage == meeting.id:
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


def shown_examples(item: str, day: Day, library: Library) -> list[Example]:
    """The sentences an item's page shows, those its lesson cites first."""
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
        case "recognize" | "spelling" | "gap" | "cloze" | "sentence" as rung:
            return rung
        case rung:
            raise AssertionError(f"{rung} is not a rung of the Reader goal")


def _spelling(card: Card, word: WordView, day: Day, library: Library) -> str:
    """A card that asks for the word names no spelling of it, so it is shown as it is listed."""
    if card.rung in (GAP, CLOZE):
        as_listed = listed(library, word.id, _learned_in(word.id, day, library))
        if as_listed is not None:
            return as_listed[0]
    return card.spelling or word.readings[0]


def _learned_in(word: str, day: Day, library: Library) -> Set[str | None]:
    return learned_in(word, map(Card.parse, day.state.cards), day.state, library.ranking)


def _missed_in(word: str, day: Day, library: Library) -> str | None:
    """The spelling a word was missed in so often that its page comes up again, or where that was
    from its meaning, one it was learned in; None for its kana."""
    missed = [Card.parse(card) for card, held in day.state.cards.items() if held.suspended]
    asked = [card.spelling for card in missed if word in card.items and card.rung in NEW_RUNGS]
    return next(iter(asked or _learned_in(word, day, library)), None)


def _view(library: Library, item: str, spelling: str | None, day: Day) -> WordView | GrammarView:
    """An item as a step shows it: a word in one spelling, and without the other it is yet to be
    asked in."""
    if item in library.pack.grammar:
        view = item_view(library, item, day.viewer)
    else:
        unasked = _unasked(item, spelling, day, library)
        view = word_view(library, item, unasked, day.state.chosen.get(item))
    assert view is not None, f"the plan offered {item}, which the pack lacks"
    return view


def _unasked(word: str, spelling: str | None, day: Day, library: Library) -> str | None:
    other = library.word_pages.spellings.get(word)
    if other is None or other.spelling == spelling:
        return None
    cards = map(Card.parse, day.state.cards)
    asked = any(word in card.items and card.spelling == other.spelling for card in cards)
    return None if asked else other.spelling
