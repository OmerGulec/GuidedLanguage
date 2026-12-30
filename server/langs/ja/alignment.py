"""Which part of a word is read as which part of its reading: しちごさん over 七, 五 and 三."""

import re
import unicodedata
from collections.abc import Sequence
from functools import cache

VOICE_MARKS = re.compile("[\u3099\u309a]")
NEVER_FIRST = frozenset("っんゃゅょー")
# How numbers are read in old words: ふたことみこと.
JAPANESE_NAMES = {"いち": "ひと", "に": "ふた", "さん": "み", "よん": "よ", "はち": "や"}
OTHER_START = 0.5


def divided(kana: str, alone: Sequence[str]) -> tuple[str, ...]:
    """A reading shared out over the parts it covers, to each what is nearest to how it is read
    alone."""
    return _divided(kana, tuple(alone))


def unvoiced(kana: str) -> str:
    """Kana without its marks of voice: ほん of ほん, ぼん and ぽん."""
    return VOICE_MARKS.sub("", unicodedata.normalize("NFD", kana))


@cache
def _divided(kana: str, alone: tuple[str, ...]) -> tuple[str, ...]:
    if len(alone) == 1:
        return (kana,)
    ways = [
        (kana[:end], *_divided(kana[end:], alone[1:]))
        for end in range(1, len(kana) - len(alone) + 2)
        if kana[end] not in NEVER_FIRST
    ]
    if not ways:
        return (kana, *("" for _ in alone[1:]))
    return min(ways, key=lambda way: sum(map(_apart, way, alone, strict=True)))


def _apart(kana: str, alone: str) -> float:
    """How far a reading is from how its part is read alone, a number in Japanese or not."""
    return min(_distance(kana, alone), _distance(kana, JAPANESE_NAMES.get(alone, alone)))


def _distance(kana: str, alone: str) -> float:
    """How many sounds apart two readings are, voiced or not, another first sound counting more."""
    kana, alone = unvoiced(kana), unvoiced(alone)
    row = list(range(len(alone) + 1))
    for n, sound in enumerate(kana, start=1):
        above, row = row, [n]
        for m, other in enumerate(alone, start=1):
            row.append(min(above[m] + 1, row[m - 1] + 1, above[m - 1] + (sound != other)))
    return row[-1] + (OTHER_START if kana[:1] != alone[:1] else 0)


def shared_start(a: str, b: str) -> int:
    """How many characters two readings begin with alike."""
    shared = 0
    while shared < min(len(a), len(b)) and a[shared] == b[shared]:
        shared += 1
    return shared
