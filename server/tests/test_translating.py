import pytest

from pipeline.chats import MULTI_PARTY, REAL_PERSONA, Chat, Message
from pipeline.translating import (
    Correction,
    batches,
    corrected,
    kept_text,
    problems,
    read_corrections,
    read_english,
)

FAMILY = Chat(
    "mpc-B1",
    MULTI_PARTY,
    1,
    (
        Message("えのき", "@てばさき 寒いね"),
        Message("てばさき", "えのきさんは"),
        Message("えのき", "寒い"),
    ),
    None,
    ("えのき", "てばさき"),
)
GOOD = (
    "## mpc-B1\n"
    "0\tえのき\t@てばさき Cold, isn't it?\n"
    "1\tてばさき\tHow about you, えのきさん?\n"
    "2\tえのき\tI'm cold.\n"
)


def found(english: str) -> list[str]:
    return problems([FAMILY], read_english(english))


def test_english_that_follows_its_chat_has_no_problems() -> None:
    assert found(GOOD) == []


def test_a_line_left_out_is_seen_even_when_another_is_split_to_make_up_the_count() -> None:
    slipped = "## mpc-B1\n0\tえのき\t@てばさき Cold,\n1\tえのき\tisn't it?\n2\tえのき\tI'm cold.\n"
    assert found(slipped) == ["mpc-B1 1: out of step or empty"]


def test_a_username_is_kept_as_written_and_its_short_form_may_be() -> None:
    assert len(found(GOOD.replace("@てばさき", "@Tebasaki"))) == 1
    assert len(found(GOOD.replace("えのきさん", "Enoki-san"))) == 1
    assert found(GOOD.replace("I'm cold.", "I'm cold, てばさん.")) == []


def test_japanese_that_is_no_username_is_a_problem() -> None:
    assert len(found(GOOD.replace("I'm cold.", "寒い."))) == 1


def test_corrections_replace_lines_and_one_that_spoils_a_username_is_refused() -> None:
    given = {"mpc-B1": {0: "@てばさき Cold.", 1: "And えのきさん?", 2: "Cold."}}
    better = Correction("mpc-B1", 2, "I'm cold.")
    spoiled = Correction("mpc-B1", 0, "@Tebasaki It's cold, isn't it?")
    missing = Correction("mpc-B1", 9, "Hello.")

    english, refused = corrected([FAMILY], given, [better, spoiled, missing])

    assert kept_text([FAMILY], english).splitlines() == [
        "## mpc-B1",
        "0\t@てばさき Cold.",
        "1\tAnd えのきさん?",
        "2\tI'm cold.",
    ]
    assert len(refused) == 2


def test_a_review_cut_short_is_not_taken_for_a_clean_one() -> None:
    finding = "mpc-B1\t2\tmeaning\terror\tI'm cold.\tleft out who"
    assert read_corrections(f"{finding}\nchecked\t3") == [Correction("mpc-B1", 2, "I'm cold.")]
    with pytest.raises(ValueError, match="not finished"):
        read_corrections(finding)


def test_batches_keep_their_order_and_a_long_chat_is_never_cut() -> None:
    chats = [
        Chat(f"rpc-{n}", REAL_PERSONA, n, (Message("A", "あ" * size),), None)
        for n, size in enumerate((40, 50, 30, 200, 10))
    ]
    names = [[chat.name for chat in batch] for batch in batches(chats, 100)]
    assert names == [["rpc-0", "rpc-1"], ["rpc-2"], ["rpc-3"], ["rpc-4"]]
