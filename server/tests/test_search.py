"""English and Latin letters in the Dictionary's search."""

from api.search import Hits, Search
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from langs.ja.lookup import Lookup
from store.paths import GRAMMAR_RULES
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
    assert SEARCH.find("eat") == Hits(["食べる"], within=["食べ物", "食堂", "什"])
    assert SEARCH.find("to eat") == SEARCH.find(" Eat ") == SEARCH.find("eat")
    assert SEARCH.find("and") == Hits(["te.and"], within=["それで"])
    assert SEARCH.find("meal").within == ["食べる"]


def test_latin_letters_find_what_they_spell_after_what_means_them() -> None:
    assert SEARCH.find("sore").whole == ["それ"]
    assert SEARCH.find("it") == Hits(["それ"])


def test_a_word_is_found_whatever_the_keyboard_makes_of_it() -> None:
    lookup = Lookup(
        [word("Ｔシャツ", "ティーシャツ"), word("東京", "とうきょう"), word("田", "た")],
        3,
        {},
        Analyser(),
        Grammar([]),
    )
    meanings = {"Ｔシャツ": "T-shirt", "東京": "a capital, café", "田": "don't-care field"}
    search = Search(lookup, meanings)
    assert search.find("Tシャツ").whole == search.find("Ｔシャツ").whole == ["Ｔシャツ"]
    assert search.find("toukyou").whole == search.find("Tōkyō").whole == ["東京"]
    assert search.find("cafe").whole == search.find("CAFÉ").whole == ["東京"]
    curly = "don\N{RIGHT SINGLE QUOTATION MARK}t"
    assert search.find(curly).within == search.find("don't").within == ["田"]
    # The second syllable is half typed.
    assert search.find("たb") == search.find("た")


def test_several_words_a_form_may_be_of_are_told_from_what_it_is_made_of() -> None:
    lookup = Lookup(
        [word("買う", "かう"), word("刈る", "かる"), word("勝手", "かって"), word("飲む", "のむ")],
        4,
        {"te.and": "V-て"},
        Analyser(),
        Grammar(read_rules(GRAMMAR_RULES)),
    )
    search = Search(lookup, {})
    assert search.find("かって") == Hits(["勝手"], ["買う", "刈る"], ["te.and", "te.cause"])
    # A word as it is written is not said to be a form of itself.
    assert search.find("飲む") == Hits(["飲む"])
    assert search.find("のんで") == Hits([], [], ["飲む", "te.and", "te.cause"])


def test_one_letter_finds_only_what_is_exactly_it() -> None:
    assert SEARCH.find("e") == Hits()
