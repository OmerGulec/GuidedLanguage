"""How a number and what it counts are read together: 一本 is いっぽん and 二日 ふつか, where the
analyser reads each as if it stood alone.

What is counted, and the numbers read in their own way with it, are listed in
`content/ja/counters.tsv`. A longer word with a number in it is read as the dictionary lists it
(四天王, 一日中). A rule stands here where the words around a number settle which of two readings it
has; elsewhere the commoner one is given."""

import re
import unicodedata
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from langs.ja.alignment import divided, unvoiced
from langs.ja.analyser import Lexicon
from langs.ja.content import rows
from langs.ja.tokens import ADJECTIVE, NOUN, PREFIX, PRONOUN, SUFFIX, VERB, Token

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
IN_KANA = {"ひと": "一", "ふた": "二"}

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
ORDINAL = "第"
# What stands before a number as part of it, where the analyser takes the 数 of 数十日 for a noun.
BEGINS_NUMBER = frozenset({ORDINAL, "数", WHAT, "幾"})
UNINFLECTED = "*"

# 二、三日 and 2~3日 name two numbers in a row, of which only the second is counted with.
IN_A_ROW = re.compile(r"[、,・~〜-]")
POINT = re.compile(r"\.")
# The end of 3,000.
COMMA, THOUSANDS = re.compile(","), re.compile(r"\d{3}(,|$)")
IN_DIGITS = re.compile(r"\d+")
AS_DIGITS = str.maketrans(DIGITS, "0123456789")
# Numbers below this are written out in kanji; of others only the end is.
WRITTEN_OUT = 100
# No word: a long number, 〇〇, which stands for one left out, 一二, which is listed as twelve, and
# a date, though 十月十日 is also how long a child is carried.
NO_WORD = re.compile(rf"\d{{3}}|〇|^一[{DIGITS}]$|月.+日")

# How many tokens a counter (人, 目) and a listed word (一, 挙手, 一, 投足) are looked for in.
LONGEST_COUNTER, LONGEST_WORD = 2, 5

# What stands around ten minutes, where 十分 is not "enough".
MINUTES_BEFORE = frozenset({"時", "約", "ほんの", "せいぜい", "わずか", "徒歩", "あと"})
MINUTES_AFTER = frozenset(
    {
        *("後", "前", "過ぎ", "遅れ", "ほど", "程度", "くらい", "ぐらい", "近く", "以内", "足らず"),
        *("おき", "ごと", "間隔", "ずつ", "も", "だけ", "しか", "どころ"),
    }
)
# What stands around the length of a month, where 一月 is not January.
LENGTH_BEFORE = frozenset({"もう", "まだ", "あと", "約", "ここ", "この", "つい", "ほんの", "丸"})
LENGTH_AFTER = frozenset(
    {
        *("後", "前", "ほど", "程度", "くらい", "ぐらい", "近く", "以内", "以上", "おき", "ごと"),
        *("間", "違い", "余り", "あまり", "半", "足ら", "足らず"),
    }
)
# What takes minutes, right behind them: 十分かかる.
TAKES_TIME = frozenset({"掛かる", "経つ", "遅れる"})
# What is told in tenths, not minutes: 七分袖, 三分咲き.
IN_TENTHS = frozenset({"袖", "丈", "咲き"})
# And in sayings: 一寸の虫にも五分の魂.
OF_TENTHS = frozenset({"魂", "理", "利子"})
# Before these 一足 is a step and not a pair of shoes.
STEP_AHEAD = frozenset({"先", "お先", "早い", "早く", "遅れ"})
# Behind these 一行 is a line and not a party.
LINE_AFTER = frozenset({"おき", "ごと", "ずつ", "目"})
# With these behind it 何時 is いつ: 何時も, 何時でも, 何時までも, 何時の間にか.
WHENEVER = (
    *(("も",), ("でも",), ("で", "も"), ("だって",), ("だ", "って")),
    *(("まで", "も"), ("の", "間"), ("の", "日")),
)
# What 何 is なん before: 何だ, 何で, 何と, 何の, 何て, 何なら.
BEHIND_NAN = frozenset("だでとのてたな")
NAN_WORDS = frozenset({"ら", "なり"})
# What is asked with 何時か in 何時か分かりますか, which elsewhere is いつか.
ASKED = frozenset({"分かる", "知る", "存知", "教える", "聞く"})


@dataclass(frozen=True, slots=True)
class Heard:
    """How a token is read beside the others."""

    kana: str
    # Whether digits show it too: the か of 2日 says nothing without its ふつ.
    over_digits: bool = False
    # Whether the word itself is read so, though its entry doesn't list it: the なん of 何の.
    of_word: bool = False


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


def heard_together(
    tokens: Sequence[Token], counters: Counters, lexicon: Lexicon
) -> dict[int, Heard]:
    """How the tokens in and around the numbers of a text are read, by where each starts."""
    if not any(_is_number(token) or token.surface in _SETTLED_WHOLE for token in tokens):
        return {}

    beside: dict[int, Heard] = {}
    # How many tokens a number and what it counts take, by where they start.
    taken: dict[int, int] = {}
    at = 0
    while at < len(tokens):
        end = _end_of_number(tokens, at)
        read = _counted(tokens, at, end, counters)
        beside |= {at + n: heard for n, heard in enumerate(read)}
        if len(read) > end - at:
            taken[at] = len(read)
        at = max(at + len(read), end, at + 1)

    at = 0
    while at < len(tokens):
        longer_than = taken.get(at, 1)
        listed = _listed(tokens, at, longer_than, beside, lexicon)
        beside |= {at + n: heard for n, heard in enumerate(listed)}
        at += max(len(listed), longer_than)
    return {tokens[at].start: heard for at, heard in beside.items()}


def _end_of_number(tokens: Sequence[Token], start: int) -> int:
    end = start
    while end < len(tokens) and _is_number(tokens[end]):
        before = tokens[end - 1]
        # The 何 of 何一つ begins no number, as that of 何十 does.
        apart = before.end < tokens[end].start or before.part_of_speech == PRONOUN
        if end > start and apart:
            break
        end += 1
    return end


def _is_number(token: Token) -> bool:
    """Whether a token is a number, also where the analyser takes 何 for a pronoun and 万 for an old
    word (よろず)."""
    is_written_so = token.surface in (WHAT, TEN_THOUSAND) or _plain(token.surface).isdecimal()
    return token.is_number or is_written_so


def _plain(text: str) -> str:
    """Of one width, whichever the text has."""
    return unicodedata.normalize("NFKC", text)


def _counted(tokens: Sequence[Token], start: int, end: int, counters: Counters) -> list[Heard]:
    """The number between two places and what it counts; nothing where that is not known."""
    number = _number(tokens, start, end)
    if number is None:
        return _whole(tokens, start) if start == end else []

    run = tokens[start:end]
    said = _said(run, counters)
    for size in range(LONGEST_COUNTER, 0, -1):
        counted = tokens[end : end + size]
        joined = all(token.conjugation == UNINFLECTED for token in counted[1:])
        if len(counted) < size or not joined or not _is_unbroken([run[-1], *counted]):
            continue
        if number.text == WHAT and counted[0].part_of_speech == VERB:
            continue
        written = _plain("".join(token.surface for token in counted))
        settle, counter = _SETTLED.get(written), counters.get(written)
        together = settle and settle(number, tokens[:start], tokens[end + size :])
        if together is None and counter is not None:
            together = counter.behind(number)
        if together is not None:
            return _shared_out(said, counted, number, together)

    if number.text == WHAT:
        return _what(tokens[end:]) if _is_unbroken(tokens[start : end + 1]) else []
    return [] if len(run) == 1 else list(map(Heard, said))


def _what(after: Sequence[Token]) -> list[Heard]:
    """何 where it asks for no number: なん before the sounds of だ, と and の, なに elsewhere."""
    if _surface(after, 0) == "気":
        return [Heard("なに"), Heard("げ")]
    if not after:
        return []
    behind = after[0]
    is_nan = behind.surface in NAN_WORDS or (not behind.is_word and behind.surface[0] in BEHIND_NAN)
    return [Heard("なん", of_word=True) if is_nan else Heard("なに")]


def _whole(tokens: Sequence[Token], at: int) -> list[Heard]:
    """A number and what it counts that the analyser takes for one word, read otherwise."""
    settle = _SETTLED_WHOLE.get(tokens[at].surface)
    kana = settle and settle(tokens[:at], tokens[at + 1 :])
    return [Heard(kana)] if kana else []


def _is_unbroken(tokens: Sequence[Token]) -> bool:
    """Whether nothing stands between tokens."""
    return all(before.end == after.start for before, after in pairwise(tokens))


def _number(tokens: Sequence[Token], start: int, end: int) -> Number | None:
    if start == end:
        return None
    text = written = "".join(_plain(token.surface) for token in tokens[start:end])
    while THOUSANDS.match(written) and _follows_number(tokens, start, COMMA):
        start -= 2
        written = _plain(tokens[start].surface) + written

    *earlier, written = IN_A_ROW.split(written)
    written = IN_KANA.get(written) or _in_kanji(written)
    if written[-1:] not in NAMES:
        return None
    if _follows_number(tokens, start, IN_A_ROW):
        before = _in_kanji(_plain(tokens[start - 2].surface))
        if before + written in DIGITS:
            earlier.append(before)
    begun = _surface(tokens[:start], -1) in BEGINS_NUMBER and _continues_word(tokens, start)
    whole = not (earlier or begun or _follows_number(tokens, start, POINT))
    return Number(text, written, whole)


def _follows_number(tokens: Sequence[Token], start: int, mark: re.Pattern[str]) -> bool:
    return (
        start >= 2
        and mark.fullmatch(_plain(tokens[start - 1].surface)) is not None
        and _is_number(tokens[start - 2])
    )


def _in_kanji(text: str) -> str:
    """The text with its numbers in kanji, also those written digit by digit (二〇年)."""
    in_digits = text.translate(AS_DIGITS)
    if DIGITS[0] in text and in_digits.isdecimal():
        return _spelled(int(in_digits))
    return IN_DIGITS.sub(lambda number: _spelled(int(number[0])), text)


def _spelled(number: int) -> str:
    """A number in kanji, or from a hundred on another that ends the same."""
    if number >= WRITTEN_OUT:
        rest = number % WRITTEN_OUT
        if rest:
            return HUNDRED + _spelled(rest)
        noughts = len(str(number)) - len(str(number).rstrip("0"))
        return BY_NOUGHTS[min(noughts, len(BY_NOUGHTS) + 1) - 2]
    tens, ones = divmod(number, 10)
    if tens == 0:
        return DIGITS[ones]
    return DIGITS[tens] * (tens > 1) + TEN + DIGITS[ones] * (ones > 0)


def _shared_out(
    said: Sequence[str], counted: Sequence[Token], number: Number, together: Together
) -> list[Heard]:
    """How the tokens of a number, each read as given without what it counts, and of that are
    read together."""
    if together.from_start:
        names = divided(together.number, said)
    else:
        names = [*said[:-1], _ending_in(said[-1], number.last, together.number)]
    parts = divided(together.counter, [token.surface_reading for token in counted])
    return [*(Heard(name, together.is_one_word) for name in names), *map(Heard, parts)]


def _said(run: Sequence[Token], counters: Counters) -> list[str]:
    """How the tokens of a number are read, each beside the next (the 千 of 3千 is ぜん)."""
    said = [_alone(token) for token in run]
    for at in range(1, len(run)):
        unit = counters.get(_plain(run[at].surface))
        before = _in_kanji(_plain(run[at - 1].surface))
        if unit is not None and before[-1] in NAMES:
            together = unit.behind(Number(before, before, whole=False))
            said[at - 1] = _ending_in(said[at - 1], before[-1], together.number)
            said[at] = together.counter
    return said


def _alone(token: Token) -> str:
    """How a token is read by itself, a number not as it is beside one counter only (ふた)."""
    written = _in_kanji(_plain(token.surface))
    names = [NAMES.get(sign, "") for sign in written]
    if not _is_number(token) or "" in names:
        return token.surface_reading
    reads_so = unvoiced(token.surface_reading).endswith(unvoiced(names[-1]))
    return token.surface_reading if len(token.surface) > 1 and reads_so else "".join(names)


def _ending_in(said: str, last: str, name: str) -> str:
    """A number with its last part read so, still voiced where it was: さんびゃっ of さんびゃく."""
    start = len(said) - len(NAMES[last])
    voiced = said[start : start + 1]
    first = voiced if unvoiced(voiced) == unvoiced(name[0]) else name[0]
    return said[:start] + first + name[1:]


def _listed(
    tokens: Sequence[Token],
    start: int,
    longer_than: int,
    beside: Mapping[int, Heard],
    lexicon: Lexicon,
) -> list[Heard]:
    """The longest word from a token on that the dictionary lists with a number in it, longer than
    a number and what it counts there; nothing where there is none."""
    end = min(start + LONGEST_WORD, len(tokens))
    inside = _surface(tokens[:start], -1) == ORDINAL or (
        not _is_number(tokens[start]) and _continues_word(tokens, start)
    )
    if inside or not any(map(_is_number, tokens[start : end - 1])):
        return []

    alone = [_alone(token) for token in tokens[start:end]]
    counted = [beside.get(start + n, Heard(kana)) for n, kana in enumerate(alone)]
    for stop in range(end, start + longer_than, -1):
        reading = _reading_of_word(tokens[start:stop], lexicon)
        if reading is None or _end_of_number(tokens, stop - 1) > stop:
            continue
        kana = divided(reading, [heard.kana for heard in counted[: stop - start]])
        if any(h.over_digits and h.kana != k for h, k in zip(counted, kana, strict=False)):
            continue
        # 1人暮らし shows ひと over its 1, since its 人 is り.
        changed = [unvoiced(k) != unvoiced(a) for k, a in zip(kana, alone, strict=False)]
        return [
            Heard(k, _is_number(token) and (heard.over_digits or changed_behind))
            for token, k, heard, changed_behind in zip(
                tokens[start:stop], kana, counted[: len(kana)], [*changed[1:], False], strict=True
            )
        ]
    return []


def _continues_word(tokens: Sequence[Token], at: int) -> bool:
    """Whether a token is joined to a noun before it, as the 紙 of 原稿用紙."""
    if at == 0 or tokens[at - 1].end != tokens[at].start:
        return False
    return tokens[at - 1].part_of_speech in (NOUN, PREFIX, SUFFIX)


def _reading_of_word(parts: Sequence[Token], lexicon: Lexicon) -> str | None:
    holds_number = any(map(_is_number, parts[:-1])) and parts[0].surface != WHAT
    # The か of 一か八か, too, though it is no word.
    are_words = all(
        (token.is_word or token.surface == "か") and token.conjugation == UNINFLECTED
        for token in parts
    )
    written = _plain("".join(token.surface for token in parts))
    if not (holds_number and are_words and _is_unbroken(parts)) or NO_WORD.search(written):
        return None
    return lexicon.listed_reading(_in_kanji(written))


def _surface(tokens: Sequence[Token], at: int) -> str:
    """What a token of those around a number is, nothing past them."""
    return tokens[at].surface if -len(tokens) <= at < len(tokens) else ""


type Around = Sequence[Token]


def _minutes(number: Number, before: Around, after: Around) -> Together | None:
    """分 is ふん in time, ぶん in 三分の一 and ぶ in tenths; 十分 is mostly "enough"."""
    name = NAMES[number.last]
    divides = _surface(after, 0) == "の" and len(after) > 1 and _is_number(after[1])
    more_than_enough = number.text == "十二" and _surface(after, 0) == "の"
    if divides or more_than_enough:
        return Together(name, "ぶん")
    if _surface(before, -1) == "腹" and _surface(after, 0) == "目":
        return Together("しち" if number.last == "七" else name, "ぶん")
    of_tenths = _surface(after, 0) == "の" and _surface(after, 1) in OF_TENTHS
    if _surface(before, -1) == "割" or _surface(after, 0) in IN_TENTHS or of_tenths:
        return Together(name, "ぶ")
    if number.text == TEN and not _is_timed(before, after):
        return Together(name, "ぶん")
    return None


def _is_timed(before: Around, after: Around) -> bool:
    return (
        _surface(before, -1) in MINUTES_BEFORE
        or _surface(after, 0) in MINUTES_AFTER
        or any(token.lemma in TAKES_TIME for token in after[:1])
    )


def _in_time(number: Number, before: Around, after: Around) -> Together | None:
    """十分間に合う, "well in time", whose 間 the analyser joins to 分."""
    in_time = _surface(after, 0) == "に" and len(after) > 1 and after[1].lemma == "合う"
    return Together(NAMES[TEN], "ぶんま") if number.text == TEN and in_time else None


def _month(number: Number, before: Around, after: Around) -> Together | None:
    """一月 is ひとつき where the words around say how long, and so is ひと月."""
    long = _surface(before, -1) in LENGTH_BEFORE or _surface(after, 0) in LENGTH_AFTER
    if number.text in IN_KANA:
        return Together(number.text, "つき")
    return Together("ひと", "つき", from_start=True) if number.text == "一" and long else None


def _date(number: Number, before: Around, after: Around) -> Together | None:
    """一日 is ついたち behind its month."""
    dated = _surface(before, -1) == "月" or (
        _surface(before, -1) == "の" and _surface(before, -2) == "月"
    )
    if not (number.is_just("一") and dated):
        return None
    return Together("つい", "たち", from_start=True, is_one_word=True)


MANY = frozenset({"多", "多数"})
SIDES = Counter("たい", "たい", {}, loanword=False)


def _twenty(number: Number, before: Around, after: Around) -> Together | None:
    """二十歳 is はたち; 20歳 is as often にじゅっさい, where 歳 reads the same as elsewhere."""
    is_twenty = number.text == "二十" and number.whole
    return Together("はた", "ち", from_start=True) if is_twenty else None


def _against(number: Number, before: Around, after: Around) -> Together | None:
    """対 stands between the two sides of a score (三対一) or counts pairs (三対の翼)."""
    has_sides = bool(after) and (_is_number(after[0]) or after[0].surface in MANY)
    return SIDES.behind(number) if has_sides else None


def _step(number: Number, before: Around, after: Around) -> Together | None:
    """一足 is a step in 一足先に, and a pair of shoes elsewhere."""
    ahead = _surface(after, 0) in STEP_AHEAD
    return Together("ひと", "あし", from_start=True) if number.is_just("一") and ahead else None


def _coin(number: Number, before: Around, after: Around) -> Together | None:
    """一文 is a coin in びた一文 and 一文も, and a sentence elsewhere."""
    coin = _surface(before, -1) in ("びた", "鐚") or _surface(after, 0) == "も"
    return Together("いち", "もん") if number.is_just("一") and coin else None


def _whenever(number: Number, before: Around, after: Around) -> Together | None:
    """何時 in 何時の間にか, where the analyser has two words for it."""
    is_when = number.text == WHAT and _surface(before, -1) != "いつ" and _is_whenever(after)
    return Together("い", "つ", from_start=True) if is_when else None


def _taste(number: Number, before: Around, after: Around) -> Together | None:
    """何口 asks how hot a curry is (甘口), and in 何口か and 何口も counts mouthfuls."""
    asks = number.text == WHAT and _surface(after, 0) not in ("か", "も")
    return Together("なに", "くち") if asks else None


def _persons(number: Number, before: Around, after: Around) -> Together | None:
    """方 counts people politely in お二方."""
    if _surface(before, -1) not in ("お", "御"):
        return None
    if number.is_just("二"):
        return Together("ふた", "かた", from_start=True, is_one_word=True)
    return Together(NAMES[number.last], "かた")


# What settles how a counter is read where it stands, by the counter; None leaves it to the table.
_SETTLED: Mapping[str, Callable[[Number, Around, Around], Together | None]] = {
    "分": _minutes,
    "分間": _in_time,
    "月": _month,
    "日": _date,
    "時": _whenever,
    "歳": _twenty,
    "対": _against,
    "足": _step,
    "文": _coin,
    "口": _taste,
    "方": _persons,
}


def _ten_minutes(before: Around, after: Around) -> str | None:
    return "じゅっぷん" if _is_timed(before, after) else None


def _what_time(before: Around, after: Around) -> str:
    """何時 is なんじ, and いつ in set phrases and right before a verb (何時来ても)."""
    if _surface(before, -1) == "いつ":
        return "なんどき"
    someday = _surface(after, 0) == "か" and not any(token.lemma in ASKED for token in after[1:3])
    at_all = bool(after) and after[0].part_of_speech == VERB
    return "いつ" if _is_whenever(after) or someday or at_all else "なんじ"


def _is_whenever(after: Around) -> bool:
    behind = tuple(token.surface for token in after[:2])
    return any(behind[: len(phrase)] == phrase for phrase in WHENEVER)


def _what_minute(before: Around, after: Around) -> str:
    """何分 is なんぷん, and なにぶん where it says "after all" (何分古いし)."""
    after_all = _surface(after, 0) == "、" or (
        bool(after) and after[0].part_of_speech in (ADJECTIVE, PRONOUN)
    )
    return "なにぶん" if after_all else "なんぷん"


def _pair_or_step(before: Around, after: Around) -> str:
    return "ひとあし" if _surface(after, 0) in STEP_AHEAD else "いっそく"


def _line_or_party(before: Around, after: Around) -> str:
    """一行 is a party of people, and a line where it is counted (一行おき) or a noun follows."""
    is_line = _surface(after, 0) in LINE_AFTER or (bool(after) and after[0].part_of_speech == NOUN)
    return "いちぎょう" if is_line else "いっこう"


def _season(before: Around, after: Around) -> str:
    """一期 is a season on television, but for 一期一会."""
    return "いちご" if _surface(after, 0) == "一会" else "いっき"


def _always(kana: str) -> Callable[[Around, Around], str]:
    return lambda before, after: kana


# The numbers that the analyser takes for one word with what they count, some of them for names.
_SETTLED_WHOLE: Mapping[str, Callable[[Around, Around], str | None]] = {
    "十分": _ten_minutes,
    "何時": _what_time,
    "何時ごろ": _always("なんじごろ"),
    "何時頃": _always("なんじごろ"),
    "何分": _what_minute,
    "何人": _always("なんにん"),
    "一足": _pair_or_step,
    "一行": _line_or_party,
    "一期": _season,
    "一房": _always("ひとふさ"),
    "三本": _always("さんぼん"),
    "二色": _always("にしょく"),
}
