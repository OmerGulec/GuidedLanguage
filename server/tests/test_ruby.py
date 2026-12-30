from pathlib import Path

import pytest

from langs.ja.analyser import Analyser, Lexicon, read_readings
from langs.ja.dictionary import Entry, read_jmdict
from langs.ja.ruby import Ruby, japanese, ruby
from langs.ja.tokens import Token

ENTRIES = list(read_jmdict(Path(__file__).parent / "fixtures" / "jmdict.xml"))
READINGS = read_readings(Path(__file__).parents[2] / "content" / "ja" / "readings.tsv")


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser()


@pytest.fixture(scope="module")
def lexicon() -> Lexicon:
    return Lexicon(ENTRIES, READINGS)


def read(analyser: Analyser, lexicon: Lexicon, text: str) -> dict[str, Ruby]:
    tokens = analyser.tokens(text)
    return {
        text[r.start : r.end]: r for r in ruby(tokens, list(lexicon.words(tokens)), lexicon, {})
    }


def test_kana_after_kanji_carry_no_reading(analyser: Analyser, lexicon: Lexicon) -> None:
    found = read(analyser, lexicon, "お茶を飲みました。")
    assert {text: r.kana for text, r in found.items()} == {"茶": "ちゃ", "飲": "の"}


def test_kana_between_kanji_split_the_reading(analyser: Analyser, lexicon: Lexicon) -> None:
    found = read(analyser, lexicon, "子供が泣き出した。")
    assert (found["泣"].kana, found["出"].kana) == ("な", "だ")
    assert found["泣"].word == found["出"].word
    assert found["泣"].word is not None


def test_a_compound_is_read_as_the_dictionary_lists_it(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    assert read(analyser, lexicon, "日曜日に行く。")["日曜日"].kana == "にちようび"


def test_the_readings_table_overrides_the_analyser(analyser: Analyser, lexicon: Lexicon) -> None:
    assert read(analyser, lexicon, "私は行く。")["私"].kana == "わたし"
    assert read(analyser, lexicon, "私達は行く。")["私達"].kana == "わたしたち"
    assert read(analyser, lexicon, "と言うか。")["言"].kana == "い"
    assert read(analyser, lexicon, "相手にも言える事だ。")["言"].kana == "い"


def test_a_word_of_several_parts_is_read_as_usual(analyser: Analyser) -> None:
    mountain = _entry(1, "富士山", "ふじやま", "ふじさん")
    lexicon = Lexicon([mountain], READINGS)
    assert read(analyser, lexicon, "富士山に登る。")["富士山"].kana == "ふじさん"


def test_a_form_of_a_compound_keeps_the_sound_that_changed(analyser: Analyser) -> None:
    careful = _entry(1, "注意深い", "ちゅういぶかい")
    good = _entry(2, "格好良い", "かっこういい")
    lexicon = Lexicon([careful, good], READINGS)
    assert read(analyser, lexicon, "注意深く読む。")["注意深"].kana == "ちゅういぶか"
    assert read(analyser, lexicon, "格好良く見える。")["格好良"].kana == "かっこうよ"


def _entry(id: int, spelling: str, *readings: str) -> Entry:
    meaning = (("something",),)
    return Entry(id, (spelling,), readings, meaning, frozenset({"n", "adj-i"}), True, "thing")


def test_a_name_has_a_reading_and_no_word(analyser: Analyser, lexicon: Lexicon) -> None:
    found = read(analyser, lexicon, "田中さんが来た。")["田中"]
    assert (found.kana, found.word) == ("たなか", None)


def test_a_reading_that_cannot_be_aligned_covers_the_whole_word(lexicon: Lexicon) -> None:
    day = Token(
        surface="3日",
        lemma="3日",
        base="3日",
        reading="みっか",
        written_reading="みっか",
        surface_reading="みっか",
        part_of_speech="名詞",
        subtype="数詞",
        conjugation="*",
        inflection="*",
        start=2,
        end=4,
    )
    assert ruby([day], [], lexicon, {}) == [Ruby(2, 4, "みっか", None)]


def test_japanese_is_found_inside_english() -> None:
    text = "Makes the noun before it describe the noun after it: 私の本, my book; 日本の車。"
    assert [text[start:end] for start, end in japanese(text)] == ["私の本", "日本の車。"]
