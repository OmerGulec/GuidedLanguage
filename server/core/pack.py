import hashlib
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import cached_property
from typing import Literal

import numpy as np
from numpy.typing import NDArray

type Display = Literal["full", "excerpt", "analysis"]
type GrammarKind = Literal["use", "formation", "system"]
# What a word does in a sentence, which the reading page colours it by.
type Role = Literal["thing", "action", "describing", "other"]
# How polite a text is, shown in its source line: "mixed" where both run through it, as in a family
# chatting with a stranger.
type Register = Literal["casual", "polite", "mixed"]

PASSAGE_ID_LENGTH = 16


@dataclass(frozen=True, slots=True)
class Source:
    id: str
    name: str
    license: str
    display: Display
    # Where a passage can be read at its source: a URL, with {position} in it where the source
    # numbers its texts and {page} where it names them.
    link: str

    def address(self, position: int, text: str | None = None) -> str:
        """Where a text is, or a passage on its own, which knows only its position."""
        page = "" if text is None else text.removeprefix(f"{self.id}-")
        return self.link.format(position=position, page=page)


@dataclass(frozen=True, slots=True)
class Word:
    id: str
    spellings: tuple[str, ...]
    readings: tuple[str, ...]
    glosses: tuple[str, ...]
    common: bool
    role: Role


@dataclass(frozen=True, slots=True)
class GrammarItem:
    id: str
    kind: GrammarKind
    # What must be known first (009); a system counts once it has been introduced.
    prerequisites: tuple[str, ...]
    # Nuance never counts as unknown (007).
    nuance: bool
    # Its place in the authored order grammar is taught in (009); none where the order does not
    # list it.
    position: int | None = None


@dataclass(frozen=True, slots=True)
class Passage:
    id: str
    source: str
    position: int
    text: str


@dataclass(frozen=True, slots=True)
class Line:
    passage: str
    # Who says it, as the source names them.
    speaker: str


@dataclass(frozen=True, slots=True)
class Text:
    """A whole piece of real Japanese as its source has it, its lines in order. A Tatoeba
    sentence is a text of one line, and is kept only as its passage."""

    id: str
    source: str
    # Where its source has it, which the source's link takes; a line's passage cannot say, since
    # one sentence (はい) is in thousands of texts.
    position: int
    lines: tuple[Line, ...]
    # When it was written, where its source records it.
    written: date | None
    # None where no line says enough to tell.
    register: Register | None


@dataclass(frozen=True, slots=True)
class Occurrence:
    passage: str
    item: str
    spelling: str
    phonetic: bool
    start: int
    end: int
    # That the item is the one meant here: 1 for a word; for a grammar use, its share of the
    # form found at this span (006).
    probability: float


def passage_id(source: str, text: str) -> str:
    normalised = unicodedata.normalize("NFKC", text).strip()
    return hashlib.sha256(f"{source}\n{normalised}".encode()).hexdigest()[:PASSAGE_ID_LENGTH]


@dataclass(frozen=True, slots=True)
class Column:
    item: str
    # None when the spelling writes the sound directly: any card linking sound and meaning counts.
    spelling: str | None


def in_latin_letters(spelling: str) -> bool:
    """Whether a word is written in Latin letters, narrow or wide, and in no others."""
    letters = [character for character in spelling if character.isalpha()]
    return bool(letters) and all("LATIN" in unicodedata.name(letter, "") for letter in letters)


@dataclass(frozen=True, slots=True, eq=False)
class Grouped:
    """The places of an array put together by the number each holds, so that those of a few numbers
    are found without going through the rest."""

    places: NDArray[np.int32]
    # Where each number's places start, which ends with how many there are.
    starts: NDArray[np.int64]

    def holding(self, numbers: NDArray[np.integer]) -> NDArray[np.int32]:
        """The places that hold the numbers given, one number after another, each in order."""
        starts, sizes = self.starts[numbers], self.starts[numbers + 1] - self.starts[numbers]
        before = np.cumsum(sizes) - sizes
        return self.places[np.repeat(starts - before, sizes) + np.arange(sizes.sum())]


def grouped(array: NDArray[np.int32], numbers: int) -> Grouped:
    starts = np.zeros(numbers + 1, dtype=np.int64)
    np.cumsum(np.bincount(array, minlength=numbers), out=starts[1:])
    return Grouped(np.argsort(array, kind="stable").astype(np.int32), starts)


@dataclass(frozen=True, eq=False)
class Pack:
    passages: tuple[str, ...]
    # Each passage's place in passages.
    passage_index: Mapping[str, int]
    sources: tuple[str, ...]
    passage_sources: NDArray[np.int32]
    # Each passage's words and grammar forms as the page marks them, one for each place one
    # appears: what the day's reading counts (013).
    passage_words: NDArray[np.int32]
    columns: tuple[Column, ...]
    # Each appearance is one column present in one passage, at most once per passage, with the
    # highest probability it has there.
    appearance_passages: NDArray[np.int32]
    appearance_columns: NDArray[np.int32]
    appearance_probabilities: NDArray[np.float64]
    # Whether the passage's English uses one of the item's meanings, so that it is the item and
    # not another the analyser took it for: true of grammar, which the English seldom names.
    appearance_said: NDArray[np.bool_]
    grammar: Mapping[str, GrammarItem]
    texts: tuple[str, ...]
    text_sources: NDArray[np.int32]
    # The passage of each line of every text, text after text; a text's lines start at its
    # entry in text_starts, which ends with the number of lines.
    text_lines: NDArray[np.int32]
    text_starts: NDArray[np.int32]
    # Whether the app may offer each text: every line has English, and its source allows it.
    text_offered: NDArray[np.bool_]
    # Words the dictionary lacks, made by the analyser for a token no entry fits: they have no
    # meaning to teach.
    unlisted: frozenset[str] = frozenset()
    # Words in Latin letters, which every learner reads: they count as known, and none is taught.
    latin: frozenset[Column] = frozenset()

    @cached_property
    def item_columns(self) -> Mapping[str, Sequence[int]]:
        """Where each item's columns stand in columns."""
        places: dict[str, list[int]] = {}
        for place, column in enumerate(self.columns):
            places.setdefault(column.item, []).append(place)
        return places

    @cached_property
    def known_to_all(self) -> NDArray[np.float64]:
        """Per column, 1 where no learner has to know it: a word in Latin letters, and a shade of
        meaning that a grammar form only adds."""

        def known(column: Column) -> bool:
            grammar = self.grammar.get(column.item)
            return column in self.latin or (grammar is not None and grammar.nuance)

        return np.array([known(column) for column in self.columns], dtype=np.float64)

    @cached_property
    def of_word(self) -> NDArray[np.float64]:
        """Per column, 1 for a word and 0 for grammar."""
        return np.array([c.item not in self.grammar for c in self.columns], dtype=np.float64)

    @cached_property
    def text_index(self) -> Mapping[str, int]:
        """Each text's place in texts."""
        return {text: place for place, text in enumerate(self.texts)}

    @cached_property
    def line_texts(self) -> NDArray[np.int64]:
        """The text each line is of."""
        return np.repeat(np.arange(len(self.texts)), np.diff(self.text_starts))

    @cached_property
    def by_column(self) -> Grouped:
        """The appearances of each column."""
        return grouped(self.appearance_columns, len(self.columns))

    @cached_property
    def by_passage(self) -> Grouped:
        """The appearances in each passage."""
        return grouped(self.appearance_passages, len(self.passages))

    @cached_property
    def passage_items(self) -> NDArray[np.int64]:
        """How many appearances each passage holds."""
        return np.bincount(self.appearance_passages, minlength=len(self.passages))

    def appearances_in(
        self, passages: NDArray[np.integer]
    ) -> tuple[NDArray[np.int32], NDArray[np.int64]]:
        """The appearances in some passages, without going through the rest, and which of the
        passages given each is in."""
        places = np.repeat(np.arange(len(passages)), self.passage_items[passages])
        return self.by_passage.holding(passages), places
