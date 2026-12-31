"""Reading a list of words as people keep one (docs/start.md, The list)."""

from time import perf_counter

import pytest

from core.pack import Word
from langs.ja import wordlist
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from langs.ja.lookup import Lookup
from langs.ja.wordlist import WordLists, WordsRead
from store.paths import GRAMMAR_RULES

# How each word is written, read and meant, and how common it is; the library lacks the last ones.
WORDS = [
    ("気", "き", "feeling", 100),
    ("人", "ひと", "person", 90),
    ("食べる", "たべる", "to eat", 80),
    ("買う", "かう", "to buy", 70),
    ("行く", "いく", "to go", 60),
    ("日本語", "にほんご", "Japanese (language)", 50),
    ("水", "みず", "water", 40),
    ("猫", "ねこ", "cat", 40),
    ("お茶", "おちゃ", "tea", 30),
    ("パン", "パン", "bread", 30),
    ("箸", "はし", "chopsticks", 20),
    ("橋", "はし", "bridge", 15),
    ("木", "き", "tree", 12),
    ("食べ物", "たべもの", "food", 10),
    ("勉強", "べんきょう", "study", 10),
    ("綺麗", "きれい", "pretty", 10),
    ("お酒", "おさけ", "alcohol", 5),
    ("Ｔシャツ", "ティーシャツ", "T-shirt", 5),
    ("シャツ", "シャツ", "shirt", 5),
    ("富む", "とむ", "to be rich", 4),
    ("忌", "き", "mourning", 2),
    ("来る", "くる", "to come", 2),
    ("着る", "きる", "to wear", 2),
    ("コーヒー", "コーヒー", "coffee", 2),
    ("回増", "かいます", "a word no text has", 0),
]
FREQUENCY = {
    "ひらく": 9.0,
    "あく": 8.0,
    **{written: float(often) for written, _, _, often in WORDS if often},
}


def word(written: str, reading: str, means: str) -> Word:
    spellings = () if written == reading else (written,)
    return Word(written, spellings, (reading,), (means,), common=True, role="other")


ENTRIES = [
    # Two words written alike.
    Word("ひらく", ("開く",), ("ひらく",), ("to open something",), common=True, role="action"),
    Word("あく", ("開く",), ("あく",), ("to be open",), common=True, role="action"),
    *(word(written, reading, means) for written, reading, means, _ in WORDS),
]
LISTS = WordLists(
    Lookup(ENTRIES, len(FREQUENCY), {}, Analyser(), Grammar(read_rules(GRAMMAR_RULES))),
    {entry.id: entry.glosses[0] for entry in ENTRIES},
    FREQUENCY,
    {entry.id: entry.spellings[0] if entry.spellings else None for entry in ENTRIES},
)


def read(text: str) -> WordsRead:
    found = LISTS.read(text)
    assert found is not None
    return found


def words(text: str) -> list[str]:
    """What each line is taken for."""
    return [line.words[0] for line in read(text).found]


@pytest.mark.parametrize(
    ("text", "found"),
    [
        # Typed, a word to a line, in kanji or in kana.
        ("猫\nみず\n\nパン\n", ["猫", "水", "パン"]),
        # Several on one line, none of them the reading of another.
        ("水、おちゃ、パン", ["水", "お茶", "パン"]),
        # A reading behind a slash, a space, a tab or in brackets, or ahead of the kanji.
        ("猫/ねこ\n橋/はし", ["猫", "橋"]),
        ("猫 ねこ\nはし 橋", ["猫", "橋"]),
        ("はし\t橋\tbridge\nたべる\t食べる\tto eat", ["橋", "食べる"]),
        ("食べ物(たべもの)\n橋【はし】\n猫 （ねこ） cat", ["食べ物", "橋", "猫"]),
        ("食(た)べる\n行(い)く to go", ["食べる", "行く"]),
        # What brackets leave out of a word, or may be left out.
        ("きれい[な]\n勉強(する)\nお(さけ)", ["綺麗", "勉強", "お酒"]),
        ("1. 猫 cat\n2. 水 water", ["猫", "水"]),
        ("Tシャツ\nshirt シャツ", ["Ｔシャツ", "シャツ"]),
        # Forms a textbook lists its verbs in, though a word nobody has sounds like one.
        ("たべます\n食べます\nかいます", ["食べる", "買う"]),
        ("勉強する", ["勉強"]),
        # Kana first with its kanji in brackets, as dictionaries head an entry.
        ("はし【橋】\nき(木)", ["橋", "木"]),
        # A form with its reading, which tells 開く (あく) from 開く (ひらく).
        ("開きます あきます\nきます(着ます)\nきます(来ます)", ["あく", "着る", "来る"]),
        # Several words of a line, with English or without.
        ("Lesson 3: 水、猫、パン\n箸/橋 homophones", ["水", "猫", "パン", "箸", "橋"]),
        ("猫 cat, 木 tree", ["猫", "木"]),
    ],
)
def test_a_list_is_read_as_people_type_or_copy_it(text: str, found: list[str]) -> None:
    assert words(text) == found
    assert read(text).missing == []


def test_an_export_of_anki_is_read_past_its_head_its_marks_and_its_deck() -> None:
    plain = (
        "#separator:tab\n#html:true\n#tags column:4\n"
        "食[た]べる\tto eat\t[sound:taberu.mp3]\t人\n"
        " 日本語[にほんご]\tJapanese\t\t人\n"
        "食[た]べ 物[もの]\tfood\t\t人\n"
        "<b>猫</b>\tcat&nbsp;(animal)<br>\t\t人\n"
        "<div>お<b>茶</b></div>\ttea\t\t人\n"
        "<ruby>買<rp>(</rp><rt>か</rt><rp>)</rp></ruby>う\tto buy\t\t人\n"
        "<ruby>行<rt>い</rt></ruby>く\tto go\t\t人\n"
    )
    assert words(plain) == ["食べる", "日本語", "食べ物", "猫", "お茶", "買う", "行く"]
    with_decks = (
        "#separator:semicolon\n#html:false\n#guid column:1\n#deck column:2\n"
        "xA$b;日本語::N5;橋;はし;bridge\n"
        "q2;日本語::N5;はし;はし;chopsticks\n"
    )
    assert words(with_decks) == ["橋", "箸"]
    assert read(plain).missing == read(with_decks).missing == []


def test_the_word_meant_is_the_one_whose_meaning_stands_beside_it() -> None:
    assert [line.words for line in read("はし\nはし bridge").found] == [("箸", "橋"), ("橋",)]
    assert [line.words for line in read("はし bridge\nき tree").found] == [("橋",), ("木",)]
    # English that fits none of them tells nothing, nor does the name of a sound.
    assert [line.words for line in read("はし something").found] == [("箸", "橋")]
    assert [line.words for line in read("き[sound:tree.mp3]").found] == [("気", "木")]


def test_another_word_is_asked_about_only_where_somebody_may_well_mean_it() -> None:
    # 木 is a tenth as common as 気, 忌 is not; nor is 富む asked about for a name.
    assert [line.words for line in read("き").found] == [("気", "木")]
    assert read("トム\nねこ").missing == ["トム"]


def test_what_means_no_word_is_named_and_a_word_said_again_counts_once() -> None:
    found = read("猫\nたなかさん\n私は猫を食べる\nねこ\n猫 ねこ\nLesson 2\n")
    assert [line.words for line in found.found] == [("猫",)]
    assert found.missing == ["たなかさん", "私は猫を食べる", "Lesson 2"]
    assert found.twice == ["ねこ", "猫"]
    # Whoever has the chopsticks in their list may mean the bridge by はし.
    assert [line.words for line in read("箸\nはし").found] == [("箸",), ("箸", "橋")]
    assert read("はし\nはし").twice == ["はし"]


def test_a_word_written_out_is_taken_whatever_else_the_line_before_may_mean() -> None:
    """An earlier line may have offered it, and left it without a tick."""
    for text in ("はし\n橋\n箸", "橋\nはし\n箸", "箸\n橋\nはし"):
        assert {"橋", "箸"} <= {line.words[0] for line in read(text).found}
    assert read("はし\n橋").twice == []


def test_a_list_in_latin_letters_is_read_as_it_sounds_and_one_in_english_is_none() -> None:
    assert words("neko\ntaberu - to eat\nNihongo\nMizu = water\nTom") == [
        "猫",
        "食べる",
        "日本語",
        "水",
    ]
    assert [line.typed for line in read("1. neko\n2. mizu").found] == ["neko", "mizu"]
    # With its English behind it or ahead, several on a line, and vowels said long.
    assert words("neko cat\nmizu water\ncat\ttaberu") == ["猫", "水", "食べる"]
    assert words("to eat\ttaberu\nto buy\tkau") == ["食べる", "買う"]
    assert words("neko, mizu, pan") == ["猫", "水", "パン"]
    assert words("koohii\nneko") == ["コーヒー", "猫"]
    assert read("neko\nmizu\nnekoneko").missing == ["nekoneko"]
    # Some English is spelled as Japanese sounds: ki would be 気, kau 買う.
    assert LISTS.read("dog\ncat\nto eat\nwater\nki") is None
    assert LISTS.read("to eat\nto go\nto see\nto buy") is None
    assert LISTS.read("neko matters\nki change\nmizu mind") is None
    assert LISTS.read(" \n\n") is None


def test_a_long_list_is_read_up_to_a_limit_and_the_rest_is_told(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(wordlist, "MOST_LINES", 2)
    found = read("猫\n\n水\nパン\n箸\n")
    assert [line.words[0] for line in found.found] == ["猫", "水"]
    assert found.left_over == 2


@pytest.mark.parametrize(
    "line",
    [
        "猫" + " " * 50_000 + "猫",
        "猫" * 50_000,
        "a" * 50_000 + "猫",
        "(" * 50_000 + "猫",
        "<" * 50_000,
    ],
)
def test_no_line_holds_up_the_server_however_long(line: str) -> None:
    began = perf_counter()
    LISTS.read(line)
    assert perf_counter() - began < 1


def test_a_book_pasted_by_mistake_is_tried_for_forms_only_so_often(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """In kana that takes long, and a server busy with one paste answers nobody else."""
    monkeypatch.setattr(wordlist, "MOST_FORMS_IN_KANA", 1)
    found = read("たべます\nかいます\n食べます\n買います")
    assert [line.words[0] for line in found.found] == ["食べる", "回増", "買う"]
