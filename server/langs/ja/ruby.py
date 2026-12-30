"""Readings printed over kanji (ruby): over the kanji of a word only, never the kana around them,
so 食べる reads た over 食 alone."""

import re
import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from langs.ja.alignment import divided, shared_start
from langs.ja.analyser import Lexicon, Link, hiragana
from langs.ja.counters import Counters
from langs.ja.dictionary import Entry
from langs.ja.numbers import heard_together
from langs.ja.tokens import SUFFIX, Token

# ヶ and ヵ stand for 箇 (一ヶ月), so they are read as kanji are.
KANJI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff々〆ヵヶ]+")
# Kana, kanji and Japanese punctuation: where Japanese runs inside authored English text.
JAPANESE = re.compile(
    r"[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff01-\uff60]+"
)


@dataclass(frozen=True, slots=True)
class Ruby:
    """A reading over kanji at a span of a text, and the word it belongs to, if any: names and
    numbers belong to none, nor does what a word is read as only beside a number (ぽん)."""

    start: int
    end: int
    kana: str
    word: Link | None


def ruby(
    tokens: Sequence[Token],
    words: Sequence[tuple[Token, Entry | None]],
    lexicon: Lexicon,
    counters: Counters,
) -> list[Ruby]:
    """Every reading over the kanji of a text, given its tokens and the words found in them."""
    by_number = heard_together(tokens, counters, lexicon)

    def heard(token: Token) -> str:
        beside = by_number.get(token.start)
        return lexicon.reading_here(token) if beside is None else beside.kana

    found: list[Ruby] = []
    for word, entry in words:
        parts = [t for t in tokens if word.start <= t.start and t.end <= word.end]
        *rest, last = parts
        beside = [by_number[part.start] for part in parts if part.start in by_number]
        link: Link | None = lexicon.link(word, entry)
        if not beside:
            kana = _kana(word, entry, "".join(map(heard, parts)), lexicon)
        elif rest and not any(part.start in by_number for part in rest):
            # A word that ends in a number, as the 第一 of 第一回.
            listed = _kana(word, entry, "".join(map(lexicon.reading_here, parts)), lexicon)
            *before, _ = divided(listed, [*map(heard, rest), heard(last)])
            kana = "".join(before) + heard(last)
        else:
            kana = "".join(map(heard, parts))
        # The ぽん of 一本 is no reading of the word 本, so whoever knows 本 is shown it.
        if entry is not None and any(not part.of_word for part in beside):
            link = link if kana in map(hiragana, entry.readings) else None
        found += _over(word.surface, kana, word.start, link)

    taken = [(word.start, word.end) for word, _ in words]
    for token in tokens:
        if any(start <= token.start and token.end <= end for start, end in taken):
            continue
        number = by_number.get(token.start)
        if number is not None and number.over_digits and not KANJI.search(token.surface):
            found.append(Ruby(token.start, token.end, number.kana, None))
        else:
            found += _over(token.surface, heard(token), token.start, None)
    return sorted(found, key=lambda r: r.start)


def _kana(word: Token, entry: Entry | None, heard: str, lexicon: Lexicon) -> str:
    """How a word is read where it stands, given how its parts are heard. A word written as the
    dictionary lists it is read as listed, since sounds change where words join (日曜日 is
    にちようび, not にちようひ)."""
    if entry is None:
        return heard
    listed = [hiragana(r) for r in entry.readings]
    if word.surface not in entry.spellings:
        return _inflected(word, listed, heard) if word.base in entry.spellings else heard
    if heard not in listed and not (word.part_of_speech == SUFFIX and _is_voiced(heard, listed)):
        heard = max(listed, key=lambda r: shared_start(r, heard), default=heard)
    return lexicon.usual_reading(word.surface, heard)


def _inflected(word: Token, listed: Sequence[str], heard: str) -> str:
    """The same for a form of a word: 注意深く is ちゅういぶかく, as 注意深い is ちゅういぶかい."""
    if word.reading in listed:
        return heard
    voiced = next((r for r in listed if _is_voicing_of(r, word.reading)), None)
    stem = shared_start(word.reading, heard)
    return heard if voiced is None else voiced[:stem] + heard[stem:]


def _is_voicing_of(voiced: str, plain: str) -> bool:
    return len(voiced) == len(plain) and all(
        sound in (other, _unvoiced(other)) for sound, other in zip(plain, voiced, strict=True)
    )


def _is_voiced(heard: str, listed: Sequence[str]) -> bool:
    """Whether it is a listed reading as it sounds behind another word: 島 in 石垣島 is じま."""
    return heard[:1] != _unvoiced(heard[:1]) and _unvoiced(heard[:1]) + heard[1:] in listed


def _unvoiced(kana: str) -> str:
    """Kana without its voicing marks: ふか for ぶか."""
    return unicodedata.normalize("NFD", kana).replace("\u3099", "").replace("\u309a", "")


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


def with_readings(text: str, found: Sequence[Ruby]) -> str:
    """The text with each reading in brackets behind what it stands over: 二[ふつ]日[か]."""
    written, at = "", 0
    for over in found:
        written += f"{text[at : over.end]}[{over.kana}]"
        at = over.end
    return written + text[at:]


def japanese(text: str) -> Iterator[tuple[int, int]]:
    """Where Japanese runs in a text."""
    for match in JAPANESE.finditer(text):
        yield match.start(), match.end()
