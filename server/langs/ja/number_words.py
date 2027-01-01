"""The numbers that are one word with what they count (007): 二日 is ふつか, which neither 二 nor 日
shows. Others stay a number and its counter.

They are found by how the two are read together, so that 一日 is ついたち in 四月一日 and いちにち
in 一日かかる, and the 三日 of 二、三日 is no みっか."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

from langs.ja.analyser import Lexicon, is_kana, joined
from langs.ja.content import rows
from langs.ja.counters import Counters, is_number, plain
from langs.ja.dictionary import Entry
from langs.ja.number_contexts import IN_KANA
from langs.ja.numbers import heard_together, in_kanji
from langs.ja.tokens import Token

FIGURES = re.compile(r"\d")

# By how each is written in kanji and how it is read then.
type NumberWords = Mapping[tuple[str, str], Entry]


def read_number_words(path: Path, entries: Mapping[int, Entry]) -> NumberWords:
    found: dict[tuple[str, str], Entry] = {}
    for number, written, reading in rows(path):
        entry = entries.get(int(number))
        if entry is None or written not in entry.spellings or reading not in entry.readings:
            raise ValueError(f"{written} ({reading}) is not its entry's")
        found[written, reading] = entry
    return found


def words_with_numbers(
    tokens: Sequence[Token], lexicon: Lexicon, counters: Counters, number_words: NumberWords
) -> list[tuple[Token, Entry | None]]:
    """The words of a text, among them the numbers that are words."""
    words = list(lexicon.words(tokens))
    numbers = _number_words(tokens, lexicon, counters, number_words)
    if not numbers:
        return words

    apart = [
        (word, entry)
        for word, entry in words
        if not any(number.start < word.end and word.start < number.end for number, _ in numbers)
    ]
    return sorted([*apart, *numbers], key=lambda found: found[0].start)


def _number_words(
    tokens: Sequence[Token], lexicon: Lexicon, counters: Counters, number_words: NumberWords
) -> list[tuple[Token, Entry]]:
    if not number_words or not any(map(is_number, tokens)):
        return []
    beside = heard_together(tokens, counters, lexicon)
    longest = max(len(written) for written, _ in number_words)

    found: list[tuple[Token, Entry]] = []
    at = 0
    while at < len(tokens):
        end = at + 1
        if is_number(tokens[at]) and not _ends_number(tokens, at):
            for stop in range(min(at + longest, len(tokens)), at, -1):
                run = tokens[at:stop]
                heard = [
                    beside[token.start].kana
                    if token.start in beside
                    else lexicon.reading_here(token)
                    for token in run
                ]
                word = _listed(run, "".join(heard), number_words)
                if word is not None:
                    found.append(word)
                    end = stop
                    break
        at = end
    return found


def _ends_number(tokens: Sequence[Token], at: int) -> bool:
    """Whether a token goes on a number begun before it, as the 四 of 二十四日."""
    return at > 0 and is_number(tokens[at - 1]) and tokens[at - 1].end == tokens[at].start


def _listed(
    run: Sequence[Token], heard: str, number_words: NumberWords
) -> tuple[Token, Entry] | None:
    if any(before.end != after.start for before, after in pairwise(run)):
        return None
    surface = "".join(token.surface for token in run)
    if is_kana(surface):
        entries = [e for (_, reading), e in number_words.items() if reading == surface]
        return (joined(run), entries[0]) if entries else None

    first, *rest = (token.surface for token in run)
    written = in_kanji(plain("".join([IN_KANA.get(first, first), *rest])))
    entry = number_words.get((written, heard))
    if entry is None:
        return None
    # Figures aside, as it is written here: ひと月 and not 一月.
    is_as_listed = surface in entry.spellings and not FIGURES.search(surface)
    base = surface if is_as_listed else written
    return replace(
        joined(run), lemma=written, base=base, reading=heard, written_reading=heard
    ), entry
