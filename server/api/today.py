"""Today (005, docs/today.md): the day's work as numbered steps, with what is left and what is done;
how the learner stands; and the list behind each number."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import cached_property
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from api.entries import Index, Shelf
from api.library import Library
from api.server import Server
from api.standing import Standing, Standings
from api.study import Day, Met, Pick, met, picks, planned
from api.typed import read_as
from api.word_pages import WordPage, parts
from api.work import Subject, Work, item_in
from core.cards import CLOZE, GAP, NEW_RUNGS, Card
from core.events import Missed, Reviewed
from core.plan import Situation
from core.state import waiting

# The list behind each number of Today: of the day's steps, of what was missed in them, and of what
# is known or fading, with those known that were not as the day began: words that came back,
# and words learned today.
type Show = Literal[
    "lessons", "reviews", "new", "missed", "held", "back", "learned", "fading", "added"
]
type Kind = Literal["words", "grammar"]
# To come; missed today and to be asked again; to come, by how it stands; done today; missed in one
# of the day's steps; or all of a list that has no parts.
type GroupName = Literal[
    "coming", "again", "missed", "fading", "held", "done", "lessons", "reviews", "new", "all"
]


class Miss(BaseModel):
    """Why an answer counts as a miss."""

    how: Literal["picked", "typed", "guessed", "unknown", "in a text"]
    # What was picked in place of the right choice, for each question that was missed, or typed.
    picked: list[str]
    # How what was picked differs from what was asked, where the word's page says so.
    apart: list[str]


class OpenCard(BaseModel):
    """A word or grammar point on a card that says everything and opens its page."""

    kind: Literal["open"] = "open"
    # No two cards of a list have the same.
    key: str
    item: str
    grammar: bool
    # None where no one form writes it.
    written: str | None
    # None for a word shown in kana.
    reading: str | None
    # As on its page; none where that is not known.
    accent: int | None
    means: str
    # Its last answers, right or not, the newest last.
    answers: list[bool]
    miss: Miss | None
    # Whether the learner added the word, and in the list of those, where they met it.
    added: bool
    met: Met | None


class CoveredCard(BaseModel):
    """What a question still to come shows. The rest would answer it, so it is not sent."""

    kind: Literal["covered"] = "covered"
    key: str
    written: str
    answers: list[bool]


type DayCard = Annotated[OpenCard | CoveredCard, Field(discriminator="kind")]


class Group(BaseModel):
    name: GroupName
    cards: list[DayCard]


class DayList(BaseModel):
    show: Show
    groups: list[Group]
    # Words whose question is still to come and asks for the word itself, so naming them would
    # answer it.
    unnamed: int
    # Questions still to come on words listed already, in another spelling: side by side, きく would
    # tell how 聞く is read.
    respelled: int
    # Whether it holds learned grammar whose lesson is still to come (014).
    came_along: bool


class Amounts(BaseModel):
    words: int
    grammar: int


class Tally(BaseModel):
    """How much is known and how much is fading, as the Dictionary counts them."""

    held: Amounts
    fading: Amounts
    # Of what is known, how much was learned before and not known this morning, and how much was
    # learned today. None until something is answered.
    back: Amounts | None
    learned: Amounts | None


class Misses(BaseModel):
    """How many cards were missed at their first answer today, by the step that asked them."""

    lessons: int
    reviews: int
    new: int


class Tomorrow(BaseModel):
    lessons: int
    reviews: int
    new: int


class Today(BaseModel):
    day: date
    # Left: items of Lessons, steps of Reviews, items of New, words to read.
    lessons: int
    reviews: int
    new: int
    reading: int
    # Done today: pages read in Lessons, cards of items learned on earlier days answered and words
    # typed, new items met, with the words first asked in another spelling, and words read.
    lessons_read: int
    reviewed: int
    met: int
    words_read: int
    # Whether there is nothing new because what was missed is taught again in its place.
    retaught_instead: bool
    # The cards answered in all three steps, and those missed.
    answered: int
    missed: Misses
    stands: Tally
    # Words the learner added, and those of them still to come.
    added: int
    waiting: int
    # What a laptop shows beside the day before a number is pressed; none where there is nothing.
    beside: DayList | None
    # Once nothing is left of today.
    tomorrow: Tomorrow | None


def routes(
    server: Server, library: Library, listed: Index, signed_in: Callable[..., int]
) -> APIRouter:
    router = APIRouter(prefix="/api/today")

    def work_of(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Work:
        return Work(planned(server, library, account, Situation(sound, keyboard)))

    @router.get("")
    def today(work: Annotated[Work, Depends(work_of)]) -> Today:
        lists = Lists(work, listed)
        beside = lists.beside
        nothing_left = not (work.lessons or work.reviews or work.new or work.reading)
        return Today(
            day=work.day.study_day,
            lessons=len(work.lessons),
            reviews=len(work.reviews),
            new=len(work.new),
            reading=work.reading,
            lessons_read=len(work.lessons_read),
            reviewed=len(work.answered["reviews"]),
            met=len(work.met),
            words_read=work.words_read,
            retaught_instead=work.retaught_instead,
            answered=sum(map(len, work.answered.values())),
            missed=Misses(**{part: len(cards) for part, cards in work.missed.items()}),
            stands=lists.stands,
            added=len(work.day.state.chosen),
            waiting=len(waiting(work.day.state)),
            beside=None if beside is None else lists.show(beside),
            tomorrow=_tomorrow(work.day) if nothing_left else None,
        )

    @router.get("/list")
    def day_list(
        show: Show, work: Annotated[Work, Depends(work_of)], of: Kind | None = None
    ) -> DayList:
        """`of` keeps the words or the grammar alone, where Today counts them apart."""
        return Lists(work, listed).show(show, of)

    return router


def _tomorrow(day: Day) -> Tomorrow:
    work = Work(day.tomorrow())
    return Tomorrow(lessons=len(work.lessons), reviews=len(work.reviews), new=len(work.new))


@dataclass(frozen=True)
class Lists:
    """The list behind each number."""

    work: Work
    index: Index

    @cached_property
    def shelf(self) -> Shelf:
        day = self.work.day
        standings = Standings(day.state, day.library.ranking, day.settings, day.now)
        return Shelf(day.library, self.index, standings)

    @cached_property
    def morning(self) -> Standings:
        """Where everything stood as the day began, by how it is held when the day ends, as now."""
        day = self.work.day
        return Standings(day.morning.state, day.library.ranking, day.settings, day.now)

    @property
    def beside(self) -> Show | None:
        """New today until the new items are done, then what was missed."""
        work = self.work
        if work.new:
            return "new"
        if any(work.missed.values()):
            return "missed"
        if work.met:
            return "new"
        return "reviews" if work.reviews or work.answered["reviews"] else None

    @property
    def stands(self) -> Tally:
        def amounts(show: Show) -> Amounts:
            return Amounts(
                words=len(self._standing(show, "words")),
                grammar=len(self._standing(show, "grammar")),
            )

        answered = len(self.work.first_answers) > 0
        return Tally(
            held=amounts("held"),
            fading=amounts("fading"),
            back=amounts("back") if answered else None,
            learned=amounts("learned") if answered else None,
        )

    def show(self, show: Show, of: Kind | None = None) -> DayList:
        groups: list[Group] = []
        unnamed = respelled = 0
        listed: set[str] = set()
        parts = self._parts(show, of)
        for part, subjects in parts.items():
            cards: list[DayCard] = []
            for subject in subjects:
                card = self._card(subject, show)
                if card is None:
                    unnamed += 1
                elif card.kind == "covered" and item_in(subject) in listed:
                    respelled += 1
                else:
                    cards.append(card)
                    listed.add(item_in(subject))
            if cards:
                groups.append(Group(name=part, cards=cards))
        came_along = self.shelf.standings.came_along
        return DayList(
            show=show,
            groups=groups,
            unnamed=unnamed,
            respelled=respelled,
            came_along=not came_along.isdisjoint(map(item_in, parts.get("all", ()))),
        )

    def _parts(self, show: Show, of: Kind | None) -> Mapping[GroupName, Sequence[Subject]]:
        work = self.work
        match show:
            case "lessons":
                return _to_come_and_done(work.lessons, work.lessons_read)
            case "new":
                return _to_come_and_done(work.new, work.met)
            case "reviews":
                return self._reviews()
            case "missed":
                return {**work.missed}
            case "added":
                coming = waiting(work.day.state)
                learned = [item for item in work.day.state.chosen if item not in coming]
                return {"coming": coming, "done": learned}
            case "held" | "back" | "learned" | "fading":
                kinds: list[Kind] = ["words", "grammar"] if of is None else [of]
                return {"all": [item for kind in kinds for item in self._standing(show, kind)]}

    def _reviews(self) -> Mapping[GroupName, Sequence[Subject]]:
        """The reviews still to come, by where they stood when last asked, then those done."""
        left = self.work.reviews
        coming = [subject for subject in left if not self._answered(subject)]

        def standing_so(*wanted: Standing) -> list[Subject]:
            standing = self.shelf.standings.standing
            return [subject for subject in coming if standing(item_in(subject)) in wanted]

        return {
            "again": [subject for subject in left if self._answered(subject)],
            "missed": standing_so("missed"),
            "fading": standing_so("fading"),
            "held": standing_so("held", "coming"),
            "done": [card for card in self.work.answered["reviews"] if card not in left],
        }

    def _standing(self, show: Show, kind: Kind) -> list[str]:
        """The items of a standing, the most common first or in the order taught, but fading ones
        with those most likely forgotten first."""
        items = self._by_standing[kind]
        if show == "fading":
            return sorted(items["fading"], key=lambda item: self.shelf.standings.learned[item])
        if show == "held":
            return items["held"]
        before = self.morning.learned
        if show == "learned":
            begun = self.work.begun
            return [i for i in items["held"] if i not in before and i in begun]
        return [i for i in items["held"] if i in before and self.morning.standing(i) != "held"]

    @cached_property
    def _by_standing(self) -> Mapping[Kind, Mapping[Standing, list[str]]]:
        shelf = self.shelf
        kinds: dict[Kind, list[str]] = {"words": shelf.words(), "grammar": shelf.grammar()}
        found: dict[Kind, Mapping[Standing, list[str]]] = {}
        for kind, items in kinds.items():
            by_standing: dict[Standing, list[str]] = {"held": [], "fading": []}
            for item in items:
                by_standing.setdefault(shelf.standings.standing(item), []).append(item)
            found[kind] = by_standing
        return found

    def _answered(self, subject: Subject) -> bool:
        """Whether a question was answered today; of an item to be taught again, any of its."""
        answers = self.work.first_answers
        if isinstance(subject, Card):
            return subject in answers
        return any(subject in card.items for card in answers)

    @cached_property
    def _to_come(self) -> Mapping[str, Subject]:
        """What is asked first of each item that may yet be asked today, but for those met today:
        its meaning read here would be remembered a few minutes later, and taken for recall over
        weeks."""
        spellings = (s for s in self.work.new.values() if isinstance(s, Card))
        further = map(Card.parse, self.work.day.may_ask)
        found: dict[str, Subject] = {}
        for subject in (*self.work.reviews, *spellings, *further):
            if not self._answered(subject):
                found.setdefault(item_in(subject), subject)
        return found

    def _card(self, subject: Subject, show: Show) -> OpenCard | CoveredCard | None:
        """Covered where its question, or another of its item's, is still to come; None where even
        the word would say too much, or the pack has lost it since it was learned."""
        if not self.shelf.lists(item_in(subject)):
            return None
        asked = isinstance(subject, Card) and not self._answered(subject)
        coming = subject if asked else self._to_come.get(item_in(subject))
        return self._open(subject, show) if coming is None else self._covered(coming)

    def _covered(self, subject: Subject) -> CoveredCard | None:
        """The word alone, as its question shows it; None where that asks for the word."""
        written = self._written(subject)
        if written is None or (isinstance(subject, Card) and subject.rung in (GAP, CLOZE)):
            return None
        item = item_in(subject)
        return CoveredCard(key=_key(subject), written=written, answers=self._answers(item))

    def _open(self, subject: Subject, show: Show) -> OpenCard:
        item, shelf = item_in(subject), self.shelf
        page = shelf.library.word_pages.by_word.get(item)
        row, written = shelf.row(item), self._written(subject)
        reading, means = (None, row.name) if row.kind == "grammar" else (row.reading, row.means)
        if row.kind == "word" and written != row.written:
            reading, means = self._in_spelling(item, written, means)
        # The accent is of the reading its page has.
        accented = page is not None and page.reading == (reading or written)
        choice = self.shelf.standings.state.chosen.get(item)
        return OpenCard(
            key=_key(subject),
            item=item,
            grammar=row.kind == "grammar",
            written=written,
            reading=reading,
            accent=page.accent if page is not None and accented else None,
            means=means,
            answers=self._answers(item),
            miss=self._miss(subject) if show == "missed" and isinstance(subject, Card) else None,
            added=choice is not None,
            met=met(shelf.library, written or "", choice) if show == "added" else None,
        )

    def _written(self, subject: Subject) -> str | None:
        """How a card writes its item: a word in the spelling it is asked in, or where it is asked
        for the word, or nothing asks it, as the Dictionary lists it."""
        word = self.index.words.get(item_in(subject))
        if word is not None and isinstance(subject, Card) and subject.rung in NEW_RUNGS:
            return subject.spelling or word.readings[0]
        return self.shelf.row(item_in(subject)).written

    def _in_spelling(self, word: str, written: str | None, means: str) -> tuple[str | None, str]:
        """How a word is read, and what it means, in a spelling it is not listed in."""
        pages = self.shelf.library.word_pages
        page, other = pages.by_word.get(word), pages.spellings.get(word)
        readings = self.index.words[word].readings
        if other is not None and written == other.spelling:
            narrower = other.narrower
            return other.reading, means if narrower is None else narrower.means
        if written in readings:
            return None, means
        return page.reading if page is not None and page.word == written else readings[0], means

    def _answers(self, item: str) -> list[bool]:
        given = self.shelf.standings.state.answers.get(item)
        return [] if given is None else list(given.passed)

    def _miss(self, card: Card) -> Miss | None:
        """What the learner said of a card they missed; none where they marked it themselves."""
        item, pages = card.items[0], self.shelf.library.word_pages
        page = pages.by_word.get(item)
        match self.work.first_answers[card]:
            case Missed():
                return Miss(how="in a text", picked=[], apart=[])
            case Reviewed(method="choice", answer=None):
                return Miss(how="unknown", picked=[], apart=[])
            case Reviewed(method="choice", answer=str(answer)):
                asked = picks(card, page, pages.spellings.get(item))
                return missed_by(answer.split("\n"), asked, page)
            case Reviewed(method="typed", answer=None):
                return Miss(how="unknown", picked=[], apart=[])
            case Reviewed(method="typed", answer=str(answer)):
                *_, last = answer.split("\n")
                # Read right, it was missed by its meaning, which the learner marks.
                spelling = card.spelling or last
                word, lookup = self.index.words[item], self.index.lookup
                judged = read_as(last, word, spelling, self.shelf.library, lookup)
                if judged.read in ("right", "usual"):
                    return None
                return Miss(how="typed", picked=[last], apart=[])
            case _:
                return None


def _to_come_and_done(
    coming: Mapping[str, Subject], done: Iterable[Subject]
) -> Mapping[GroupName, Sequence[Subject]]:
    finished = [subject for subject in done if item_in(subject) not in coming]
    return {"coming": [*coming.values()], "done": finished}


def missed_by(picked: list[str], asked: list[Pick], page: WordPage | None) -> Miss:
    """Why a card answered by picking failed. The app fails one picked right only when the learner
    says they guessed, or gives up before the last question."""
    wrong = [(q, one) for q, one in zip(asked, picked, strict=False) if one != q.right]
    if not wrong:
        gave_up = len(picked) < len(asked)
        return Miss(how="unknown" if gave_up else "guessed", picked=[], apart=[])
    apart = [_apart(question, one, page) for question, one in wrong]
    said = dict.fromkeys(why for why in apart if why is not None)
    return Miss(how="picked", picked=[one for _, one in wrong], apart=list(said))


def _apart(question: Pick, picked: str, page: WordPage | None) -> str | None:
    """How a wrong choice differs from the word, where its page says so: of a word it is easily
    mixed up with, or of the choice itself."""
    for other in () if page is None else page.mixed:
        match question.asks:
            case "reading":
                same = other.reading == picked
            case "meaning":
                same = _said(picked) <= _said(other.means)
            case "word":
                same = other.word == picked
        if same:
            return other.apart
    return next((choice.why for choice in question.wrong if choice.text == picked), None)


def _said(meaning: str) -> set[str]:
    return {part.removeprefix("to ") for part in parts(meaning)}


def _key(subject: Subject) -> str:
    return subject.id if isinstance(subject, Card) else subject
