from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import assert_never

import numpy as np
from numpy.typing import NDArray

from core.card_state import CardState
from core.cards import RECOGNIZE, SPELLING, Card
from core.events import NOT_TOLD, Modality
from core.memory import recall
from core.pack import Column, Pack
from core.settings import Readings, Settings
from core.state import State, starting


@dataclass(frozen=True, slots=True, eq=False)
class Values:
    """How well a learner holds each of a pack's columns at an instant (013)."""

    # With the readings the learner sees printed: what unknowns are counted from.
    counted: NDArray[np.float64]
    # With nothing printed over it: what decides whether its reading is.
    unaided: NDArray[np.float64]


def value(card: CardState | None, at: datetime, settings: Settings) -> float:
    if card is None or not card.passed:
        return 0.0
    chance = recall(card.memory, at, settings)
    return 1.0 if chance >= settings.retention else chance


def values(
    state: State,
    pack: Pack,
    spellings: Mapping[str, str | None],
    settings: Settings,
    at: datetime,
    modality: Modality,
) -> Values:
    """Each column by the best card that lets the learner understand it. `spellings` is each word's
    most common one, which a mark is about where it does not say."""
    by_spelling: dict[tuple[str, str], float] = {}
    by_sound: dict[str, float] = {}
    by_ear: dict[str, float] = {}
    by_sentence: dict[str, float] = {}
    for card_id, card_state in state.cards.items():
        card, card_value = Card.parse(card_id), value(card_state, at, settings)
        item = card.items[0]
        if card.rung in (RECOGNIZE, SPELLING) and card.spelling is not None:
            spelled = item, card.spelling
            by_spelling[spelled] = max(by_spelling.get(spelled, 0.0), card_value)
        if card.rung in (RECOGNIZE, "listen"):
            by_sound[item] = max(by_sound.get(item, 0.0), card_value)
        if card.rung == "listen":
            by_ear[item] = card_value
        if card.rung == "sentence":
            by_sentence[item] = card_value

    known_without_reviews = {
        item: value(starting(item, mark, settings), at, settings)
        for item, mark in state.marks.items()
        if mark.status == "known" and item not in by_sound and item not in by_sentence
    }
    ignored = {item for item, mark in state.marks.items() if mark.status == "ignored"}

    def marked_in(item: str) -> str | None:
        mark = state.marks.get(item)
        return spellings.get(item) if mark is None or mark.spelling == NOT_TOLD else mark.spelling

    def held(column: Column) -> tuple[float, float]:
        item, spelling = column.item, column.spelling
        grammar = pack.grammar.get(item)
        if column in pack.latin or item in ignored or (grammar is not None and grammar.nuance):
            return 1.0, 1.0
        # A grammar use is understood by ear as by eye through its sentence card (013).
        if grammar is not None:
            understood = by_sentence.get(item, known_without_reviews.get(item, 0.0))
            return understood, understood
        if modality == "listening":
            return by_ear.get(item, 0.0), by_ear.get(item, 0.0)

        marked = known_without_reviews.get(item, 0.0)
        sound = by_sound.get(item, marked)
        if spelling is None:
            return sound, sound
        own = by_spelling.get((item, spelling), marked if marked_in(item) == spelling else 0.0)
        return max(own, sound) if _printed(settings.readings, own) else own, own

    counted = pack.known_to_all.copy()
    unaided = counted.copy()
    # Every other column is of an item the learner has nothing on.
    for item in {*by_sound, *by_sentence, *by_ear, *state.marks, *(i for i, _ in by_spelling)}:
        for place in pack.item_columns.get(item, ()):
            counted[place], unaided[place] = held(pack.columns[place])
    return Values(counted, unaided)


def _printed(readings: Readings, unaided: float) -> bool:
    """Whether the reading of a word is printed over a spelling held so well without it."""
    match readings:
        case "off":
            return False
        case "unknown":
            return unaided == 0.0
        case "kanji":
            return True
        case _:
            assert_never(readings)
