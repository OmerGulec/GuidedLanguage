"""Word pages, written ahead of time: a line to remember a word by, its kanji, the words it is mixed
up with, and what its questions offer; and what is asked of a word in another spelling. A word
without a page is shown from the dictionary alone and marked by the learner."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
from typing import Annotated, Self

from pydantic import BaseModel, Field, TypeAdapter, model_validator

from store.paths import KANJI, SPELLINGS, WORD_PAGES

# What a meaning says in parentheses: what it is said of, or when.
ASIDE = re.compile(r" ?\([^()]*\)")


class MixedUp(BaseModel):
    """A word a learner takes for this one."""

    word: str
    reading: str
    means: str
    # What tells the two apart.
    apart: str


class SeenIn(BaseModel):
    """A word that shows a kanji at work."""

    word: str
    reading: str
    means: str


class Kanji(BaseModel):
    means: str
    seen_in: list[SeenIn]


class OtherWord(BaseModel):
    form: str
    # Why it does not fit the gap, told to a learner who picks it.
    why: str | None


class Gap(BaseModel):
    """A real sentence with the word taken out, and the words to choose from."""

    passage: str
    start: int
    end: int
    answer: str
    others: list[OtherWord]


class WordPage(BaseModel):
    id: str
    # The spelling the page is written for.
    word: str
    reading: str
    # The last mora said high, 0 where the voice never drops; none where the accent is not known.
    accent: int | None
    means: str
    # None for a word so plain that a line to remember it by would only be in the way.
    hook: str | None
    # The sentence the word is met in, whose English shows its meaning.
    passage: str
    wrong_readings: list[str]
    wrong_meanings: list[str]
    mixed: list[MixedUp]
    gap: Gap | None

    @model_validator(mode="after")
    def _no_wrong_choice_is_right(self) -> Self:
        _tell_apart(self.word, self.reading, self.wrong_readings)
        tell_meanings_apart(self.word, self.means, self.wrong_meanings)
        if self.gap is not None:
            _tell_apart(self.word, self.gap.answer, [other.form for other in self.gap.others])
            if not self.gap.others:
                raise ValueError(f"{self.word}: its gap offers no other word")
        return self


class Narrower(BaseModel):
    """What a spelling means where it says less than the word: 観る is watching, not all seeing."""

    means: str
    wrong_meanings: list[str]
    # What tells it from the word's usual spelling.
    apart: str


class Spelling(BaseModel):
    """A word's other spelling, besides the one most common in the library, and what is asked in
    it."""

    id: str
    spelling: str
    reading: str
    # Whether a learner who has not met the word yet begins with this spelling.
    first: bool
    wrong_readings: Annotated[list[str], Field(min_length=1)]
    # None where the two mean the same.
    narrower: Narrower | None
    # A sentence to meet the word in, so written; none where the page's own is clearer.
    passage: str | None

    @model_validator(mode="after")
    def _no_wrong_choice_is_right(self) -> Self:
        _tell_apart(self.spelling, self.reading, self.wrong_readings)
        if self.narrower is not None:
            tell_meanings_apart(self.spelling, self.narrower.means, self.narrower.wrong_meanings)
        return self


def _tell_apart(word: str, right: str, wrong: Sequence[str]) -> None:
    if len({right, *wrong}) != len(wrong) + 1:
        raise ValueError(f"{word}: {right} is offered twice, or a wrong choice is")


def as_choice(meaning: str) -> str:
    """A meaning as it is offered among others, without its asides. The right one has them more
    often than the wrong ones, so they would give it away."""
    return ASIDE.sub("", meaning).strip()


def tell_meanings_apart(word: str, right: str, wrong: Sequence[str]) -> None:
    """Refuses meanings that can't be told apart without their asides: one that hides its "not",
    and one left with nothing to say, or with only what another says."""
    meanings = (right, *wrong)
    for meaning in meanings:
        if "(not)" in meaning or {*"()"} & {*as_choice(meaning)}:
            raise ValueError(f"{word}: {meaning!r} can't be offered without its parentheses")

    for one, other in permutations(map(as_choice, meanings), 2):
        if _senses(one) <= _senses(other):
            raise ValueError(f"{word}: {one!r} says nothing that {other!r} doesn't")


def _senses(meaning: str) -> set[str]:
    senses = (sense.strip().removeprefix("to ") for sense in re.split("[,;]", meaning))
    return {sense for sense in senses if sense}


@dataclass(frozen=True, slots=True)
class WordPages:
    by_word: Mapping[str, WordPage]
    kanji: Mapping[str, Kanji]
    # By word, in the order they are taken up, the most used first.
    spellings: Mapping[str, Spelling]


NO_WORD_PAGES = WordPages({}, {}, {})


def read_word_pages(
    words: Path = WORD_PAGES, kanji: Path = KANJI, spellings: Path = SPELLINGS
) -> WordPages:
    """Every page in the folder's files, by word, the card of each kanji, and each word's other
    spelling."""
    written = TypeAdapter(list[WordPage])
    pages = [
        page
        for path in sorted(words.glob("*.json"))
        for page in written.validate_json(path.read_text(encoding="utf-8"))
    ]
    by_word = {page.id: page for page in pages}
    if len(by_word) != len(pages):
        raise ValueError("a word has two pages")
    cards = TypeAdapter(dict[str, Kanji]).validate_json(kanji.read_text(encoding="utf-8"))
    others = TypeAdapter(list[Spelling]).validate_json(spellings.read_text(encoding="utf-8"))
    by_other = {other.id: other for other in others}
    if len(by_other) != len(others):
        raise ValueError("a word has two other spellings")
    return WordPages(by_word, cards, by_other)
