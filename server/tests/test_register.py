import pytest

from langs.ja.analyser import Analyser
from langs.ja.register import politeness, register


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser()


def test_a_line_is_polite_where_any_clause_ends_politely_and_says_nothing_without_a_predicate(
    analyser: Analyser,
) -> None:
    def read(lines: list[str]) -> list[str | None]:
        return [politeness(analyser.tokens(line)) for line in lines]

    assert read(["父が頑張っていました", "嘘でしょ、まじ", "行かれるんですか"]) == ["polite"] * 3
    assert read(["通った通った", "まじで", "いいなぁー"]) == ["plain"] * 3
    assert read(["パジャマ", "うわーーー", "はい"]) == [None] * 3


def test_a_text_is_polite_or_casual_when_two_thirds_of_its_lines_that_say_something_are() -> None:
    assert register(["polite", "polite", "plain", None, None]) == "polite"
    assert register(["plain", "plain", "polite", None]) == "casual"
    assert register(["polite", "plain", None, None]) == "mixed"
    assert register([None, None]) is None
