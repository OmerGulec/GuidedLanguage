"""How the numbers of a text and what they count are read together, where the analyser reads each as
if it stood alone.

A longer word with a number in it is read as the dictionary lists it (四天王, 一日中)."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise

from langs.ja.alignment import divided, unvoiced
from langs.ja.analyser import Lexicon
from langs.ja.counters import (
    BY_NOUGHTS,
    DIGITS,
    HUNDRED,
    NAMES,
    TEN,
    WHAT,
    Counters,
    Number,
    Together,
    is_number,
    plain,
)
from langs.ja.number_contexts import IN_KANA, SETTLED, SETTLED_WHOLE, surface_at
from langs.ja.tokens import NOUN, PREFIX, PRONOUN, SUFFIX, VERB, Token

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
# No word: a long number, 〇〇, which stands for one left out, 一二, which is listed as twelve, a
# date, though 十月十日 is also how long a child is carried, and 三つ目, which is the third and
# hardly ever somebody with three eyes (みつめ).
NO_WORD = re.compile(rf"\d{{3}}|〇|^一[{DIGITS}]$|月.+日|^[{DIGITS}]つ目$")

# How many tokens a counter (人, 目) and a listed word (一, 挙手, 一, 投足) are looked for in.
LONGEST_COUNTER, LONGEST_WORD = 2, 5

# What 何 is なん before: 何だ, 何で, 何と, 何の, 何て, 何なら.
BEHIND_NAN = frozenset("だでとのてたな")
NAN_WORDS = frozenset({"ら", "なり"})


@dataclass(frozen=True, slots=True)
class Heard:
    """How a token is read beside the others."""

    kana: str
    # Whether digits show it too: the か of 2日 says nothing without its ふつ.
    over_digits: bool = False
    # Whether the word itself is read so, though its entry doesn't list it: the なん of 何の.
    of_word: bool = False


def heard_together(
    tokens: Sequence[Token], counters: Counters, lexicon: Lexicon
) -> dict[int, Heard]:
    """How the tokens in and around the numbers of a text are read, by where each starts."""
    if not any(is_number(token) or token.surface in SETTLED_WHOLE for token in tokens):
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
    while end < len(tokens) and is_number(tokens[end]):
        before = tokens[end - 1]
        # The 何 of 何一つ begins no number, as that of 何十 does.
        apart = before.end < tokens[end].start or before.part_of_speech == PRONOUN
        if end > start and apart:
            break
        end += 1
    return end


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
        written = plain("".join(token.surface for token in counted))
        settle, counter = SETTLED.get(written), counters.get(written)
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
    if surface_at(after, 0) == "気":
        return [Heard("なに"), Heard("げ")]
    if not after:
        return []
    behind = after[0]
    is_nan = behind.surface in NAN_WORDS or (not behind.is_word and behind.surface[0] in BEHIND_NAN)
    return [Heard("なん", of_word=True) if is_nan else Heard("なに")]


def _whole(tokens: Sequence[Token], at: int) -> list[Heard]:
    """A number and what it counts that the analyser takes for one word, read otherwise."""
    settle = SETTLED_WHOLE.get(tokens[at].surface)
    kana = settle and settle(tokens[:at], tokens[at + 1 :])
    return [Heard(kana)] if kana else []


def _is_unbroken(tokens: Sequence[Token]) -> bool:
    """Whether nothing stands between tokens."""
    return all(before.end == after.start for before, after in pairwise(tokens))


def _number(tokens: Sequence[Token], start: int, end: int) -> Number | None:
    if start == end:
        return None
    text = written = "".join(plain(token.surface) for token in tokens[start:end])
    while THOUSANDS.match(written) and _follows_number(tokens, start, COMMA):
        start -= 2
        written = plain(tokens[start].surface) + written

    *earlier, written = IN_A_ROW.split(written)
    written = IN_KANA.get(written) or in_kanji(written)
    if written[-1:] not in NAMES:
        return None
    if _follows_number(tokens, start, IN_A_ROW):
        before = in_kanji(plain(tokens[start - 2].surface))
        if before + written in DIGITS:
            earlier.append(before)
    begun = surface_at(tokens[:start], -1) in BEGINS_NUMBER and _continues_word(tokens, start)
    whole = not (earlier or begun or _follows_number(tokens, start, POINT))
    return Number(text, written, whole)


def _follows_number(tokens: Sequence[Token], start: int, mark: re.Pattern[str]) -> bool:
    return (
        start >= 2
        and mark.fullmatch(plain(tokens[start - 1].surface)) is not None
        and is_number(tokens[start - 2])
    )


def in_kanji(text: str) -> str:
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
        unit = counters.get(plain(run[at].surface))
        before = in_kanji(plain(run[at - 1].surface))
        if unit is not None and before[-1] in NAMES:
            together = unit.behind(Number(before, before, whole=False))
            said[at - 1] = _ending_in(said[at - 1], before[-1], together.number)
            said[at] = together.counter
    return said


def _alone(token: Token) -> str:
    """How a token is read by itself, a number not as it is beside one counter only (ふた)."""
    written = in_kanji(plain(token.surface))
    names = [NAMES.get(sign, "") for sign in written]
    if not is_number(token) or "" in names:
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
    inside = surface_at(tokens[:start], -1) == ORDINAL or (
        not is_number(tokens[start]) and _continues_word(tokens, start)
    )
    if inside or not any(map(is_number, tokens[start : end - 1])):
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
            Heard(k, is_number(token) and (heard.over_digits or changed_behind))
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
    holds_number = any(map(is_number, parts[:-1])) and parts[0].surface != WHAT
    # The か of 一か八か, too, though it is no word.
    are_words = all(
        (token.is_word or token.surface == "か") and token.conjugation == UNINFLECTED
        for token in parts
    )
    written = plain("".join(token.surface for token in parts))
    if not (holds_number and are_words and _is_unbroken(parts)) or NO_WORD.search(written):
        return None
    return lexicon.listed_reading(in_kanji(written))
