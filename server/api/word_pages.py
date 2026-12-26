"""Word pages, written ahead of time: a line to remember a word by, its kanji, the words it is mixed
up with, and what its questions offer. A word without one is shown from the dictionary alone and
marked by the learner."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from pydantic import BaseModel, TypeAdapter, model_validator

from store.paths import KANJI, WORD_PAGES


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
    # The choices are as the dictionary lists them, where the sentence has another form.
    listed: bool
    others: list[OtherWord]


class WordPage(BaseModel):
    id: str
    # The spelling the page is written for.
    word: str
    reading: str
    # The last mora said high, 0 where the voice never drops; none where the accent is not known.
    accent: int | None
    means: str
    hook: str
    # The sentence the word is met in, whose English shows its meaning.
    passage: str
    wrong_readings: list[str]
    wrong_meanings: list[str]
    mixed: list[MixedUp]
    gap: Gap | None

    @model_validator(mode="after")
    def _no_wrong_choice_is_right(self) -> Self:
        choices = [
            (self.reading, self.wrong_readings),
            (self.means, self.wrong_meanings),
        ]
        if self.gap is not None:
            choices.append((self.gap.answer, [other.form for other in self.gap.others]))
            if not self.gap.others:
                raise ValueError(f"{self.word}: its gap offers no other word")
        for right, wrong in choices:
            if len({right, *wrong}) != len(wrong) + 1:
                raise ValueError(f"{self.word}: {right} is offered twice, or a wrong choice is")
        return self


@dataclass(frozen=True, slots=True)
class WordPages:
    by_word: Mapping[str, WordPage]
    kanji: Mapping[str, Kanji]


NO_WORD_PAGES = WordPages({}, {})


def read_word_pages(words: Path = WORD_PAGES, kanji: Path = KANJI) -> WordPages:
    """Every page in the folder's files, by word, and the card of each kanji."""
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
    return WordPages(by_word, cards)
