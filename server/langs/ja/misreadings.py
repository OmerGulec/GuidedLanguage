"""Words the analyser takes for others written alike, told apart by the words around them: あの人,
"that person", whose あの it reads as the one that fills a pause.

A rule stands here where it is nearly always right on the library's texts; elsewhere the analyser's
reading stays."""

import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import replace

from langs.ja.tokens import (
    ADJECTIVAL_NOUN,
    ADJECTIVE,
    ADNOMINAL,
    ADVERB,
    COMMON_NOUN,
    INTERJECTION,
    NOUN,
    NUMBER,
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
# Before these 今 is こん, the one going on; elsewhere it is now (今病院にいる).
GOING_ON = frozenset({"学期", "大会", "世紀", "シーズン", "会期", "国会", "年度", "期", "回"})
IMPERATIVE = "命令形"
# How a word for a sound or a sudden movement ends before と.
CUT_SHORT = ("っ", "ッ")
SURU = "為る"
CLASSICAL_SURU = ("サ行変格", "上一段")


def settled(tokens: Sequence[Token]) -> list[Token]:
    """The tokens, each misreading put right."""
    found: list[Token] = []
    for index, token in enumerate(tokens):
        after = tokens[index + 1] if index + 1 < len(tokens) else None
        read = _READ.get(token.surface)
        if token.part_of_speech == ADVERB and token.surface.endswith(CUT_SHORT):
            found.append(_sound(token, after))
        else:
            found += [_modern(token)] if read is None else read(token, found, after)
    return found


def _sound(token: Token, after: Token | None) -> Token:
    """The さらっ of さらっと, which the analyser files as さら, as the word it is with its と."""
    if token.surface_reading not in (token.reading, token.reading + CUT_SHORT[0]):
        return token
    ending = "と" if after is not None and after.surface == "と" else ""
    return replace(
        token,
        lemma=token.surface + ending,
        base=token.surface,
        reading=token.surface_reading + ending,
        written_reading=token.surface_reading,
    )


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
    in_ka = number in IN_KA and not _ends_a_row(before)
    if token.reading != "か" or not number or in_ka:
        return [token]
    return [_heard(token, "にち", token.part_of_speech, token.subtype)]


def _ends_a_row(tokens: Sequence[Token]) -> bool:
    """Whether the last is the second of two numbers in a row: 二、三日 is にさんにち."""
    return (
        len(tokens) > 2
        and tokens[-2].part_of_speech == SYMBOL
        and tokens[-1].is_number
        and tokens[-3].is_number
    )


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


def _come(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """いらっしゃい by itself is a word of welcome, not a form of いらっしゃる."""
    goes_on = after is not None and after.lemma == "ます" and after.inflection != IMPERATIVE
    if token.part_of_speech != VERB or goes_on:
        return [token]
    welcome = _heard(token, token.surface, INTERJECTION, NO_SUBTYPE)
    return [replace(welcome, lemma=token.surface, base=token.surface)]


def _congratulations(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """The めでとう of おめでとう, which the analyser takes for a form of めでたい."""
    said = _heard(token, token.surface, INTERJECTION, NO_SUBTYPE)
    return [replace(said, lemma=token.surface, base=token.surface)]


def _with(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """The 以 of 以て, which the analyser takes for a form of 持つ."""
    return [replace(token, lemma="以て", base="以て", reading="もって", written_reading="もって")]


def _around_what_time(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """何時頃 as ７時頃 is analysed; the analyser has it for いつごろ, a word of its own."""
    what, hour = token.start + 1, token.start + len("何時")
    around = token.surface.removeprefix("何時")
    return [
        replace(_heard(token, "なん", NOUN, NUMBER), surface="何", lemma="何", base="何", end=what),
        replace(
            _heard(token, "じ", NOUN, COMMON_NOUN),
            surface="時",
            lemma="時",
            base="時",
            start=what,
            end=hour,
        ),
        replace(
            _heard(token, "ころ", NOUN, COMMON_NOUN),
            surface=around,
            lemma="頃",
            base=around,
            surface_reading="ごろ",
            start=hour,
        ),
    ]


def _drawn_out(token: Token, before: Sequence[Token], after: Token | None) -> list[Token]:
    """The しま of お願いします said with its end drawn out, which is no stripe."""
    if not before or before[-1].lemma != "願う":
        return [token]
    return [
        replace(
            _heard(token, "する", VERB, token.subtype),
            lemma=SURU,
            base="する",
            surface_reading=token.surface,
        )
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
    "いらっしゃい": _come,
    "めでとう": _congratulations,
    "以": _with,
    "しま": _drawn_out,
    "何時頃": _around_what_time,
    "何時ごろ": _around_what_time,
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
