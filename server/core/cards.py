from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

type Goal = Literal["reader", "listener", "kanji", "complete"]
type LadderKind = Literal[
    "kana", "word", "phrase", "grammar", "formation", "kanji", "kanji reading", "contrast"
]


@dataclass(frozen=True, slots=True)
class Rung:
    name: str
    goals: frozenset[Goal]
    needs_sound: bool = False
    needs_keyboard: bool = False


_ALL: frozenset[Goal] = frozenset({"reader", "listener", "kanji", "complete"})
_LISTENING: frozenset[Goal] = frozenset({"listener", "complete"})
_KANJI: frozenset[Goal] = frozenset({"kanji", "complete"})
_COMPLETE: frozenset[Goal] = frozenset({"complete"})
# From its spelling, then from its meaning: a real sentence with a gap for the word.
RECOGNIZE = "recognize"
GAP = "gap"
# The word typed into that sentence.
CLOZE = "cloze"
# How a word is read in a spelling other than the one it was learned in. A word has one for each
# such spelling, so it is on no ladder: nothing waits for it.
SPELLING = "spelling"
_WORD = (
    Rung(RECOGNIZE, _ALL),
    Rung(GAP, _ALL),
    Rung("listen", _LISTENING, needs_sound=True),
    Rung(CLOZE, _COMPLETE, needs_keyboard=True),
    Rung("pitch", _COMPLETE, needs_sound=True),
)

LADDERS: dict[LadderKind, tuple[Rung, ...]] = {
    "kana": (Rung("read", _ALL), Rung("hear", _LISTENING, needs_sound=True)),
    "word": _WORD,
    "phrase": _WORD,
    "grammar": (Rung("sentence", _ALL), Rung(CLOZE, _COMPLETE, needs_keyboard=True)),
    # No goal has `undo` until its card can show a known verb in the form; until then a
    # formation is taught by its page alone.
    "formation": (Rung("undo", frozenset()), Rung("build", _COMPLETE, needs_keyboard=True)),
    "kanji": (Rung("meaning", _KANJI),),
    "kanji reading": (Rung("reading", _KANJI),),
    "contrast": (Rung("contrast", _ALL),),
}
FIRST_RUNGS = frozenset(ladder[0].name for ladder in LADDERS.values())
# The cards a day's new budget is spent on.
NEW_RUNGS = FIRST_RUNGS | {SPELLING}
_ON_LADDERS = {rung.name: rung for ladder in LADDERS.values() for rung in ladder}
RUNGS = _ON_LADDERS | {SPELLING: Rung(SPELLING, _ALL)}
# What is asked of an item whatever the learner's goal.
ASKED_BY_ALL = frozenset(rung.name for rung in _ON_LADDERS.values() if rung.goals == _ALL)


def ladder(kind: LadderKind, goal: Goal) -> tuple[Rung, ...]:
    return tuple(rung for rung in LADDERS[kind] if goal in rung.goals)


# A learner's cards are read from their ids many times over for every answer.
CARDS_KEPT = 100_000


@dataclass(frozen=True, slots=True)
class Card:
    items: tuple[str, ...]
    spelling: str | None
    rung: str

    @property
    def subject(self) -> str:
        """What the card asks about: its item, or its item in one spelling."""
        subject = "+".join(self.items)
        return subject if self.spelling is None else f"{subject}@{self.spelling}"

    @property
    def id(self) -> str:
        return f"{self.subject}/{self.rung}"

    @staticmethod
    @lru_cache(CARDS_KEPT)
    def parse(card_id: str) -> Card:
        subject, rung = card_id.rsplit("/", 1)
        items, _, spelling = subject.partition("@")
        return Card(tuple(items.split("+")), spelling or None, rung)
