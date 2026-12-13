from collections.abc import Callable, Iterator

from api.accounts import new_password


def typed(*answers: str) -> Callable[[str], str]:
    """Answers each prompt with the next of `answers`."""
    remaining: Iterator[str] = iter(answers)
    return lambda _prompt: next(remaining)


def test_a_password_typed_twice_the_same_is_taken() -> None:
    assert new_password(typed("kana-kanji", "kana-kanji")) == "kana-kanji"


def test_a_slip_in_either_typing_makes_no_password() -> None:
    assert new_password(typed("kana-kanji", "kana-kanjj")) is None


def test_an_empty_password_is_refused_without_asking_again() -> None:
    assert new_password(typed("")) is None
