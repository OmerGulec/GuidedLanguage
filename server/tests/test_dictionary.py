from pathlib import Path

from langs.ja.dictionary import read_jmdict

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
