"""Where an item stands with a learner, and what comes of it next (docs/dictionary.md)."""

from collections import defaultdict
from collections.abc import Mapping, Set
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import cached_property
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from api.study import GOAL
from core.candidates import Ranking, first_card, learned_in, lessons_waiting, showable
from core.card_state import CardState
from core.cards import FIRST_RUNGS, GAP, NEW_RUNGS, RUNGS, Card
from core.days import next_boundary, study_day
from core.settings import Settings
from core.state import State, starting
from core.values import value

# As a teacher marks it: held now, perhaps forgotten, missed when last asked, or not met yet.
type Standing = Literal["held", "fading", "missed", "coming"]


class Coming(BaseModel):
    """What brings an item next: New, its lesson in Lessons, its first question, its page again,
    its question in today's reviews, or nothing."""

    when: Literal["new", "lesson", "question", "again", "reviews", "never"]


class Back(BaseModel):
    """Its question comes in the reviews of a later day."""

    when: Literal["days"] = "days"
    days: int


type WhatNext = Annotated[Coming | Back, Field(discriminator="when")]


@dataclass(frozen=True)
class Standings:
    """Where every item stands with a learner now, worked out as it is asked for."""

    state: State
    ranking: Ranking
    settings: Settings
    now: datetime

    @cached_property
    def today(self) -> date:
        return study_day(self.now, self.settings)

    @cached_property
    def _cards(self) -> Mapping[str, list[tuple[Card, CardState]]]:
        cards: dict[str, list[tuple[Card, CardState]]] = defaultdict(list)
        for id, held in self.state.cards.items():
            card = Card.parse(id)
            for item in card.items:
                cards[item].append((card, held))
        return cards

    @cached_property
    def learned(self) -> Mapping[str, float]:
        """Every item learned here or elsewhere, by how well it is held when today ends, as the
        day's reviews count it (013): the best of its first cards, or its mark where it was never
        asked. A formation, which has no question, is held once it was met or marked."""
        state, settings = self.state, self.settings
        at = next_boundary(self.now, settings)
        learned = {
            item: value(starting(item, mark, settings), at, settings)
            for item, mark in state.marks.items()
            if mark.status == "known"
        }
        for item, cards in self._cards.items():
            first = [value(held, at, settings) for card, held in cards if card.rung in FIRST_RUNGS]
            if first:
                learned[item] = max(first)
        for item, grammar in self.ranking.grammar.items():
            if grammar.kind == "formation" and (item in state.introduced or item in learned):
                learned[item] = 1.0
        return {item: held for item, held in learned.items() if not self.ignores(item)}

    def ignores(self, item: str) -> bool:
        mark = self.state.marks.get(item)
        return mark is not None and mark.status == "ignored"

    def learned_in(self, word: str) -> Set[str | None]:
        cards = (card for card, _ in self._cards.get(word, ()))
        return learned_in(word, cards, self.state, self.ranking)

    def met(self, item: str) -> bool:
        return item in self.learned or item in self.state.introduced

    def standing(self, item: str) -> Standing:
        match self.learned.get(item):
            case None:
                return "coming"
            case 1.0:
                return "held"
            case 0.0:
                return "missed"
            case _:
                return "fading"

    @cached_property
    def lessons(self) -> list[str]:
        """Grammar whose lesson Lessons will bring, in the order it does."""
        return lessons_waiting(self.state, self.ranking)

    @cached_property
    def came_along(self) -> frozenset[str]:
        """Learned grammar that the learner has yet to have a lesson on here."""
        return frozenset(item for item in self.lessons if item in self.learned)

    def next(self, item: str) -> Coming | Back:
        grammar = self.ranking.grammar.get(item)
        if grammar is not None and grammar.kind == "system":
            return Coming(when="never")
        if item in self.lessons:
            return Coming(when="lesson")
        if any(held.suspended for _, held in self._cards.get(item, ())):
            return Coming(when="again")

        due = self._due(item)
        if due is not None:
            days = (due - self.today).days
            return Back(days=days) if days > 0 else Coming(when="reviews")
        comes = item in self.ranking.teachable or item in self.state.chosen
        if item in self.learned or not comes:
            return Coming(when="never")
        return Coming(when="question" if item in self.state.taught else "new")

    def _due(self, item: str) -> date | None:
        """The study day one of its cards is next asked; none where none is waiting to be."""
        state, settings = self.state, self.settings
        every = self._cards.get(item, ())
        cards = [
            (card, held)
            for card, held in every
            if GOAL in RUNGS[card.rung].goals and showable(card, self.ranking)
        ]
        # After any answer on an item, a typed one too, its other cards wait the set spacing
        # (013). A word to be typed first is typed on the day its card is due.
        answers = [held.asked for _, held in every]
        if item in state.typed:
            answers.append(state.typed[item].at)
        latest = max(answers, default=self.now)
        rested = study_day(latest, settings) + timedelta(days=settings.spacing_days)
        read = [held.due for card, held in cards if card.rung in FIRST_RUNGS]
        read_on = study_day(min(read), settings) if read else None
        days: list[date] = []
        for card, held in cards:
            due = study_day(held.due, settings)
            # A gap question gives way to the word's reading, whose answer counts for it too.
            if card.rung == GAP and read_on is not None and read_on <= max(due, self.today):
                continue
            days.append(due if held.asked == latest else max(due, rested))
            if card.rung in NEW_RUNGS and card.subject in state.made_due:
                days.append(state.made_due[card.subject])

        if self._asks_mark(item) and not any(card.rung in FIRST_RUNGS for card, _ in cards):
            days.append(study_day(starting(item, state.marks[item], settings).memory.due, settings))
            days += [
                state.withdrawn[prerequisite] + timedelta(days=1)
                for prerequisite in self._prerequisites(item)
                if prerequisite in state.withdrawn
            ]
            if item in state.made_due:
                days.append(state.made_due[item])
        return min(days, default=None)

    def _asks_mark(self, item: str) -> bool:
        """Whether an item marked known has a question to check the mark by."""
        mark, card = self.state.marks.get(item), first_card(item, self.state, self.ranking)
        asked = card is not None and showable(card, self.ranking)
        return asked and mark is not None and mark.status == "known"

    def _prerequisites(self, item: str) -> tuple[str, ...]:
        grammar = self.ranking.grammar.get(item)
        return () if grammar is None else grammar.prerequisites

    def forgotten_by(self, item: str) -> list[str]:
        """The cards that fail when the learner says they forgot an item: its first ones that
        would not. None unless it stands as held with its question days away; anything else is in
        the reviews already."""
        if self.standing(item) != "held" or not isinstance(self.next(item), Back):
            return []
        first = [
            card.id
            for card, held in self._cards.get(item, ())
            if card.rung in FIRST_RUNGS and held.passed
        ]
        marked = first_card(item, self.state, self.ranking)
        return first or ([] if marked is None else [marked.id])
