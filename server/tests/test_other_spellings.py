"""Words known in one spelling and met in another (004, 009, 013)."""

from collections.abc import Sequence
from dataclasses import replace

import pytest

from api.first_tries import read_at_first_sight
from core.candidates import Authored, OtherSpelling, Ranking, ranking
from core.cards import Card
from core.events import Event, Introduced, LookedUp, Marked, Missed, Reviewed
from core.pack import Column, Pack
from core.passages import card_passages
from core.plan import Plan, Situation, plan
from core.settings import Settings
from core.state import State, derive
from core.unknowns import unknowns
from core.values import values
from tests.history import TOKYO, at, event
from tests.packs import everywhere, pack_of
from tests.test_values import wide

WORDS = tuple(f"w:{n}" for n in range(6))
WORD, *_ = WORDS
KANJI, RARE = "分かる", "解る"
IN_KANA, IN_KANJI = Card((WORD,), None, "recognize"), Card((WORD,), KANJI, "recognize")
READ_IN_KANJI = Card((WORD,), KANJI, "spelling")
# The commonest words come first: each is in one passage more than the next, always in kana.
PACK = pack_of(*((Column(word, None),) for n, word in enumerate(WORDS) for _ in range(9 - n)))
BY_DAY_40 = (1, 2, 5, 15, 39)


def spelled(*words: str, first: bool = False) -> list[OtherSpelling]:
    return [OtherSpelling(word, KANJI, first) for word in words]


def ranked(others: Sequence[OtherSpelling], pack: Pack = PACK) -> Ranking:
    return ranking(pack, TOKYO, everywhere(pack), Authored(other_spellings=others))


def answer(card: Card, day: int, passed: bool = True, hour: int = 9) -> Event:
    return event(at(day, hour), Reviewed(card.id, passed, method="choice"))


def learned(
    word: str = WORD, days: Sequence[int] = BY_DAY_40, spelling: str | None = None
) -> list[Event]:
    card = Card((word,), spelling, "recognize")
    return [event(at(1, 8), Introduced(word, "new")), *(answer(card, day) for day in days)]


def looked_up(spelling: str | None, day: int = 40) -> Event:
    return event(at(day, 10), LookedUp(WORD, "p0", "", "", spelling))


def missed(spelling: str | None, day: int = 40) -> Event:
    return event(at(day, 10), Missed(WORD, "p0", "", "", spelling))


def planned(
    history: Sequence[Event], order: Ranking, day: int = 43, settings: Settings = TOKYO
) -> Plan:
    state = derive(history, settings)
    return plan(state, PACK, order, "reader", Situation(), settings, at(day, 12), state, order.gaps)


def spellings_in(new: Sequence[str]) -> list[str]:
    cards = [Card.parse(card) for card in new]
    return [card.items[0] for card in cards if card.rung == "spelling"]


def due_on_the_next_day(state: State) -> set[str]:
    return {subject for subject, day in state.made_due.items() if day == at(41, 9).date()}


def test_a_look_up_brings_only_the_spelling_it_was_of() -> None:
    both = [*learned(), answer(READ_IN_KANJI, 20)]
    assert due_on_the_next_day(derive([*both, looked_up(KANJI)], TOKYO)) == {f"{WORD}@{KANJI}"}
    assert due_on_the_next_day(derive([*both, looked_up(None)], TOKYO)) == {WORD}
    assert due_on_the_next_day(derive([*both, looked_up(RARE)], TOKYO)) == set()


def test_a_word_looked_up_in_kana_is_brought_in_the_spelling_it_is_known_in() -> None:
    history = [*learned(spelling=KANJI), looked_up(None)]
    assert due_on_the_next_day(derive(history, TOKYO)) == {f"{WORD}@{KANJI}"}


@pytest.mark.parametrize("spelling", [KANJI, RARE])
def test_a_miss_in_a_spelling_never_asked_begins_its_card_and_leaves_the_word(
    spelling: str,
) -> None:
    before, after = derive(learned(), TOKYO), derive([*learned(), missed(spelling)], TOKYO)
    begun = after.cards[Card((WORD,), spelling, "spelling").id]

    assert not begun.passed
    assert after.cards[IN_KANA.id] == before.cards[IN_KANA.id]
    assert after.answers == before.answers


def test_a_miss_in_the_words_own_spelling_is_the_words() -> None:
    state = derive([*learned(), answer(READ_IN_KANJI, 20), missed(None)], TOKYO)
    assert not state.cards[IN_KANA.id].passed
    assert state.cards[READ_IN_KANJI.id].passed
    assert state.answers[WORD].passed[-1] is False


def test_failing_another_spelling_until_its_page_comes_again_asks_that_spelling_again() -> None:
    settings = replace(TOKYO, lapses_before_suspension=1)
    lapse = [answer(READ_IN_KANJI, day) for day in (1, 2)] + [answer(READ_IN_KANJI, 3, False)]
    suspended = derive([*learned(), *lapse], settings)
    assert suspended.cards[READ_IN_KANJI.id].suspended
    assert suspended.answers == derive(learned(), settings).answers

    again = derive([*learned(), *lapse, event(at(41, 9), Introduced(WORD, "reteach"))], settings)
    assert again.made_due == {READ_IN_KANJI.subject: at(41, 9).date()}


def test_a_word_not_met_begins_with_its_other_spelling_where_it_was_given_to() -> None:
    assert planned([], ranked(spelled(WORD, first=True))).new[0] == IN_KANJI.id
    assert planned([], ranked(spelled(WORD))).new[0] == IN_KANA.id


def test_a_word_met_in_kana_is_asked_its_other_spelling_even_one_new_words_begin_with() -> None:
    for first in (True, False):
        assert planned(learned(), ranked(spelled(WORD, first=first))).new[0] == READ_IN_KANJI.id


def test_a_word_begun_in_its_other_spelling_is_not_asked_it_twice() -> None:
    order = ranked(spelled(WORD, first=True))
    assert spellings_in(planned(learned(spelling=KANJI), order).new) == []
    assert spellings_in(planned([*learned(), answer(READ_IN_KANJI, 20)], order).new) == []


def test_another_spelling_waits_until_its_word_is_well_known_and_was_not_asked_lately() -> None:
    order = ranked(spelled(WORD))
    asked_twice = learned(days=(1, 2))
    held = derive(asked_twice, TOKYO).cards[IN_KANA.id]
    assert held.graduated and held.memory.stability < TOKYO.well_known_days
    assert spellings_in(planned(asked_twice, order, day=3 + TOKYO.spacing_days).new) == []

    lately = learned(days=(*BY_DAY_40, 85))
    assert spellings_in(planned(lately, order, day=86).new) == []
    assert spellings_in(planned(lately, order, day=85 + TOKYO.spacing_days).new) == [WORD]

    forgotten = [*lately, answer(IN_KANA, 85, passed=False, hour=10)]
    assert spellings_in(planned(forgotten, order, day=85 + TOKYO.spacing_days).new) == []


def test_other_spellings_come_in_their_order_a_few_a_day_within_the_new_budget() -> None:
    history = [e for word in WORDS for e in learned(word)]
    order = ranked(spelled(*reversed(WORDS)))

    def new(settings: Settings = TOKYO, after: Sequence[Event] = ()) -> list[str]:
        return spellings_in(planned([*history, *after], order, 43, settings).new)

    fifth, sixth = WORDS[4], WORDS[5]
    assert new() == [sixth, fifth]
    begun = [answer(Card((sixth,), KANJI, "spelling"), 43)]
    assert new(after=begun) == [fifth]
    assert new(replace(TOKYO, new_budget=2)) == [sixth]
    assert new(replace(TOKYO, new_budget=0)) == []


def test_another_spelling_takes_a_place_among_the_days_new_items() -> None:
    order, small = ranked(spelled(WORD)), replace(TOKYO, new_budget=3)
    assert len(planned(learned(), ranked([]), settings=small).new) == 3
    assert len(planned(learned(), order, settings=small).new) == 3
    begun = [*learned(), answer(READ_IN_KANJI, 43)]
    assert len(planned(begun, order, settings=small).new) == 2


def test_an_ignored_word_is_not_asked_its_other_spelling() -> None:
    ignored = event(at(40, 9), Marked(WORD, "ignored", "hand"))
    assert spellings_in(planned([*learned(), ignored], ranked(spelled(WORD))).new) == []


def test_a_word_in_latin_letters_is_never_taught() -> None:
    youtube = Column("w:YouTube", "YouTube")
    pack = replace(pack_of((youtube,), (Column(WORD, None),)), latin=frozenset({youtube}))
    assert ranked([], pack).teachable == {WORD}


def test_a_card_shows_its_spelling_while_it_has_a_sentence_not_shown_then_the_word_in_kana() -> (
    None
):
    kana, kanji = Column(WORD, None), Column(WORD, KANJI)
    pack = pack_of((kana,), (kanji,))
    pack = replace(pack, passage_words=pack.passage_words + 1)
    index = {column: n for n, column in enumerate(pack.columns)}

    def shown(card: Card, history: Sequence[Event]) -> str | None:
        state = derive(history, TOKYO)
        held = values(state, pack, {}, TOKYO, at(2, 9), "reading").counted
        unknowns(held, pack)
        found = card_passages([card.id], state, held, pack, index, everywhere(pack))
        return found[card.id]

    seen = event(at(1, 9), Reviewed(READ_IN_KANJI.id, True, "choice", passage="p1"))
    for card in (IN_KANJI, READ_IN_KANJI):
        assert shown(card, []) == "p1"
        assert shown(card, [seen]) == "p0"
    assert shown(IN_KANA, []) == "p0"
    assert shown(Card((WORD,), RARE, "recognize"), []) == "p0"


def test_another_spelling_missed_at_first_comes_again_the_same_day() -> None:
    failed = event(at(43, 12), Reviewed(READ_IN_KANJI.id, passed=False, method="choice"))
    assert planned([*learned(), failed], ranked(spelled(WORD))).later == (READ_IN_KANJI.id,)


def test_a_spelling_counts_as_read_at_first_sight_by_its_first_answer_alone() -> None:
    other = Card(("w:1",), KANJI, "spelling")
    asked = [answer(READ_IN_KANJI, 20), answer(READ_IN_KANJI, 21, passed=False)]
    met_and_missed = [missed(RARE), answer(Card((WORD,), RARE, "spelling"), 41)]
    history = [*learned(), *asked, answer(other, 22, passed=False), *met_and_missed]
    assert read_at_first_sight(history) == [True, False]


def test_a_miss_from_before_spellings_were_told_fails_the_word_however_it_is_asked() -> None:
    both = [*learned(), *learned(spelling=KANJI)]
    untold = event(at(40, 10), Missed(WORD, "p0", "", ""))
    cards = derive([*both, untold], TOKYO).cards
    assert not cards[IN_KANA.id].passed and not cards[IN_KANJI.id].passed


def marked(spelling: str | None) -> Event:
    return event(at(1, 9), Marked(WORD, "known", "hand", spelling))


@pytest.mark.parametrize("spelling", [None, KANJI])
def test_i_know_this_holds_for_the_spelling_it_was_said_of_and_asks_that(
    spelling: str | None,
) -> None:
    pack = pack_of(*[(Column(WORD, KANJI),)] * 3, (Column(WORD, None),), (Column(WORD, RARE),))
    state = derive([marked(spelling)], TOKYO)
    usual = {WORD: RARE}
    held = values(state, pack, usual, TOKYO, at(2, 9), "reading").unaided
    known = {c.spelling for c, v in zip(pack.columns, held.tolist(), strict=True) if v > 0}
    assert known == {None, spelling}

    order = ranked(spelled(WORD, first=True), pack)
    asked = plan(
        state, pack, order, "reader", Situation(), TOKYO, at(25, 12), state, order.gaps
    ).reviews
    assert asked == (Card((WORD,), spelling, "recognize").id,)


def test_a_marked_word_stopped_at_in_another_spelling_is_left_alone() -> None:
    known = [marked(KANJI)]
    assert due_on_the_next_day(derive([*known, looked_up(KANJI)], TOKYO)) == {WORD}
    assert due_on_the_next_day(derive([*known, looked_up(RARE)], TOKYO)) == set()

    missed_once = derive([*known, missed(RARE)], TOKYO)
    assert due_on_the_next_day(missed_once) == set()
    assert list(missed_once.cards) == [Card((WORD,), RARE, "spelling").id]


def test_a_word_an_import_brought_and_never_asked_is_asked_as_texts_mostly_write_it() -> None:
    brought = event(at(1, 8), Introduced(WORD, "import"))
    assert planned([brought], ranked(spelled(WORD, first=True))).new[0] == IN_KANA.id


def test_a_word_in_latin_letters_too_is_taught_in_its_other_spelling() -> None:
    disc, latin = "w:disc", Column("w:disc", wide("CD"))
    pack = pack_of(*[(latin,)] * 3, (Column(disc, None),))
    pack = replace(pack, latin=frozenset({latin}))
    order = ranked([], pack)
    assert disc in order.teachable and order.spellings[disc] is None
