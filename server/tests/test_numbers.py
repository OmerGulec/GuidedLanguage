import re
from dataclasses import dataclass
from pathlib import Path

import pytest

from langs.ja.alignment import divided
from langs.ja.analyser import Analyser, Lexicon, read_readings, word
from langs.ja.checks import check_readings
from langs.ja.counters import Counters, read_counters
from langs.ja.dictionary import Entry, read_jmdict
from langs.ja.ruby import Ruby, ruby, with_readings
from store.paths import CONTENT


def listed(id: int, spelling: str, reading: str) -> Entry:
    return Entry(id, (spelling,), (reading,), (("",),), frozenset({"n"}), True, "thing")


def plain(printed: str) -> str:
    return re.sub(r"\[.+?\]", "", printed)


# As JMdict lists them.
BOOK = listed(1522150, "本", "ほん")
WORDS = [
    BOOK,
    listed(1, "四天王", "してんのう"),
    listed(2, "七五三", "しちごさん"),
    listed(3, "一日中", "いちにちじゅう"),
    listed(4, "一人暮らし", "ひとりぐらし"),
    listed(5, "十月十日", "とつきとおか"),
    listed(6, "第一", "だいいち"),
    listed(7, "紙一枚", "かみいちまい"),
    listed(1577100, "何", "なに"),
    listed(8, "三日坊主", "みっかぼうず"),
    listed(9, "一か八か", "いちかばちか"),
]


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser()


@pytest.fixture(scope="module")
def lexicon() -> Lexicon:
    fixture = Path(__file__).parent / "fixtures" / "jmdict.xml"
    return Lexicon([*read_jmdict(fixture), *WORDS], read_readings(CONTENT / "readings.tsv"))


@pytest.fixture(scope="module")
def counters() -> Counters:
    return read_counters(CONTENT / "counters.tsv")


@dataclass(frozen=True, slots=True)
class Reader:
    analyser: Analyser
    lexicon: Lexicon
    counters: Counters

    def ruby(self, text: str) -> list[Ruby]:
        tokens = self.analyser.tokens(text)
        return ruby(tokens, list(self.lexicon.words(tokens)), self.lexicon, self.counters)

    def printed(self, text: str) -> str:
        return with_readings(text, self.ruby(text))


@pytest.fixture(scope="module")
def reader(analyser: Analyser, lexicon: Lexicon, counters: Counters) -> Reader:
    return Reader(analyser, lexicon, counters)


@pytest.mark.parametrize(
    "expected",
    [
        "一[いっ]回[かい]だけだ。",
        "一[いち]枚[まい]だけだ。",
        "六[ろっ]回[かい]だけだ。",
        "六[ろく]歳[さい]だ。",
        "十[じゅっ]歳[さい]だ。",
        "十[じゅっ]キロもある。",
        "一[いち]キロもある。",
        "一[ひと]箱[はこ]だけだ。",
        "三[さん]本[ぼん]だけだ。",
        "三[さん]分[ぷん]だけだ。",
        "八[はっ]本[ぽん]だけだ。",
        "三百[さんびゃっ]本[ぽん]もある。",
        "3千[ぜん]本[ぼん]もある。",
    ],
)
def test_sounds_change_where_a_number_meets_what_it_counts(reader: Reader, expected: str) -> None:
    assert reader.printed(plain(expected)) == expected


@pytest.mark.parametrize(
    "expected",
    [
        "20分[ぷん]だけだ。",
        "25分[ふん]だけだ。",
        "3,000本[ぼん]もある。",
        "１００本[ぽん]もある。",
        "1.5本[ほん]だけだ。",
        "9時[じ]だ。",
    ],
)
def test_digits_are_left_bare_and_change_what_they_count(reader: Reader, expected: str) -> None:
    assert reader.printed(plain(expected)) == expected


@pytest.mark.parametrize(
    "expected",
    [
        "2[ふつ]日[か]かかる。",
        "12日[にち]かかる。",
        "14[じゅうよっ]日[か]かかる。",
        "二十[はつ]日[か]かかる。",
        "2、3日[にち]かかる。",
        "二[に]、三[さん]日[にち]かかる。",
        "1日[にち]、2[ふつ]日[か]とかかる。",
        "5~10[とお]日[か]かかる。",
        "1[ひと]人[り]だ。",
        "1.1人[にん]だ。",
        "11人[にん]だ。",
        "2[ふた]人[り]目[め]だ。",
        "2人前[にんまえ]だ。",
    ],
)
def test_a_number_is_read_in_its_own_way_only_where_it_is_all_that_is_counted(
    reader: Reader, expected: str
) -> None:
    assert reader.printed(plain(expected)) == expected


@pytest.mark.parametrize(
    "expected",
    [
        "4月[がつ]1[つい]日[たち]だ。",
        "1日[にち]だけだ。",
        "三[さん]分[ぶん]の一[いち]だ。",
        "三[さん]割[わり]三[さん]分[ぶ]だ。",
        "十[じゅう]分[ぶん]気[き]をつける。",
        "もう十[じゅっ]分[ぷん]ほどかかる。",
        "歩[ある]くのに十分[じゅっぷん]かかる。",
        "二十[はた]歳[ち]だ。",
        "百[ひゃく]二十[にじゅっ]歳[さい]だ。",
        "もう一[ひと]月[つき]だ。",
        "一[いち]月[がつ]だ。",
        "ひと月[つき]かかる。",
        "三[さん]対[たい]二[に]だ。",
        "三[さん]対[つい]の翼[つばさ]。",
        "何[なん]本[ぼん]ですか。",
        "何[なに]パンですか。",
        "何[なん]の本[ほん]ですか。",
        "何[なん]でもいい。",
        "何[なに]もない。",
        "何[なに]気[げ]に",
        "何[なに]一[ひと]つない。",
        "今[いま]何時[なんじ]か分[わ]かりますか。",
        "トムは何時[いつ]来[き]てもいい。",
        "何[い]時[つ]でもいい。",
    ],
)
def test_the_words_around_settle_how_a_number_is_read(reader: Reader, expected: str) -> None:
    assert reader.printed(plain(expected)) == expected


@pytest.mark.parametrize(
    "expected",
    [
        "四[し]天王[てんのう]だ。",
        "七五三[しちごさん]だ。",
        "1日[にち]中[じゅう]だ。",
        "1[ひと]人[り]暮[ぐ]らしだ。",
        "3[みっ]日[か]坊主[ぼうず]だ。",
        "一[いち]か八[ばち]かだ。",
        "第一[だいいっ]回[かい]だ。",
        "10月[がつ]10[とお]日[か]だ。",
        "原稿[げんこう]用[よう]紙[し]一[いち]枚[まい]だ。",
    ],
)
def test_a_longer_word_with_a_number_is_read_as_the_dictionary_lists_it(
    reader: Reader, expected: str
) -> None:
    assert reader.printed(plain(expected)) == expected


def test_a_sound_a_word_has_only_behind_a_number_is_not_the_words(reader: Reader) -> None:
    def book(text: str) -> tuple[str, bool]:
        over = next(r for r in reader.ruby(text) if text[r.start : r.end] == "本")
        return over.kana, over.word is not None and over.word.item == word(BOOK).id

    assert book("本がある。") == ("ほん", True)
    assert book("二本ある。") == ("ほん", True)
    assert book("三本ある。") == ("ぼん", False)


def test_whoever_knows_the_word_for_what_knows_both_its_readings(reader: Reader) -> None:
    def is_linked(text: str) -> bool:
        return next(r for r in reader.ruby(text) if text[r.start] == "何").word is not None

    assert is_linked("何もない。")
    assert is_linked("何でもない。")


def test_a_reading_is_shared_out_over_the_parts_it_is_nearest_to() -> None:
    assert divided("しちごさん", ("なな", "ご", "さん")) == ("しち", "ご", "さん")
    assert divided("じっちゅうはっく", ("じゅう", "ちゅう", "はち", "きゅう")) == (
        *("じっ", "ちゅう", "はっ", "く"),
    )
    assert divided("ふたことみこと", ("にごん", "さん", "げん")) == ("ふたこと", "み", "こと")


def test_reading_checks_report_a_sentence_printed_otherwise(reader: Reader, tmp_path: Path) -> None:
    checks = tmp_path / "reading-checks.tsv"
    checks.write_text("二[ふつ]日[か]だ。\n二[ふた]日[か]だ。\n", encoding="utf-8")
    assert check_readings(reader.analyser, reader.lexicon, reader.counters, {}, checks) == [
        "二[ふつ]日[か]だ。: expected 二[ふた]日[か]だ。"
    ]
