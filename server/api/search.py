"""Finding words and grammar in the Dictionary by what a learner types: Japanese as they saw or
heard it, English, or Japanese in Latin letters."""

import re
import unicodedata
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field

from langs.ja.lookup import Lookup
from langs.ja.romaji import kana

# Of one letter, only what is exactly it: nearly every meaning has a word that starts with it.
SHORTEST_PART = 2
ASIDE = re.compile(r"\([^)]*\)")
SEPARATOR = re.compile(r"[;,]")
OPENING = re.compile(r"^(?:to|a|an|the) (?=\S)")


@dataclass(frozen=True, slots=True)
class Hits:
    """Item ids, words with the most common first, then grammar in the order it is taught."""

    # Written, read or meaning exactly what was typed.
    whole: list[str] = field(default_factory=list[str])
    # What an inflected form is made of, in the order it stands.
    made_of: list[str] = field(default_factory=list[str])
    # What it is a part of.
    within: list[str] = field(default_factory=list[str])


class Search:
    def __init__(self, lookup: Lookup, meanings: Mapping[str, str]) -> None:
        self._lookup = lookup
        self._meanings = [(id, _searchable(meaning)) for id, meaning in meanings.items()]

    def find(self, typed: str) -> Hits:
        text = " ".join(unicodedata.normalize("NFKC", typed).split())
        if text == "":
            return Hits()
        return self._in_english(text.lower()) if text.isascii() else self._in_japanese(text)

    def _in_japanese(self, text: str) -> Hits:
        whole = self._lookup.written_so(text)
        made_of = self._lookup.made_of(text)
        if set(made_of) <= set(whole):
            made_of = []
        shown = {*whole, *made_of}
        within = [id for id in self._lookup.holding(text) if id not in shown]
        return Hits(whole, made_of, within)

    def _in_english(self, text: str) -> Hits:
        """What means it, then what is read as it spells (taberu), then what has it in its
        meaning, as a word before as the start of one."""
        wanted = OPENING.sub("", text)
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
        return Hits(list(whole), [], [*words, *starts])

    def _meaning(self, piece: str) -> Iterator[str]:
        return (id for id, meaning in self._meanings if piece in meaning)


def _searchable(meaning: str) -> str:
    """A meaning with each of its parts between bars, and what stands in brackets after them, so
    that "to want (a thing), to ask for" is want and ask for: |want|ask for| (a thing)."""
    meaning = meaning.lower()
    parts = SEPARATOR.split(ASIDE.sub(" ", meaning))
    said = [OPENING.sub("", " ".join(part.split())) for part in parts]
    return f"|{'|'.join(said)}| {' '.join(ASIDE.findall(meaning))}"
