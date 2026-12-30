"""Finding words and grammar in the Dictionary by what a learner types: Japanese as they saw or
heard it, English, or Japanese in Latin letters."""

import re
import unicodedata
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field, replace

from api.word_pages import ASIDE, SEPARATOR
from langs.ja.lookup import Lookup, Place
from langs.ja.romaji import kana

JAPANESE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff々〆]")
# What a Japanese keyboard leaves of a syllable half typed: たb.
UNFINISHED = re.compile(r"[a-z]+$")
# What stands around a word or a sentence that is no part of it.
MARKS = "。、,.!?…「」『』()【】〈〉《》\"'~♪ "
SENTENCE_ENDS = re.compile("[。!?]")
# Of one letter, only what is exactly it: nearly every meaning has a word that starts with it.
SHORTEST_PART = 2
CURLY_APOSTROPHE = "\N{RIGHT SINGLE QUOTATION MARK}"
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
    # The words of a sentence, in the order they stand, and what in it the dictionary lacks.
    sentence: list[Place] = field(default_factory=list[Place])
    lacking: list[str] = field(default_factory=list[str])


class Search:
    def __init__(self, lookup: Lookup, meanings: Mapping[str, str]) -> None:
        self._lookup = lookup
        self._meanings = [(id, _searchable(meaning)) for id, meaning in meanings.items()]

    def find(self, typed: str) -> Hits:
        text = " ".join(unicodedata.normalize("NFKC", typed).split())
        if JAPANESE.search(text) is None:
            return self._in_english(text.lower()) if text else Hits()
        ends = SENTENCE_ENDS.search(text) is not None
        text = text.strip(MARKS)
        hits = self._in_japanese(text)
        if not (hits.whole or hits.within) and UNFINISHED.search(text):
            text = UNFINISHED.sub("", text)
            hits = self._in_japanese(text)
        return self._with_its_sentence(hits, text, ends)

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

    def _with_its_sentence(self, hits: Hits, text: str, ends: bool) -> Hits:
        """Several words together, a line of one (結界だ), or what neither is a word, nor starts
        one, nor comes apart whole: its words with how it has them. Where it does come apart, that
        says more, with its grammar. `ends` is whether it had the mark of a sentence's end."""
        if hits.whole or hits.may_be or (hits.within and not hits.made_of):
            return hits
        places, lacking = self._lookup.in_sentence(text)
        if hits.made_of and len(places) < 2 and not (ends or self._lookup.is_line(text)):
            return hits
        return replace(hits, sentence=places, lacking=lacking)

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
    """A meaning with each of its parts between bars, and its asides after them, so that "to want
    (a thing), to ask for" is want and ask for: |want|ask for| (a thing)."""
    meaning = _plain(meaning)
    parts = SEPARATOR.split(ASIDE.sub(" ", meaning))
    said = [OPENING.sub("", " ".join(part.split())) for part in parts]
    return f"|{'|'.join(said)}| {' '.join(ASIDE.findall(meaning))}"
