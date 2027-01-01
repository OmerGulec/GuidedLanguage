"""Whether what a learner typed is the word a sentence asks for, in any spelling and with any ending
(004)."""

import re
import unicodedata
from collections.abc import Iterable, Iterator, Sequence, Set
from dataclasses import dataclass
from typing import Literal

from core.pack import Word
from langs.ja.analyser import is_kana
from langs.ja.lookup import Lookup, filed
from langs.ja.romaji import kana

LATIN = re.compile(r"[a-zāīūēō'-]+", re.IGNORECASE)
SENTENCE_MARKS = "。、！？!?. "
MORA = re.compile(r".[ゃゅょぁぃぅぇぉ]?")
# Kana that Latin letters or an ear do not tell apart: zenin is ぜんいん and ぜにん, and the は of
# こんにちは is said わ.
N_BEFORE_VOWEL = {
    f"ん{vowel}": said
    for vowel, said in zip(
        "あいうえおやゆよ", ("な", "に", "ぬ", "ね", "の", "にゃ", "にゅ", "にょ"), strict=True
    )
}
# What nn comes out as where it was typed for the other kind of keyboard: a Japanese one takes it
# for ん alone and writes minna as みんあ, and honnya, typed for that, is ほんにゃ elsewhere.
NN = {
    f"ん{written}": f"ん{meant}"
    for written, meant in zip(
        ("あ", "い", "う", "え", "お", "にゃ", "にゅ", "にょ"), "なにぬねのやゆよ", strict=True
    )
}
VOWELS = {
    vowel: frozenset(row)
    for vowel, row in {
        "あ": "あかがさざただなはばぱまやらわゃぁ",
        "い": "いきぎしじちにひびぴみりぃ",
        "う": "うくぐすずつぬふぶぷむゆるゅぅ",
        "え": "えけげせぜてでねへべぺめれぇ",
        "お": "おこごそぞとどのほぼぽもよろょぉ",
    }.items()
}
# Shorter, and a final は is the whole of what is said: 歯, 母.
SHORTEST_ENDING_IN_WA = 3


@dataclass(frozen=True, slots=True)
class Wanted:
    """The word left out of a sentence."""

    word: str
    # As the sentence has it, and how that is read there: 割った, わった.
    written: str
    read: str
    # The wrong words its page writes of, as the sentence would have them: 割れた.
    others: Sequence[str]


@dataclass(frozen=True, slots=True)
class SameWord:
    # Whether it is as the sentence has it, and no other form of the word.
    as_asked: bool


@dataclass(frozen=True, slots=True)
class AnotherWord:
    # Which of the wrong words the page writes of it is; None for any other, or for no word at all.
    other: int | None
    # How the word wanted starts, past what was typed; None where that would be all of it.
    starts: str | None


def judge(typed: str, wanted: Wanted, lookup: Lookup) -> SameWord | AnotherWord:
    """Told a word that may not be the one wanted, a learner tries again, so in doubt it is another:
    a wrong form of the word (取りて) counts only where it is no form of a different one."""
    form = _japanese(typed)
    if filed(form) == filed(wanted.written) or _said(wanted.read) in map(_said, _meant(form)):
        return SameWord(as_asked=True)

    warned_of = _written_among(form, wanted.others, lookup)
    if warned_of is None:
        if lookup.is_form_of(form, wanted.word):
            return SameWord(as_asked=False)
        others = lookup.may_be(form)
        if not others and lookup.is_wrong_form_of(form, wanted.word):
            return SameWord(as_asked=False)
        warned_of = _formed_among(others, wanted.others, lookup)
    return AnotherWord(warned_of, _start(form, wanted.read, lookup))


# How what was typed reads a word. Nearly: but for an ん before a vowel, easily typed as な.
# Another: as a word spelled alike is read. Unreadable: with something left that is no kana.
type ReadAs = Literal["right", "nearly", "another", "unreadable", "wrong"]


def judge_reading(typed: str, word: Word, spelling: str, lookup: Lookup) -> ReadAs:
    form = _japanese(typed)
    if is_read_so(typed, word):
        return "right"
    if form.strip("ー") == "" or not is_kana(form):
        return "unreadable"
    if any(_said(form) == _said(reading) for reading in word.readings):
        return "nearly"
    alike = (other for other in lookup.words_written(spelling) if other.id != word.id)
    return "another" if any(is_read_so(typed, other) for other in alike) else "wrong"


def is_read_so(typed: str, word: Word) -> bool:
    """Whether it is one of a word's readings, to the kana. A Japanese keyboard takes nn for ん
    alone, so tanni is たんい too."""
    form = _japanese(typed)
    doubled = (form.replace(meant, written) for written, meant in NN.items() if meant in form)
    typed_so = {_without_bars(filed(one)) for one in (*_meant(form), *doubled)}
    return any(_without_bars(filed(reading)) in typed_so for reading in word.readings)


def sounds_so(typed: str, readings: Iterable[str]) -> bool:
    """Whether it is one of some readings to the ear: きょうわ is きょうは."""
    heard = {*map(_said, _meant(_japanese(typed)))}
    return not heard.isdisjoint(map(_said, readings))


def _japanese(typed: str) -> str:
    text = unicodedata.normalize("NFKC", typed).strip(SENTENCE_MARKS)
    spelled = kana(text.lower()) if LATIN.fullmatch(text) else None
    return text if spelled is None else spelled


def _written_among(form: str, others: Sequence[str], lookup: Lookup) -> int | None:
    typed = filed(form)
    alike = (n for n, w in enumerate(others) if typed in (filed(w), lookup.reading(w)))
    return next(alike, None)


def _formed_among(words: Set[str], others: Sequence[str], lookup: Lookup) -> int | None:
    """The first of the others that is a form of one of the words too."""
    return next((n for n, w in enumerate(others) if words & lookup.may_be(w)), None)


def _start(form: str, read: str, lookup: Lookup) -> str | None:
    """The first of what is read, or as much more as sets it apart from what was typed."""
    given, morae = lookup.reading(form), MORA.findall(read)
    starts = ("".join(morae[:n]) for n in range(1, len(morae)))
    return next((start for start in starts if not given.startswith(filed(start))), None)


def _meant(form: str) -> Iterator[str]:
    """The kana typed, and what they may stand for."""
    yield form
    for written, meant in NN.items():
        if written in form:
            yield form.replace(written, meant)


def _said(form: str) -> str:
    said = filed(form).replace("を", "お")
    if len(said) >= SHORTEST_ENDING_IN_WA and said.endswith("は"):
        said = said[:-1] + "わ"
    for written, heard in N_BEFORE_VOWEL.items():
        said = said.replace(written, heard)
    return _without_bars(said)


def _without_bars(said: str) -> str:
    """Long vowels written out: こーひー as こおひい."""
    found = ""
    for character in said:
        if character == "ー" and found:
            character = next((v for v, row in VOWELS.items() if found[-1] in row), character)
        found += character
    return found
