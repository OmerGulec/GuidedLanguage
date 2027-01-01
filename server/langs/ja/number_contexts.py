"""Which of two readings a number and what it counts have, by the words around them: 十分 is ten
minutes in 十分後 and "enough" in 十分だ.

Where a rule gives nothing, the reading in `content/ja/counters.tsv` stays."""

from collections.abc import Callable, Mapping, Sequence

from langs.ja.counters import NAMES, TEN, WHAT, Counter, Number, Together, is_number
from langs.ja.tokens import ADJECTIVE, NOUN, PRONOUN, VERB, Token

IN_KANA = {"ひと": "一", "ふた": "二"}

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
    *(("まで", "も"), ("の", "間"), ("の", "日"), ("いかなる",)),
)
# Between 一 and 多数 対 is たい.
MANY = frozenset({"多", "多数"})
SIDES = Counter("たい", "たい", {}, loanword=False)
# What is asked with 何時か in 何時か分かりますか, which elsewhere is いつか.
ASKED = frozenset({"分かる", "知る", "存知", "教える", "聞く"})


type Around = Sequence[Token]


def surface_at(tokens: Sequence[Token], at: int) -> str:
    """What a token of those around a number is, nothing past them."""
    return tokens[at].surface if -len(tokens) <= at < len(tokens) else ""


def _minutes(number: Number, before: Around, after: Around) -> Together | None:
    """分 is ふん in time, ぶん in 三分の一 and ぶ in tenths; 十分 is mostly "enough"."""
    name = NAMES[number.last]
    divides = surface_at(after, 0) == "の" and len(after) > 1 and is_number(after[1])
    more_than_enough = number.text == "十二" and surface_at(after, 0) == "の"
    if divides or more_than_enough:
        return Together(name, "ぶん")
    if surface_at(before, -1) == "腹" and surface_at(after, 0) == "目":
        return Together("しち" if number.last == "七" else name, "ぶん")
    of_tenths = surface_at(after, 0) == "の" and surface_at(after, 1) in OF_TENTHS
    if surface_at(before, -1) == "割" or surface_at(after, 0) in IN_TENTHS or of_tenths:
        return Together(name, "ぶ")
    if number.text == TEN and not _is_timed(before, after):
        return Together(name, "ぶん")
    return None


def _is_timed(before: Around, after: Around) -> bool:
    return (
        surface_at(before, -1) in MINUTES_BEFORE
        or surface_at(after, 0) in MINUTES_AFTER
        or any(token.lemma in TAKES_TIME for token in after[:1])
    )


def _in_time(number: Number, before: Around, after: Around) -> Together | None:
    """十分間に合う, "well in time", whose 間 the analyser joins to 分."""
    in_time = surface_at(after, 0) == "に" and len(after) > 1 and after[1].lemma == "合う"
    return Together(NAMES[TEN], "ぶんま") if number.text == TEN and in_time else None


def _month(number: Number, before: Around, after: Around) -> Together | None:
    """一月 is ひとつき where the words around say how long, and so is ひと月."""
    long = surface_at(before, -1) in LENGTH_BEFORE or surface_at(after, 0) in LENGTH_AFTER
    if number.text in IN_KANA:
        return Together(number.text, "つき")
    return Together("ひと", "つき", from_start=True) if number.text == "一" and long else None


def _date(number: Number, before: Around, after: Around) -> Together | None:
    """一日 is ついたち behind its month."""
    dated = surface_at(before, -1) == "月" or (
        surface_at(before, -1) == "の" and surface_at(before, -2) == "月"
    )
    if not (number.is_just("一") and dated):
        return None
    return Together("つい", "たち", from_start=True, is_one_word=True)


def _twenty(number: Number, before: Around, after: Around) -> Together | None:
    """二十歳 is はたち; 20歳 is as often にじゅっさい, where 歳 reads the same as elsewhere."""
    is_twenty = number.text == "二十" and number.whole
    return Together("はた", "ち", from_start=True) if is_twenty else None


def _against(number: Number, before: Around, after: Around) -> Together | None:
    """対 stands between the two sides of a score (三対一) or counts pairs (三対の翼)."""
    has_sides = bool(after) and (is_number(after[0]) or after[0].surface in MANY)
    return SIDES.behind(number) if has_sides else None


def _step(number: Number, before: Around, after: Around) -> Together | None:
    """一足 is a step in 一足先に, and a pair of shoes elsewhere."""
    ahead = surface_at(after, 0) in STEP_AHEAD
    return Together("ひと", "あし", from_start=True) if number.is_just("一") and ahead else None


def _coin(number: Number, before: Around, after: Around) -> Together | None:
    """一文 is a coin in びた一文 and 一文も, and a sentence elsewhere."""
    coin = surface_at(before, -1) in ("びた", "鐚") or surface_at(after, 0) == "も"
    return Together("いち", "もん") if number.is_just("一") and coin else None


def _whenever(number: Number, before: Around, after: Around) -> Together | None:
    """何時 in 何時の間にか, where the analyser has two words for it."""
    is_when = number.text == WHAT and surface_at(before, -1) != "いつ" and _is_whenever(after)
    return Together("い", "つ", from_start=True) if is_when else None


def _taste(number: Number, before: Around, after: Around) -> Together | None:
    """何口 asks how hot a curry is (甘口), and in 何口か and 何口も counts mouthfuls."""
    asks = number.text == WHAT and surface_at(after, 0) not in ("か", "も")
    return Together("なに", "くち") if asks else None


def _persons(number: Number, before: Around, after: Around) -> Together | None:
    """方 counts people politely in お二方."""
    if surface_at(before, -1) not in ("お", "御"):
        return None
    if number.is_just("二"):
        return Together("ふた", "かた", from_start=True, is_one_word=True)
    return Together(NAMES[number.last], "かた")


def _anyone(number: Number, before: Around, after: Around) -> Together | None:
    """何人 is なんぴと, "anyone", in 何人たりとも."""
    return Together("なん", "ぴと") if number.text == WHAT and _is_anyone(after) else None


def _is_anyone(after: Around) -> bool:
    return surface_at(after, 0) == "たり"


# What settles how a counter is read where it stands, by the counter; None leaves it to the table.
SETTLED: Mapping[str, Callable[[Number, Around, Around], Together | None]] = {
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
    "人": _anyone,
}


def _ten_minutes(before: Around, after: Around) -> str | None:
    return "じゅっぷん" if _is_timed(before, after) else None


def _what_time(before: Around, after: Around) -> str:
    """何時 is なんじ, and いつ in set phrases and right before a verb (何時来ても)."""
    if surface_at(before, -1) == "いつ":
        return "なんどき"
    someday = surface_at(after, 0) == "か" and not any(token.lemma in ASKED for token in after[1:3])
    at_all = bool(after) and after[0].part_of_speech == VERB
    return "いつ" if _is_whenever(after) or someday or at_all else "なんじ"


def _is_whenever(after: Around) -> bool:
    behind = tuple(token.surface for token in after[:2])
    return any(behind[: len(phrase)] == phrase for phrase in WHENEVER)


def _what_minute(before: Around, after: Around) -> str:
    """何分 is なんぷん, and なにぶん where it says "after all" (何分古いし)."""
    after_all = surface_at(after, 0) == "、" or (
        bool(after) and after[0].part_of_speech in (ADJECTIVE, PRONOUN)
    )
    return "なにぶん" if after_all else "なんぷん"


def _pair_or_step(before: Around, after: Around) -> str:
    return "ひとあし" if surface_at(after, 0) in STEP_AHEAD else "いっそく"


def _line_or_party(before: Around, after: Around) -> str:
    """一行 is a party of people, and a line where it is counted (一行おき) or a noun follows."""
    is_line = surface_at(after, 0) in LINE_AFTER or (
        bool(after) and after[0].part_of_speech == NOUN
    )
    return "いちぎょう" if is_line else "いっこう"


def _season(before: Around, after: Around) -> str:
    """一期 is a season on television, but for 一期一会."""
    return "いちご" if surface_at(after, 0) == "一会" else "いっき"


def _how_many(before: Around, after: Around) -> str:
    return "なんぴと" if _is_anyone(after) else "なんにん"


def _always(kana: str) -> Callable[[Around, Around], str]:
    return lambda before, after: kana


# The numbers that the analyser takes for one word with what they count, some of them for names.
SETTLED_WHOLE: Mapping[str, Callable[[Around, Around], str | None]] = {
    "十分": _ten_minutes,
    "何時": _what_time,
    "何分": _what_minute,
    "何人": _how_many,
    "一足": _pair_or_step,
    "一行": _line_or_party,
    "一期": _season,
    "一房": _always("ひとふさ"),
    "三本": _always("さんぼん"),
    "二色": _always("にしょく"),
}
