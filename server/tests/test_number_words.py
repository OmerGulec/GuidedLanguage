from collections.abc import Callable
from pathlib import Path

import pytest

from langs.ja.analyser import Analyser, Lexicon, Link
from langs.ja.counters import read_counters
from langs.ja.dictionary import Entry
from langs.ja.number_words import read_number_words, words_with_numbers
from store.paths import CONTENT

type Links = Callable[[str], list[tuple[str, Link]]]


def counted(id: int, spellings: tuple[str, ...], reading: str) -> Entry:
    return Entry(id, spellings, (reading,), ((reading,),), frozenset({"n"}), True, "thing")


WORDS = [
    counted(1, ("一つ", "１つ"), "ひとつ"),
    counted(2, ("一日",), "ついたち"),
    counted(3, ("一日",), "いちにち"),
    counted(4, ("一日中",), "いちにちじゅう"),
    counted(5, ("三日", "３日"), "みっか"),
    counted(6, ("四日",), "よっか"),
    counted(7, ("一月", "ひと月"), "ひとつき"),
]


NUMBER_WORDS = {(e.spellings[0], e.readings[0]): e for e in WORDS}


@pytest.fixture(scope="module")
def links() -> Links:
    """Each number of a text that is a word, as it stands there, and the word it is."""
    analyser, lexicon = Analyser(), Lexicon(WORDS, {})
    counters = read_counters(CONTENT / "counters.tsv")

    def links(text: str) -> list[tuple[str, Link]]:
        words = words_with_numbers(analyser.tokens(text), lexicon, counters, NUMBER_WORDS)
        return [(t.surface, lexicon.link(t, e)) for t, e in words if e is not None]

    return links


@pytest.mark.parametrize(
    ("text", "written", "spelling"),
    [
        ("一つください。", "一つ", "一つ"),
        ("１つください。", "１つ", "一つ"),
        ("ひとつください。", "ひとつ", "ひとつ"),
        ("あと3日ある。", "3日", "三日"),
        ("ひと月かかる。", "ひと月", "ひと月"),
    ],
)
def test_a_number_read_in_a_way_of_its_own_is_a_word_however_it_is_written(
    links: Links, text: str, written: str, spelling: str
) -> None:
    assert [(found, link.spelling) for found, link in links(text)] == [(written, spelling)]


@pytest.mark.parametrize(
    ("text", "word"),
    [("五月一日に会う。", "w:2"), ("一日かかる。", "w:3"), ("一日中寝る。", "w:4")],
)
def test_a_number_is_the_word_it_is_read_as(links: Links, text: str, word: str) -> None:
    assert [link.item for _, link in links(text)] == [word]


@pytest.mark.parametrize("text", ["二、三日かかる。", "二十三日に会う。"])
def test_part_of_a_longer_number_is_no_word(links: Links, text: str) -> None:
    assert links(text) == []


def test_a_number_word_must_be_its_entrys(tmp_path: Path) -> None:
    path = tmp_path / "number-words.tsv"
    path.write_text("5\t三日\tさんにち\n", encoding="utf-8")
    with pytest.raises(ValueError, match="is not its entry's"):
        read_number_words(path, {e.id: e for e in WORDS})
