"""A text's register (glossary), read from how its lines end."""

from collections.abc import Iterable, Sequence
from typing import Literal

from core.pack import Register
from langs.ja.analyser import Token

type Politeness = Literal["polite", "plain"]

AUXILIARY = "助動詞"
# UniDic's lemmas of the polite auxiliaries, whatever their form (でしょう, ました, ません).
POLITE = frozenset({"です", "ます"})
PREDICATES = frozenset({"動詞", "形容詞", AUXILIARY})
# A text is polite, or casual, when at least this share of its lines that say something are; a
# polite chat still has its casual reactions (いいなあ).
CLEAR = 2 / 3


def politeness(tokens: Sequence[Token]) -> Politeness | None:
    """Polite when any clause ends politely, plain when the line has a predicate but none does,
    and None for a line without one (はい, パジャマ), which says nothing either way."""
    if any(t.part_of_speech == AUXILIARY and t.lemma in POLITE for t in tokens):
        return "polite"
    if any(t.part_of_speech in PREDICATES for t in tokens):
        return "plain"
    return None


def register(lines: Iterable[Politeness | None]) -> Register | None:
    counted = [line for line in lines if line is not None]
    if not counted:
        return None
    polite = counted.count("polite") / len(counted)
    if polite >= CLEAR:
        return "polite"
    if polite <= 1 - CLEAR:
        return "casual"
    return "mixed"
