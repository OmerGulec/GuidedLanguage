"""A word is typed into its sentence before it is away for long (013)."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime, timedelta

import pytest

from core.candidates import Authored, Ranking, ranking
from core.card_state import CardState
from core.cards import Card
from core.days import study_day
from core.events import Event, LookedUp, Retracted, Reviewed
from core.pack import Column
from core.plan import Situation, plan
from core.settings import Settings
from core.state import State, advance, derive, due_on
from tests.history import TOKYO, at, event
from tests.packs import everywhere, pack_of

WORDS = [f"w:{n}" for n in range(1, 6)]
WORD, OTHER = WORDS[0], WORDS[1]
# The first word is the most common, the last the least.
PACK = pack_of(*((Column(word, "字"),) for n, word in enumerate(WORDS) for _ in range(9 - n)))
GAPS = frozenset(WORDS)
RANKING = ranking(PACK, TOKYO, everywhere(PACK), Authored(gaps=dict.fromkeys(WORDS, "p0")))
UNTYPED = timedelta(days=TOKYO.untyped_interval_days)
YEAR = timedelta(days=TOKYO.longest_interval_days)
DAY = timedelta(days=1)


def read_card(word: str) -> str:
    return Card((word,), "字", "recognize").id


def typing(word: str) -> str:
    return Card((word,), None, "cloze").id


def read(when: datetime, word: str = WORD, passed: bool = True) -> Event:
    return event(when, Reviewed(read_card(word), passed, "choice"))


def typed(when: datetime, word: str = WORD, passed: bool = True) -> Event:
    return event(when, Reviewed(typing(word), passed, "typed", "よい"))


def held(history: Sequence[Event], word: str = WORD, settings: Settings = TOKYO) -> CardState:
    return derive(history, settings, GAPS).cards[read_card(word)]


def interval(card: CardState) -> timedelta:
    return card.due - card.asked


def reviews(
    history: Sequence[Event],
    when: datetime,
    settings: Settings = TOKYO,
    order: Ranking = RANKING,
) -> tuple[str, ...]:
    state = derive(history, settings, order.gaps.keys())
    return plan(
        state, PACK, order, "reader", Situation(), settings, when, state, order.gaps
    ).reviews


def read_until_away_for_long(word: str = WORD) -> list[Event]:
    """A word read right whenever it came, up to the first time its memory outlasts two months."""
    history = [read(at(1, 9), word)]
    while held(history, word).memory.due - held(history, word).asked <= UNTYPED:
        history.append(read(held(history, word).due, word))
    return history


def typed_and_read(history: Sequence[Event], passed: bool = True) -> list[Event]:
    """What the end of a long interval asks: the word typed, and read once it has rested."""
    ends = held(history).due
    rested = ends + timedelta(days=TOKYO.spacing_days)
    return [*history, typed(ends, passed=passed), read(rested)]


LONG = read_until_away_for_long()
ENDS = held(LONG).due


def test_a_word_never_typed_is_away_two_months_at_most() -> None:
    assert interval(held(LONG)) == UNTYPED
    assert held(LONG).memory.due - held(LONG).asked > UNTYPED

    # Its memory lasts longer each time it is read, and the limit stays.
    longer = [*LONG, read(held(LONG).memory.due)]
    assert interval(held(longer)) == UNTYPED


def test_a_word_typed_and_then_read_right_is_away_for_as_long_as_its_memory_lasts() -> None:
    earned = held(typed_and_read(LONG))
    assert UNTYPED < interval(earned) == earned.memory.due - earned.asked


def test_no_word_is_away_for_more_than_a_year() -> None:
    history = LONG
    for _ in range(4):
        history = typed_and_read(history)
    assert interval(held(history)) == YEAR < held(history).memory.due - held(history).asked


def test_a_word_without_a_sentence_has_only_the_years_limit() -> None:
    history = [read(at(1, 9))]
    for _ in range(9):
        history.append(read(derive(history, TOKYO).cards[read_card(WORD)].due))
    intervals = [interval(derive(history[:n], TOKYO).cards[read_card(WORD)]) for n in range(1, 10)]
    assert any(UNTYPED < away < YEAR for away in intervals)
    assert max(intervals) == YEAR


def test_a_word_that_could_not_be_typed_fails_nothing_and_comes_back_within_two_months() -> None:
    missed = [*LONG, typed(ENDS, passed=False)]
    assert held(missed) == held(LONG)
    assert derive(missed, TOKYO, GAPS).answers == derive(LONG, TOKYO, GAPS).answers

    read_after = typed_and_read(LONG, passed=False)
    assert held(read_after).lapses == 0
    assert interval(held(read_after)) == UNTYPED
    assert reviews(read_after, held(read_after).due) == (typing(WORD),)


def test_a_word_typed_right_and_then_misread_earns_its_interval_anew() -> None:
    misread_at = ENDS + timedelta(days=TOKYO.spacing_days)
    history = [*LONG, typed(ENDS), read(misread_at, passed=False)]
    # Asked before its memory ran out, so that it had no longer to be forgotten in.
    assert held(history).lapses == 1
    while interval(held(history)) < UNTYPED:
        history.append(read(held(history).due))
    assert interval(held(history)) == UNTYPED


def test_only_the_reading_of_a_word_is_held_to_the_limits() -> None:
    gap = Card((WORD,), None, "gap").id
    history = [event(at(1, 9), Reviewed(gap, True, "choice"))]
    for _ in range(9):
        due = derive(history, TOKYO, GAPS).cards[gap].due
        history.append(event(due, Reviewed(gap, True, "choice")))
    assert interval(derive(history, TOKYO, GAPS).cards[gap]) > YEAR


def test_every_long_interval_ends_with_the_word_typed_and_read_again() -> None:
    history = typed_and_read(LONG)
    again = held(history).due
    assert reviews(history, again) == (typing(WORD),)

    # Read without being typed again, it is held to two months once more.
    assert interval(held([*history, read(again)])) == UNTYPED


def test_a_date_set_before_the_limits_stays_and_the_next_answer_is_held_to_them() -> None:
    before = [replace(e, limits_intervals=False) for e in LONG]
    imported = [
        event(e.at, replace(e.payload, method="import"))
        for e in LONG
        if isinstance(e.payload, Reviewed)
    ]
    for history in (before, imported):
        kept = held(history)
        assert UNTYPED < interval(kept) == kept.memory.due - kept.asked
        assert interval(held([*history, read(kept.due)])) == UNTYPED


def test_the_word_is_typed_first_and_read_once_it_has_rested() -> None:
    assert reviews(LONG, ENDS - DAY) == ()
    assert reviews(LONG, ENDS) == (typing(WORD),)
    # It waits as any review does.
    assert reviews(LONG, ENDS + 9 * DAY) == (typing(WORD),)

    after = [*LONG, typed(ENDS)]
    asked = [reviews(after, ENDS + n * DAY) for n in range(TOKYO.spacing_days + 1)]
    assert asked == [()] * TOKYO.spacing_days + [(read_card(WORD),)]


def test_a_word_just_asked_from_its_meaning_rests_before_it_is_typed() -> None:
    gap = Card((WORD,), None, "gap").id
    history = [*LONG, event(ENDS - DAY, Reviewed(gap, True, "choice"))]
    asked = [reviews(history, ENDS + n * DAY) for n in range(TOKYO.spacing_days)]
    assert asked == [()] * (TOKYO.spacing_days - 1) + [(typing(WORD),)]


def test_the_sentence_typed_into_is_one_the_word_has_shown() -> None:
    answer = Reviewed(typing(WORD), True, "typed", "よい", passage="p3")
    assert derive([*LONG, event(ENDS, answer)], TOKYO, GAPS).shown[WORD] == ("p3",)


def test_an_answer_taken_back_leaves_the_word_to_be_typed() -> None:
    answered = typed(ENDS)
    history = [*LONG, answered, event(ENDS, Retracted(answered.id))]
    assert reviews(history, ENDS) == (typing(WORD),)


def test_a_word_after_a_short_interval_or_without_a_sentence_is_only_read() -> None:
    short = [read(at(1, 9)), read(at(2, 9))]
    assert reviews(short, held(short).due) == (read_card(WORD),)

    none = ranking(PACK, TOKYO, everywhere(PACK))
    due = derive(LONG, TOKYO).cards[read_card(WORD)].due
    assert reviews(LONG, due, order=none) == (read_card(WORD),)


def test_a_word_looked_up_is_read_the_next_day_without_being_typed() -> None:
    looked_up = event(ENDS, LookedUp(WORD, "p0", "字", "字"))
    assert reviews([*LONG, looked_up], ENDS + DAY) == (read_card(WORD),)


def test_a_word_nobody_has_typed_is_read_two_weeks_after_its_memory_wanted_it() -> None:
    last = held(LONG).memory.due + timedelta(days=TOKYO.typing_wait_days)
    assert reviews(LONG, last) == (typing(WORD),)
    assert reviews(LONG, last + DAY) == (read_card(WORD),)


@pytest.fixture(scope="module")
def all_waiting() -> list[Event]:
    return [e for word in reversed(WORDS) for e in read_until_away_for_long(word)]


def test_a_day_types_so_many_words_the_most_common_first(all_waiting: list[Event]) -> None:
    settings = replace(TOKYO, typed_per_day=2)
    first, second, third, *_ = map(typing, WORDS)
    assert reviews(all_waiting, ENDS, settings) == (first, second)
    assert reviews([*all_waiting, typed(ENDS)], ENDS, settings) == (second,)

    done = [*all_waiting, typed(ENDS), typed(ENDS, OTHER, passed=False)]
    assert reviews(done, ENDS, settings) == ()
    assert reviews(done, ENDS + DAY, settings)[0] == third


def test_typing_counts_toward_the_days_reviews(all_waiting: list[Event]) -> None:
    settings = replace(TOKYO, review_cap=2)
    assert len(reviews(all_waiting, ENDS, settings)) == 2
    assert len(reviews([*all_waiting, typed(ENDS)], ENDS, settings)) == 1


def test_waiting_words_count_as_due_only_as_far_as_a_day_types_them(
    all_waiting: list[Event],
) -> None:
    """What is due past a number halves the day's reading."""

    def due(typed_per_day: int) -> int:
        settings = replace(TOKYO, typed_per_day=typed_per_day)
        state: State = derive(all_waiting, settings, GAPS)
        return sum(due_on(study_day(ENDS, settings), state, GAPS, settings).values())

    assert (due(2), due(30)) == (2, len(WORDS))


def test_a_word_due_in_two_spellings_is_typed_once() -> None:
    kana = Card((WORD,), None, "recognize").id
    in_kana = [
        event(e.at, replace(e.payload, card=kana)) for e in LONG if isinstance(e.payload, Reviewed)
    ]
    both = [*LONG, *in_kana]
    assert reviews(both, ENDS) == (typing(WORD),)
    after = ENDS + timedelta(days=TOKYO.spacing_days)
    assert set(reviews([*both, typed(ENDS)], after)) == {kana, read_card(WORD)}


def test_typing_in_another_app_is_a_card_of_its_own_and_types_no_word_here() -> None:
    imported = event(ENDS, Reviewed(typing(WORD), True, "import"))
    state = derive([*LONG, imported], TOKYO, GAPS)
    assert not state.typed
    assert typing(WORD) in state.cards


def test_a_history_read_in_two_parts_says_the_same_as_in_one() -> None:
    history = typed_and_read(typed_and_read(LONG))
    for cut in (len(LONG), len(LONG) + 1):
        begun = derive(history[:cut], TOKYO, GAPS)
        assert advance(begun, history[cut:], TOKYO, GAPS) == derive(history, TOKYO, GAPS)
