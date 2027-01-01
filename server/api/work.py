"""A study day's work and what was done of it (005, 013)."""

from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass
from functools import cached_property
from typing import Literal

from api.study import Ask, Day, Meet, Part, Teach, item_of, sequence
from core.cards import CLOZE, FIRST_RUNGS, NEW_RUNGS, SPELLING, Card
from core.events import Missed, Reviewed
from core.state import begun_by_lesson

# What a card is made from: a question, or an item where no one question of it is meant.
type Subject = Card | str


def item_in(subject: Subject) -> str:
    return subject.items[0] if isinstance(subject, Card) else subject


@dataclass(frozen=True)
class Work:
    """What a study day holds and what was done of it: each number of Today is a list's length."""

    day: Day

    def _items(self, steps: Iterable[Ask | Teach | Meet]) -> dict[str, Subject]:
        """Each item of some steps, once, by its id; a word asked in another spelling than it was
        learned in by that question."""
        found: dict[str, Subject] = {}
        for step in steps:
            card = Card.parse(step.card) if isinstance(step, Ask) else None
            item = item_of(step, self.day.library)
            found.setdefault(item, card if card is not None and card.rung == SPELLING else item)
        return found

    @cached_property
    def lessons(self) -> dict[str, Subject]:
        return self._items(sequence("lessons", self.day, self.day.library))

    @cached_property
    def lessons_read(self) -> list[str]:
        return self._pages("lesson")

    @cached_property
    def reviews(self) -> list[Subject]:
        steps = sequence("reviews", self.day, self.day.library)
        return [
            Card.parse(step.card) if isinstance(step, Ask) else item_of(step, self.day.library)
            for step in steps
        ]

    @cached_property
    def new(self) -> dict[str, Subject]:
        return self._items(sequence("new", self.day, self.day.library))

    @cached_property
    def met(self) -> list[Subject]:
        """A page read on a day whose questions waited for the next counts on both."""
        state = self.day.state
        spellings = [
            Card.parse(card)
            for card, held in state.cards.items()
            if held.learned == self.day.study_day and card not in state.begun_by_miss
        ]
        asked = (
            card
            for card in self.answered["new"]
            if card.rung != SPELLING and not _imported(self.first_answers[card])
        )
        items = [*self._pages("new"), *(item for card in asked for item in card.items)]
        return [*dict.fromkeys(items), *(card for card in spellings if card.rung == SPELLING)]

    @property
    def retaught_instead(self) -> bool:
        """Whether New holds nothing all day because what was missed, and is taught again, has its
        places (009)."""
        if self.new or self.met:
            return False
        state, today = self.day.state, self.day.study_day
        withdrawn = {item for item, day in state.withdrawn.items() if day == today}
        retaught = {
            item
            for item, page in state.taught.items()
            if page.day == today and page.reason == "reteach"
        }
        places = withdrawn.union(retaught, self.day.plan.reteach)
        return len(places) >= self.day.settings.new_budget > 0

    @property
    def reading(self) -> int:
        return self.day.plan.reading["reading"]

    @cached_property
    def words_read(self) -> int:
        """As the day's reading counts them: a line read twice in a text is read once (013)."""
        pack = self.day.library.pack
        read = {
            (read.text or read.passage, read.passage)
            for day, read in self.day.state.reads
            if day == self.day.study_day and read.modality == "reading"
        }
        known = (
            pack.passage_index[passage] for _, passage in read if passage in pack.passage_index
        )
        return int(sum(pack.passage_words[index] for index in known))

    def _pages(self, reason: Literal["lesson", "new"]) -> list[str]:
        """The items whose page came up so today."""
        return [
            item
            for item, page in self.day.state.taught.items()
            if page.day == self.day.study_day and page.reason == reason
        ]

    @cached_property
    def first_answers(self) -> Mapping[Card, Reviewed | Missed]:
        """What the learner first said of each card today, in order."""
        first: dict[Card, Reviewed | Missed] = {}
        for event in self.day.morning.events:
            match event.payload:
                case Reviewed(card=card) as answer:
                    first.setdefault(Card.parse(card), answer)
                case Missed() as miss:
                    for card in self._failed_by(miss):
                        first.setdefault(card, miss)
                case _:
                    pass
        return first

    def _failed_by(self, miss: Missed) -> list[Card]:
        """The cards a miss in a text fails: that of the spelling it was missed in, or the first
        ones where there is none (013)."""
        cards = [card for card in map(Card.parse, self.day.state.cards) if miss.item in card.items]
        own = [c for c in cards if c.rung in NEW_RUNGS and c.spelling == miss.spelling]
        return own or [card for card in cards if card.rung in FIRST_RUNGS]

    @cached_property
    def answered(self) -> Mapping[Part, list[Card]]:
        """The cards answered today by the part they were first asked in, the latest first."""
        found: dict[Part, list[Card]] = {"lessons": [], "reviews": [], "new": []}
        for card in reversed([*self.first_answers]):
            part = self._asked_in(card)
            if part is not None:
                found[part].append(card)
        return found

    def _asked_in(self, card: Card) -> Part | None:
        """None for a card that a lesson read since has dropped."""
        if _typed(self.first_answers[card]):
            return "reviews"
        if card.id not in self.day.state.cards:
            return None
        if not self.day.first_asked_today(card.id):
            return "reviews"
        return "lessons" if begun_by_lesson(card, self.day.state) else "new"

    @cached_property
    def missed(self) -> Mapping[Part, list[Card]]:
        """Those that failed at their first answer, since a miss is asked again until it is right.
        A word typed wrong is no miss: it is read next as if it had been right."""

        def failed(answer: Reviewed | Missed) -> bool:
            return isinstance(answer, Missed) or not (answer.passed or _typed(answer))

        return {
            part: [card for card in cards if failed(self.first_answers[card])]
            for part, cards in self.answered.items()
        }

    @cached_property
    def begun(self) -> Set[str]:
        """The items first met or asked today, but not those only marked known."""
        cards = (*self.answered["lessons"], *self.answered["new"])
        return {*self._pages("new"), *self.lessons_read, *(i for c in cards for i in c.items)}


def _imported(answer: Reviewed | Missed) -> bool:
    return isinstance(answer, Reviewed) and answer.method == "import"


def _typed(answer: Reviewed | Missed) -> bool:
    if isinstance(answer, Missed):
        return False
    return answer.method == "typed" and Card.parse(answer.card).rung == CLOZE
