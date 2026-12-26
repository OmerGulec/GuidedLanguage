"""Words the analyser takes for others written alike, told apart by the words around them: あの人,
"that person", whose あの it reads as the one that fills a pause.

A rule stands here where it is nearly always right on the library's texts; elsewhere the analyser's
reading stays."""

import unicodedata
from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace

from langs.ja.tokens import (
    ADJECTIVAL_NOUN,
    ADJECTIVE,
    ADNOMINAL,
    ADVERB,
    COMMON_NOUN,
    INTERJECTION,
    NOUN,
    PARTICLE,
    PREFIX,
    PRONOUN,
    SUFFIX,
    SYMBOL,
    VERB,
    Token,
)

NO_SUBTYPE = "*"
FULL_STOP = "句点"
COMMA = "読点"
TOPIC = "係助詞"
CLAUSE_END = "接続助詞"
SENTENCE_END = "終助詞"

# What the あの of あの人 points at; a pronoun or an apology only follows a pause.
POINTED_AT = frozenset({NOUN, PREFIX, ADNOMINAL, ADJECTIVE, ADJECTIVAL_NOUN, ADVERB, VERB})
APOLOGIES = frozenset({"済む", "吸う"})
# What the さ of a speaker follows and the さ of 高さ never does.
SAID_AFTER = frozenset({PRONOUN, ADVERB, PARTICLE, INTERJECTION})
# Counts of days that end in か (ふつか, とおか); the rest end in にち.
IN_KA = frozenset(
    {*map(str, range(2, 11)), "14", "20", "24", *"二三四五六七八九十", "十四", "二十", "二十四"}
)
# What stands open or shut: said of these, 開く is あく.
OPENS = frozenset(
    {
        *("ドア", "戸", "扉", "窓", "門", "蓋", "鍵", "穴", "口", "シャッター"),
        *("店", "銀行", "図書館", "郵便局", "スーパー", "コンビニ", "レストラン", "薬局"),
        *("美術館", "博物館"),
    }
)
# Before these 今 is こん, the one going on; elsewhere it is now (今病院にいる).
GOING_ON = frozenset({"学期", "大会", "世紀", "シーズン", "会期", "国会", "年度", "期", "回"})
SUBJECT = frozenset({"が", "は", "も"})
OBJECT = "を"
PASSIVE_OR_CAUSATIVE = frozenset({"れる", "せる"})
CLASSICAL_SURU = ("サ行変格", "上一段")


def settled(tokens: Sequence[Token]) -> list[Token]:
    """The tokens, each misreading put right."""
    found: list[Token] = []
    for index, token in enumerate(tokens):
        after = tokens[index + 1] if index + 1 < len(tokens) else None
        read = _READ.get(token.surface)
        found += [_modern(token)] if read is None else read(token, found, after)
    return [
        _opening(token, found[:index], found[index + 1 : index + 2])
        if token.lemma == "開く"
        else token
        for index, token in enumerate(found)
    ]


def _heard(token: Token, kana: str, part_of_speech: str, subtype: str) -> Token:
    """The token as another word, one that does not inflect."""
    return replace(
        token,
        reading=kana,
        written_reading=kana,
        surface_reading=kana,
        part_of_speech=part_of_speech,
        subtype=subtype,
    )


def _that(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """あの right before what it points at."""
    points = (
        after is not None
        and after.start == token.end
        and after.part_of_speech in POINTED_AT
        and after.lemma not in APOLOGIES
    )
    if token.part_of_speech != INTERJECTION or not points:
        return [token]
    return [replace(token, lemma="彼の", part_of_speech=ADNOMINAL, subtype=NO_SUBTYPE)]


def _you(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """君 is くん right behind what somebody is called, and not behind a word of time (今日君は)."""
    called = (
        bool(before)
        and before[-1].end == token.start
        and before[-1].part_of_speech in (NOUN, SUFFIX, SYMBOL)
        and before[-1].subtype not in (FULL_STOP, COMMA)
        and not before[-1].adverbial
        and before[-1].lemma != "時"
    )
    if token.part_of_speech != SUFFIX or called:
        return [token]
    return [_heard(token, "きみ", PRONOUN, NO_SUBTYPE)]


def _other(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """他 is た only right before a noun (他部署)."""
    if token.reading != "た" or (after is not None and after.part_of_speech == NOUN):
        return [token]
    return [_heard(token, "ほか", token.part_of_speech, token.subtype)]


def _day(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    number = _number(before)
    if token.reading != "か" or not number or number in IN_KA:
        return [token]
    return [_heard(token, "にち", token.part_of_speech, token.subtype)]


def _number(tokens: Sequence[Token]) -> str:
    """The number the tokens end in, which one in kanji spreads over several."""
    start = len(tokens)
    while start and tokens[start - 1].is_number:
        start -= 1
    return unicodedata.normalize("NFKC", "".join(token.surface for token in tokens[start:]))


def _one_day(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """一日 is ついたち only behind its month (４月１日)."""
    dated = bool(before) and before[-1].surface == "月"
    if token.reading != "ついたち" or dated:
        return [token]
    return [_heard(token, "いちにち", token.part_of_speech, token.subtype)]


def _now(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    if token.reading != "こん" or (after is not None and after.surface in GOING_ON):
        return [token]
    return [replace(_heard(token, "いま", NOUN, COMMON_NOUN), adverbial=True)]


def _time(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """時 is じ only behind a number (あの時)."""
    if token.reading != "じ" or not before or before[-1].part_of_speech != ADNOMINAL:
        return [token]
    return [_heard(token, "とき", token.part_of_speech, token.subtype)]


def _said(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """The さ a speaker puts behind anything (俺さ、昨日), and not the ending of 高さ."""
    if token.part_of_speech != SUFFIX or not before:
        return [token]
    paused = after is not None and after.subtype == COMMA
    previous = before[-1]
    if (
        previous.part_of_speech in SAID_AFTER
        or previous.is_name
        or (previous.subtype == COMMON_NOUN and paused)
    ):
        return [replace(token, part_of_speech=PARTICLE, subtype=SENTENCE_END)]
    return [token]


def _laughed(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """笑 behind a message is わら, "LOL", unless it goes on as a noun would (笑をこらえる)."""
    goes_on = (
        after is not None
        and after.start == token.end
        and after.part_of_speech in (PARTICLE, SUFFIX, VERB)
    )
    if token.reading != "わらい" or goes_on:
        return [token]
    return [_heard(token, "わら", token.part_of_speech, token.subtype)]


def _this_evening(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """今晩は in kanji is the greeting only where nothing is said of the evening."""
    if after is None or after.part_of_speech == SYMBOL:
        return [token]
    middle = token.start + len("今晩")
    evening = _heard(token, "こんばん", NOUN, COMMON_NOUN)
    topic = _heard(token, "は", PARTICLE, TOPIC)
    return [
        replace(evening, surface="今晩", lemma="今晩", base="今晩", end=middle, adverbial=True),
        replace(topic, surface="は", lemma="は", base="は", start=middle),
    ]


type Reader = Callable[[Token, Sequence[Token], Token | None], list[Token]]
_READ: dict[str, Reader] = {
    "あの": _that,
    "君": _you,
    "他": _other,
    "日": _day,
    "一日": _one_day,
    "１日": _one_day,
    "時": _time,
    "今": _now,
    "さ": _said,
    "笑": _laughed,
    "今晩は": _this_evening,
}


def _modern(token: Token) -> Token:
    """感じる, which the analyser files under its old form 感ずる."""
    old = (
        token.part_of_speech == VERB
        and token.lemma.endswith("ずる")
        and token.conjugation.startswith(CLASSICAL_SURU)
    )
    stem = token.base[: -len("ずる")]
    if not old or not token.surface.startswith(f"{stem}じ"):
        return token
    reading = token.reading.removesuffix("ずる") + "じる"
    return replace(
        token,
        lemma=token.lemma.removesuffix("ずる") + "じる",
        base=f"{stem}じる",
        reading=reading,
        written_reading=reading,
    )


def _opening(token: Token, before: Sequence[Token], after: Sequence[Token]) -> Token:
    """開く of a door or a shop that opens is あく. What somebody opens is ひらく, and so is a
    flower, a book or a gap that widens, where the analyser is right."""
    passive = bool(after) and after[0].lemma in PASSIVE_OR_CAUSATIVE
    if token.reading != "ひらく" or token.is_potential or passive or not _opens(before):
        return token
    return replace(
        token,
        reading="あく",
        written_reading="あく",
        surface_reading="あ" + token.surface_reading.removeprefix("ひら"),
    )


def _opens(before: Sequence[Token]) -> bool:
    for noun, particle in _marked(before):
        if particle.lemma == OBJECT:
            return False
        if particle.lemma in SUBJECT:
            return noun.lemma in OPENS
    return bool(before) and before[-1].lemma in OPENS


def _marked(clause: Sequence[Token]) -> Iterator[tuple[Token, Token]]:
    """The words a clause marks with a particle, each with it, the last first."""
    for n in range(len(clause) - 1, 0, -1):
        token = clause[n]
        if token.part_of_speech == SYMBOL or token.subtype == CLAUSE_END:
            return
        if token.part_of_speech == PARTICLE:
            yield clause[n - 1], token
