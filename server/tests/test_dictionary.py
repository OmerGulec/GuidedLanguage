from pathlib import Path

import pytest

from langs.ja.dictionary import Meaning, read_jmdict, read_meanings, with_meanings

FIXTURES = Path(__file__).parent / "fixtures"


def test_every_sense_is_kept_in_order_and_the_first_is_the_main_meaning() -> None:
    drink = next(e for e in read_jmdict(FIXTURES / "jmdict.xml") if e.id == 1169870)

    assert len(drink.senses) == 7
    assert drink.senses[:2] == (
        ("to drink", "to swallow", "to take (medicine)"),
        ("to smoke (tobacco)",),
    )
    assert drink.glosses == drink.senses[0]


def test_a_word_does_what_its_main_sense_does() -> None:
    roles = {e.id: e.role for e in read_jmdict(FIXTURES / "jmdict.xml")}

    assert roles[1169870] == "action"  # 飲む
    assert roles[1157170] == "action"  # する
    # A noun that takes する names the thing done.
    assert roles[1443840] == "thing"  # 電話
    assert roles[1343460] == "describing"  # 暑い
    # A noun used as an adverb stays a thing when JMdict lists it as a noun first.
    assert roles[1579110] == "thing"  # 今日
    # もう is an adverb before it is an interjection.
    assert roles[1012480] == "describing"
    assert roles[1311110] == "thing"  # 私
    assert roles[2216120] == "other"  # これ, the interjection


def test_an_authored_main_meaning_comes_first_and_the_senses_it_leaves_follow() -> None:
    entries = list(read_jmdict(FIXTURES / "jmdict.xml"))
    drink = next(e for e in entries if e.id == 1169870)
    word = drink.spellings[0]
    changed = with_meanings(entries, {drink.id: Meaning(word, ("to drink", "to smoke"), (2, 1))})
    senses = next(e for e in changed if e.id == drink.id).senses
    assert senses == (("to drink", "to smoke"), *drink.senses[2:])


def test_a_main_meaning_must_name_its_word_and_senses_it_has() -> None:
    entries = list(read_jmdict(FIXTURES / "jmdict.xml"))
    drink = next(e for e in entries if e.id == 1169870)
    with pytest.raises(ValueError, match="is not"):
        with_meanings(entries, {drink.id: Meaning("食べる", ("to eat",), (1,))})
    with pytest.raises(ValueError, match="senses"):
        with_meanings(entries, {drink.id: Meaning(drink.spellings[0], ("to drink",), (99,))})
    with pytest.raises(ValueError, match="no such entries"):
        with_meanings(entries, {0: Meaning("無", ("nothing",), (1,))})


def test_no_word_has_two_main_meanings() -> None:
    path = Path(__file__).parents[2] / "content" / "ja" / "meanings.tsv"
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line[:1].isdigit()]
    assert len(read_meanings(path)) == len(lines)
