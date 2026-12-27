"""Finding words by how they are written, in whatever form (011)."""

import pytest

from core.pack import Word
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from langs.ja.lookup import Lookup
from langs.ja.romaji import kana
from store.paths import GRAMMAR_RULES

# The most common first; the library has none of those after 奏する.
WORDS = [
    ("帰る", "かえる"),
    ("する", "する", "為る"),
    ("そう", "そう"),
    ("続く", "つづく"),
    ("行く", "いく"),
    ("言う", "いう"),
    ("変える", "かえる"),
    ("読む", "よむ"),
    ("呼ぶ", "よぶ"),
    ("手伝う", "てつだう"),
    ("貰う", "もらう"),
    ("会う", "あう"),
    ("行う", "おこなう"),
    ("自転車", "じてんしゃ"),
    ("車", "くるま"),
    ("気", "き"),
    ("気がする", "きがする"),
    ("返る", "かえる"),
    ("蛙", "かえる"),
    ("下", "した"),
    ("コーヒー", "コーヒー"),
    ("奏する", "そうする"),
    ("孵る", "かえる"),
]
GRAMMAR = {
    "te-morau": "てもらう",
    "ta": "た",
    "te-ta": "V-て・V-た",
    "potential": "V-える・V-られる",
}


def word(*forms: str) -> Word:
    written, reading, *others = forms
    return Word(written, (*others, written), (reading,), ("meaning",), common=True, role="other")


LOOKUP = Lookup(
    [word(*forms) for forms in WORDS],
    len(WORDS) - 1,
    GRAMMAR,
    Analyser(),
    Grammar(read_rules(GRAMMAR_RULES)),
)


@pytest.mark.parametrize(
    ("typed", "parts"),
    [
        ("手伝ってもらった", ["手伝う", "te-morau", "ta"]),
        # The sound is that of 帰る and 返る, not of 変える, which is かえた, nor of the frog; and
        # 孵る is not in the library.
        ("かえった", ["帰る", "返る", "ta"]),
        ("よんで", ["読む", "呼ぶ", "te.and", "te.cause"]),
        ("いった", ["行く", "言う", "ta"]),
        ("行った", ["行く", "行う", "ta"]),
        ("会えた", ["会う", "potential", "ta"]),
        ("気がした", ["気がする", "ta"]),
        ("自転車で行った", ["自転車", "de.place", "de.means", "de.cause", "de.scope", "da"]),
        ("そうした", ["そう", "する", "ta"]),
    ],
)
def test_an_inflected_form_comes_apart_into_every_word_it_may_be(
    typed: str, parts: list[str]
) -> None:
    found = LOOKUP.made_of(typed)
    assert found[: len(parts)] == parts


def test_kana_half_typed_is_made_of_nothing() -> None:
    assert LOOKUP.made_of("たべ") == []


def test_words_and_forms_are_found_as_written_or_as_read_in_either_kana() -> None:
    assert LOOKUP.written_so("かえる") == ["帰る", "変える", "返る", "蛙", "孵る"]
    assert LOOKUP.written_so("帰る") == ["帰る"]
    assert LOOKUP.written_so("こーひー") == LOOKUP.written_so("コーヒー") == ["コーヒー"]
    assert LOOKUP.written_so("つずく") == ["続く"]
    assert LOOKUP.written_so("た") == ["ta", "te-ta"]


def test_a_kanji_finds_the_words_it_is_in() -> None:
    assert list(LOOKUP.holding("車")) == ["自転車", "車"]
    assert list(LOOKUP.holding("もら")) == ["貰う", "te-morau"]


@pytest.mark.parametrize(
    ("latin", "said"),
    [
        ("taberu", "たべる"),
        ("kitte", "きって"),
        ("matcha", "まっちゃ"),
        ("konnichiha", "こんにちは"),
        ("kin'en", "きんえん"),
        ("kinen", "きねん"),
        ("shashin", "しゃしん"),
        ("syasin", "しゃしん"),
        ("jugyou", "じゅぎょう"),
        ("tsuzuku", "つずく"),
        ("ko-hi-", "こーひー"),
        ("want", None),
        ("eat", None),
        ("yi", None),
    ],
)
def test_latin_letters_spell_kana_or_nothing(latin: str, said: str | None) -> None:
    assert kana(latin) == said
