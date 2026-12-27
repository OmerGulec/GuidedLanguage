"""Finding words and grammar in the Dictionary by what a learner types: Japanese as they saw or
heard it, English, or Japanese in Latin letters."""

import re
import unicodedata
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field

from langs.ja.lookup import Lookup
from langs.ja.romaji import kana

JAPANESE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff々〆]")
# What a Japanese keyboard leaves of a syllable half typed: たb.
UNFINISHED = re.compile(r"[a-z]+$")
# Of one letter, only what is exactly it: nearly every meaning has a word that starts with it.
SHORTEST_PART = 2
CURLY_APOSTROPHE = "\N{RIGHT SINGLE QUOTATION MARK}"
ASIDE = re.compile(r"\([^)]*\)")
SEPARATOR = re.compile(r"[;,]")
OPENING = re.compile(r"^(?:to|a|an|the) (?=\S)")


@dataclass(frozen=True, slots=True)
class Hits:
    """Item ids, words with the most common first, then grammar in the order it is taught."""

    # Written, read or meaning exactly what was typed.
    whole: list[str] = field(default_factory=list[str])
    # The words it may be a form of, where kana fits several.
    may_be: list[str] = field(default_factory=list[str])
    # What it is made of, in the order it stands, but for the word it may be.
    made_of: list[str] = field(default_factory=list[str])
    # What it is a part of.
    within: list[str] = field(default_factory=list[str])


class Search:
    def __init__(self, lookup: Lookup, meanings: Mapping[str, str]) -> None:
        self._lookup = lookup
        self._meanings = [(id, _searchable(meaning)) for id, meaning in meanings.items()]

    def find(self, typed: str) -> Hits:
        text = " ".join(unicodedata.normalize("NFKC", typed).split())
        if JAPANESE.search(text) is None:
            return self._in_english(text.lower()) if text else Hits()
        hits = self._in_japanese(text)
        if hits.whole or hits.within or UNFINISHED.search(text) is None:
            return hits
        return self._in_japanese(UNFINISHED.sub("", text))

    def _in_japanese(self, text: str) -> Hits:
        whole = self._lookup.written_so(text)
        holding = list(self._lookup.holding(text))
        parts = self._lookup.parts(text)
        words = [part.items for part in parts if part.is_word]
        if len(words) == len(parts) == 1 and len(whole) > 0:
            parts = []

        may_be = list(words[0]) if parts and len(words) == 1 and len(words[0]) > 1 else []
        made_of = dict.fromkeys(id for part in parts for id in part.items if id not in may_be)
        shown = {*whole, *may_be, *made_of}
        return Hits(whole, may_be, list(made_of), [id for id in holding if id not in shown])

    def _in_english(self, text: str) -> Hits:
        """What means it, then what is read as it spells (taberu), then what has it in its
        meaning, as a word before as the start of one."""
        wanted = OPENING.sub("", _plain(text))
        spelled = kana(text)
        read_so = [] if spelled is None else self._lookup.written_so(spelled)
        whole = dict.fromkeys([*self._meaning(f"|{wanted}|"), *read_so])
        if len(wanted) < SHORTEST_PART:
            return Hits(list(whole))

        words: list[str] = []
        starts: list[str] = []
        start = re.compile(rf"\b{re.escape(wanted)}(\b)?")
        for id, meaning in self._meanings:
            if wanted in meaning and id not in whole and (found := start.search(meaning)):
                (starts if found[1] is None else words).append(id)
        return Hits(list(whole), within=[*words, *starts])

    def _meaning(self, piece: str) -> Iterator[str]:
        return (id for id, meaning in self._meanings if piece in meaning)


def _plain(text: str) -> str:
    """Latin text without what a keyboard may add or leave out: accents and curly apostrophes."""
    letters = unicodedata.normalize("NFD", text.lower().replace(CURLY_APOSTROPHE, "'"))
    return "".join(letter for letter in letters if not unicodedata.combining(letter))


def _searchable(meaning: str) -> str:
    """A meaning with each of its parts between bars, and what stands in brackets after them, so
    that "to want (a thing), to ask for" is want and ask for: |want|ask for| (a thing)."""
    meaning = _plain(meaning)
    parts = SEPARATOR.split(ASIDE.sub(" ", meaning))
    said = [OPENING.sub("", " ".join(part.split())) for part in parts]
    return f"|{'|'.join(said)}| {' '.join(ASIDE.findall(meaning))}"
