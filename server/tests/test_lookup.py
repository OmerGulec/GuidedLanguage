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
    ("飲む", "のむ"),
    ("買う", "かう"),
    ("借りる", "かりる"),
    ("起きる", "おきる"),
    ("置く", "おく"),
    ("刈る", "かる"),
    ("高い", "たかい"),
    ("食べる", "たべる"),
    ("学生", "がくせい"),
    ("楽", "がく"),
    ("所為", "せい"),
    ("魚", "さかな"),
    ("裂く", "さく"),
    ("疲れる", "つかれる"),
    ("付く", "つく"),
    ("酸", "さん"),
    ("さん", "さん"),
    ("飲める", "のめる"),
    ("噛む", "かむ"),
    ("簡単", "かんたん"),
    ("一体", "いったい"),
    ("積む", "つむ"),
    ("冷たい", "つめたい"),
    ("割る", "わる"),
    ("私", "わたし"),
    ("富む", "とむ"),
    ("如何", "どう"),
    ("奏する", "そうする"),
    # "Whoa", to a horse.
    ("どう", "どう"),
    ("孵る", "かえる"),
]
USED = WORDS.index(("奏する", "そうする")) + 1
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
    USED,
    GRAMMAR,
    Analyser(),
    Grammar(read_rules(GRAMMAR_RULES)),
)


def parts(typed: str) -> list[list[str]]:
    """What a text comes apart into, with the words of one place together."""
    return [list(part.items) for part in LOOKUP.parts(typed)]


@pytest.mark.parametrize(
    ("typed", "found"),
    [
        ("手伝ってもらった", [["手伝う"], ["te-morau"], ["ta"]]),
        ("行った", [["行く", "行う"], ["ta"]]),
        ("会えた", [["会う"], ["potential"], ["ta"]]),
        ("気がした", [["気がする"], ["ta"]]),
        ("自転車で行った", [["自転車"], ["de.place", "de.means", "de.cause", "de.scope", "da"]]),
        ("学生さん", [["学生"], ["さん"]]),
        ("どうした", [["如何"], ["する"], ["ta"]]),
    ],
)
def test_what_is_typed_comes_apart_into_its_words_and_forms(
    typed: str, found: list[list[str]]
) -> None:
    assert parts(typed)[: len(found)] == found


@pytest.mark.parametrize(
    ("typed", "words"),
    [
        # The sound is that of 帰る and 返る, not of 変える, which is かえた, nor of the frog; and
        # 孵る is not in the library.
        ("かえった", ["帰る", "返る"]),
        ("よんで", ["読む", "呼ぶ"]),
        ("いった", ["行く", "言う"]),
        # The analyser alone reads のみ, "only", 置く, 刈る, and か with って.
        ("のみます", ["飲む"]),
        ("おきました", ["起きる", "置く"]),
        ("かりません", ["借りる", "刈る"]),
        ("かって", ["買う", "刈る"]),
        ("のめます", ["飲む"]),
        ("のもう", ["飲む"]),
        ("たかくない", ["高い"]),
        ("した", ["する"]),
    ],
)
def test_an_inflected_form_in_kana_is_of_every_word_it_may_be(typed: str, words: list[str]) -> None:
    found, *forms = LOOKUP.parts(typed)
    assert (found.items, found.is_word) == (words, True)
    assert not any(form.is_word for form in forms)


@pytest.mark.parametrize(
    "typed",
    [
        # A word half typed, and one that only sounds like a form: 買った is not かた.
        "たべ",
        "のま",
        "かた",
        # 学生 is no 楽 and せい, 魚 no 裂かない cut short, and 疲れる no form of 付く to tell of.
        "がくせい",
        "さかな",
        "つかれる",
        # Nor 一体 言う, 簡単 噛む, which is かんだ, 冷たい 積む or 私 割る, which is わった.
        "いったい",
        "かんたん",
        "つめたい",
        "わたし",
        # 田中 is a name.
        "田中さん",
    ],
)
def test_nothing_comes_apart_by_chance(typed: str) -> None:
    assert parts(typed) == []


def test_kana_that_is_no_word_comes_apart_into_several() -> None:
    assert parts("がくせいです") == [["学生"], ["desu"]]
    assert parts("そうした")[:2] == [["そう"], ["する"]]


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


def test_a_sentence_gives_its_words_as_it_spells_them_and_what_is_no_word_listed() -> None:
    places, lacking = LOOKUP.in_sentence("トムは、自転車を借りて、ガンダルで高い魚を食べた。")
    assert [place.words[0] for place in places] == ["自転車", "借りる", "高い", "魚", "食べる"]
    assert [place.spelling for place in places] == ["自転車", "借りる", "高い", "魚", "食べる"]
    # A name is no word that only sounds like it: 富む.
    assert lacking == ["トム", "ガンダル"]
    kana, _ = LOOKUP.in_sentence("たかいさかなを、たべた。")
    assert [place.spelling for place in kana] == [None, None, None]
