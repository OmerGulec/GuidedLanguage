"""English and Latin letters in the Dictionary's search."""

from api.search import Hits, Search
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar
from langs.ja.lookup import Lookup
from tests.test_lookup import word

MEANINGS = {
    "それ": "that, it",
    "食堂": "eatery",
    "食べ物": "food, something to eat",
    "食べる": "to eat (a meal)",
    "暸さ": "heat",
    "什": "the ten, to be eaten",
    "それで": "and then",
}
SEARCH = Search(
    Lookup([word(id, id) for id in MEANINGS], len(MEANINGS), {}, Analyser(), Grammar([])),
    MEANINGS | {"te.and": "and (complete list)"},
)


def test_a_whole_meaning_comes_first_then_the_word_in_one_then_the_start_of_one() -> None:
    assert SEARCH.find("eat") == Hits(["食べる"], [], ["食べ物", "食堂", "什"])
    assert SEARCH.find("to eat") == SEARCH.find(" Eat ") == SEARCH.find("eat")
    assert SEARCH.find("and") == Hits(["te.and"], [], ["それで"])
    assert SEARCH.find("meal").within == ["食べる"]


def test_latin_letters_find_what_they_spell_after_what_means_them() -> None:
    assert SEARCH.find("sore").whole == ["それ"]
    assert SEARCH.find("it") == Hits(["それ"])


def test_one_letter_finds_only_what_is_exactly_it() -> None:
    assert SEARCH.find("e") == Hits()
