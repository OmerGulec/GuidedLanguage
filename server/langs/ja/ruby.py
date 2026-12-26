"""Readings printed over kanji (ruby): over the kanji of a word only, never the kana around them,
so 食べる reads た over 食 alone."""

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from langs.ja.analyser import Lexicon, Link, hiragana
from langs.ja.dictionary import Entry
from langs.ja.tokens import Token

# ヶ and ヵ stand for 箇 (一ヶ月), so they are read as kanji are.
KANJI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff々〆ヵヶ]+")
# Kana, kanji and Japanese punctuation: where Japanese runs inside authored English text.
JAPANESE = re.compile(
    r"[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff01-\uff60]+"
)


@dataclass(frozen=True, slots=True)
class Ruby:
    """A reading over kanji at a span of a text, and the word it belongs to, if any: names and
    numbers belong to none."""

    start: int
    end: int
    kana: str
    word: Link | None


def ruby(
    tokens: Sequence[Token], words: Sequence[tuple[Token, Entry | None]], lexicon: Lexicon
) -> list[Ruby]:
    """Every reading over the kanji of a text, given its tokens and the words found in them."""
    found: list[Ruby] = []
    for word, entry in words:
        parts = [t for t in tokens if word.start <= t.start and t.end <= word.end]
        heard = "".join(lexicon.reading_here(t) for t in parts)
        link = lexicon.link(word, entry)
        found += _over(word.surface, _kana(word, entry, heard), word.start, link)

    taken = [(word.start, word.end) for word, _ in words]
    for token in tokens:
        if not any(start <= token.start and token.end <= end for start, end in taken):
            found += _over(token.surface, lexicon.reading_here(token), token.start, None)
    return sorted(found, key=lambda r: r.start)


def _kana(word: Token, entry: Entry | None, heard: str) -> str:
    """How a word is read where it stands, given how its parts are heard. A word written as the
    dictionary lists it is read as listed, since sounds change where words join (日曜日 is
    にちようび, not にちようひ)."""
    if entry is None or word.surface not in entry.spellings:
        return heard
    listed = [hiragana(r) for r in entry.readings]
    if heard in listed:
        return heard
    return max(listed, key=lambda r: _shared_start(r, heard), default=heard)


def _shared_start(a: str, b: str) -> int:
    shared = 0
    while shared < min(len(a), len(b)) and a[shared] == b[shared]:
        shared += 1
    return shared


def _over(surface: str, kana: str, start: int, word: Link | None) -> list[Ruby]:
    """The readings over each run of kanji in a surface read as kana. Where the kana around the
    kanji cannot be found in the reading, one reading over the whole surface."""
    if not KANJI.search(surface) or not kana or KANJI.search(kana):
        return []

    # Splitting on a captured pattern alternates kana and kanji runs, kana first.
    runs = re.split(f"({KANJI.pattern})", surface)
    pattern = "".join("(.+?)" if n % 2 else re.escape(hiragana(run)) for n, run in enumerate(runs))
    match = re.fullmatch(pattern, kana)
    if match is None:
        return [Ruby(start, start + len(surface), kana, word)]

    found: list[Ruby] = []
    position = start
    for n, run in enumerate(runs):
        if n % 2:
            found.append(Ruby(position, position + len(run), match.group(n // 2 + 1), word))
        position += len(run)
    return found


def japanese(text: str) -> Iterator[tuple[int, int]]:
    """Where Japanese runs in a text."""
    for match in JAPANESE.finditer(text):
        yield match.start(), match.end()
