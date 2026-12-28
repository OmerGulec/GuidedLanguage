"""What is counted, and how a number is read right before it: 一本 is いっぽん, 二日 ふつか.

The counters and the numbers read in their own way with them are listed in
`content/ja/counters.tsv`; how the sounds change where the two meet is a rule."""

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from langs.ja.content import rows
from langs.ja.tokens import Token

DIGITS = "〇一二三四五六七八九"
TEN, HUNDRED, THOUSAND, TEN_THOUSAND = "十", "百", "千", "万"
# The unit that ends a number with two noughts, three, and so on.
BY_NOUGHTS = "百千万万万万億"
WHAT = "何"
NAMES = {
    **{"〇": "れい", "零": "れい", "一": "いち", "二": "に", "三": "さん", "四": "よん"},
    **{"五": "ご", "六": "ろく", "七": "なな", "八": "はち", "九": "きゅう", TEN: "じゅう"},
    **{HUNDRED: "ひゃく", THOUSAND: "せん", TEN_THOUSAND: "まん", "億": "おく", "兆": "ちょう"},
    **{WHAT: "なん", "数": "すう", "幾": "いく"},
}

# Behind these a counter has its voiced reading (さんぼん).
VOICING = frozenset({"三", THOUSAND, TEN_THOUSAND, WHAT})
K, S, T, H, P = "かきくけこ", "さしすせそ", "たちつてと", "はひふへほ", "ぱぴぷぺぽ"
# The sounds before which a number ends in っ: ろっかい, but ろくさい.
SHORTENED_BEFORE = {
    "一": K + S + T + H,
    "六": K + H,
    "八": K + S + T + H,
    TEN: K + S + T + H + P,
    HUNDRED: K + H,
}
SHORTENED = "っ"
HARDENED = str.maketrans(H, P)
KATAKANA = re.compile(r"[ァ-ヴー]+")

NOT_CHANGED = "-"
ENDS_IN = "*"
JAPANESE_ONE = "ひと"


def is_number(token: Token) -> bool:
    """Whether a token is a number, also where the analyser takes 何 for a pronoun and 万 for an old
    word (よろず)."""
    is_written_so = token.surface in (WHAT, TEN_THOUSAND) or plain(token.surface).isdecimal()
    return token.is_number or is_written_so


def plain(text: str) -> str:
    """Of one width, whichever the text has."""
    return unicodedata.normalize("NFKC", text)


@dataclass(frozen=True, slots=True)
class Number:
    text: str
    # In kanji, whatever the text has: 24 is 二十四.
    written: str
    # Whether it is all that is counted with: not the 三 of 二、三日 nor the 5 of 1.5日.
    whole: bool

    @property
    def last(self) -> str:
        return self.written[-1]

    def is_just(self, written: str) -> bool:
        return self.whole and self.written == written


@dataclass(frozen=True, slots=True)
class Together:
    """How a number and what it counts are read beside each other."""

    number: str
    counter: str
    # Whether that is the reading of the number from its start, and not of its last part alone.
    from_start: bool = False
    # Whether the two are read as one word (ふつか), neither part as it is read elsewhere.
    is_one_word: bool = False


@dataclass(frozen=True, slots=True)
class Own:
    """What a number and its counter are read as where the rules don't say; None where they do."""

    number: str | None
    counter: str | None


@dataclass(frozen=True, slots=True)
class Counter:
    reading: str
    voiced: str
    # By the number, or by how it ends (*四).
    own: Mapping[str, Own]
    # Loanwords surely shorten only the ten: いちキロ is said as well as いっキロ.
    loanword: bool

    def behind(self, number: Number) -> Together:
        exact = self.own.get(number.written) if number.whole else None
        own = exact or self.own.get(ENDS_IN + number.last)
        if own is None:
            return self._by_rule(number.last)
        return Together(
            own.number or NAMES[number.last],
            own.counter or self.reading,
            from_start=exact is not None and own.number is not None,
            is_one_word=exact is not None and None not in (own.number, own.counter),
        )

    def _by_rule(self, last: str) -> Together:
        name = NAMES[last]
        counted = self.voiced if last in VOICING else self.reading
        one = self.own.get("一")
        is_japanese = one is not None and one.number == JAPANESE_ONE
        changes = not is_japanese and (not self.loanword or last == TEN)
        if not changes or counted[0] not in SHORTENED_BEFORE.get(last, ""):
            return Together(name, counted)
        return Together(name[:-1] + SHORTENED, counted[0].translate(HARDENED) + counted[1:])


type Counters = Mapping[str, Counter]


def read_counters(path: Path) -> Counters:
    found: dict[str, Counter] = {}
    for written, reading, voiced, *own in rows(path):
        numbers = (cell.split("=") for cell in " ".join(own).split())
        found[written] = Counter(
            reading,
            reading if voiced == NOT_CHANGED else voiced,
            {number: _own(said) for number, said in numbers},
            KATAKANA.fullmatch(written) is not None,
        )
    return found


def _own(said: str) -> Own:
    number, _, counter = said.partition("+")
    return Own(number or None, counter or None)
