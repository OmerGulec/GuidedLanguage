"""Japanese typed in Latin letters, as kana: たべる for taberu."""

import re

_VOWELS = "aiueo"
# Each consonant's kana for a, i, u, e, o; a space where the row has none.
_ROWS = {
    "": "あいうえお",
    "k": "かきくけこ",
    "g": "がぎぐげご",
    "s": "さしすせそ",
    "z": "ざじずぜぞ",
    "t": "たちつてと",
    "d": "だぢづでど",
    "n": "なにぬねの",
    "h": "はひふへほ",
    "b": "ばびぶべぼ",
    "p": "ぱぴぷぺぽ",
    "m": "まみむめも",
    "y": "や ゆ よ",
    "r": "らりるれろ",
    "w": "わ   を",
}
# The spellings that say a sound as English ears have it: shi beside si.
_BY_EAR = {"shi": "し", "chi": "ち", "tsu": "つ", "fu": "ふ", "ji": "じ"}
_GLIDES = {
    "ky": "き",
    "gy": "ぎ",
    "sy": "し",
    "sh": "し",
    "zy": "じ",
    "jy": "じ",
    "j": "じ",
    "ty": "ち",
    "ch": "ち",
    "ny": "に",
    "hy": "ひ",
    "by": "び",
    "py": "ぴ",
    "my": "み",
    "ry": "り",
}
_SMALL = {"a": "ゃ", "u": "ゅ", "o": "ょ", "e": "ぇ"}

_SYLLABLES = {
    **{
        consonant + vowel: kana
        for consonant, row in _ROWS.items()
        for vowel, kana in zip(_VOWELS, row, strict=True)
        if kana != " "
    },
    **{glide + v: kana + small for glide, kana in _GLIDES.items() for v, small in _SMALL.items()},
    **_BY_EAR,
    "-": "ー",
}
# A long vowel under one bar, as kana mostly writes it: tōkyō.
_LONG = str.maketrans({"ā": "aa", "ī": "ii", "ū": "uu", "ē": "ei", "ō": "ou"})
_LONGEST = max(map(len, _SYLLABLES))
# A consonant said twice, as in kitte and matcha.
_DOUBLED = re.compile(r"([kgsztdhbpcjf])\1|tch")
_N = re.compile(r"n(?:'|(?![aiueoy]))")


def kana(latin: str) -> str | None:
    """The hiragana that Latin letters spell; None where they spell none."""
    latin = latin.translate(_LONG)
    found = ""
    at = 0
    while at < len(latin):
        if _DOUBLED.match(latin, at):
            found, at = found + "っ", at + 1
        elif (n := _N.match(latin, at)) is not None:
            found, at = found + "ん", n.end()
        else:
            sizes = range(_LONGEST, 0, -1)
            syllable = next((s for k in sizes if (s := latin[at : at + k]) in _SYLLABLES), None)
            if syllable is None:
                return None
            found, at = found + _SYLLABLES[syllable], at + len(syllable)
    return found
