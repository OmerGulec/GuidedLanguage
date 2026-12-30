import random
from dataclasses import replace
from datetime import datetime, timedelta

from core.events import (
    Chosen,
    Event,
    Introduced,
    LookedUp,
    Marked,
    Missed,
    Read,
    Retracted,
    Reviewed,
    Unchosen,
)
from core.memory import recall, review
from core.settings import Settings
from core.state import LAST_ANSWERS, Answers, Choice, State, derive, waiting
from core.values import value
from tests.history import TOKYO, at, event

CARD = "w:1606560@分かる/recognize"
GAP = "w:1606560/gap"
ITEM = "w:1606560"
SUBJECT = "w:1606560@分かる"


def passed(when: datetime) -> Event:
    return event(when, Reviewed(CARD, passed=True, method="self"))


def failed(when: datetime) -> Event:
    return event(when, Reviewed(CARD, passed=False, method="self"))


def due(events: list[Event], settings: Settings = TOKYO) -> datetime:
    return derive(events, settings).cards[CARD].memory.due


def test_replay_ignores_arrival_order_and_duplicates() -> None:
    events = [
        event(at(1, 9), Introduced(ITEM, "new")),
        passed(at(1, 9)),
        failed(at(1, 10)),
        passed(at(2, 9)),
        passed(at(5, 20)),
    ]
    expected = derive(events, TOKYO)
    rng = random.Random(0)
    for _ in range(50):
        arrived = events + rng.sample(events, 2)
        rng.shuffle(arrived)
        assert derive(arrived, TOKYO) == expected


def test_retracting_a_review_undoes_it() -> None:
    first, second = passed(at(1, 9)), failed(at(2, 9))
    undone = derive([first, second, event(at(2, 10), Retracted(second.id))], TOKYO)
    assert undone == derive([first], TOKYO)


def test_a_picked_answer_counts_as_one_the_learner_marked() -> None:
    first = passed(at(1, 9))
    picked = event(at(2, 9), Reviewed(CARD, passed=False, method="choice", answer="to divide"))
    assert derive([first, picked], TOKYO).cards == derive([first, failed(at(2, 9))], TOKYO).cards


def test_a_word_first_asked_from_its_meaning_goes_on_from_what_its_spelling_showed() -> None:
    read = [passed(at(1, 9)), passed(at(4, 9))]
    asked = event(at(8, 9), Reviewed(GAP, passed=True, method="choice"))
    held = derive([*read, asked], TOKYO).cards

    assert held[GAP].memory == derive([*read, passed(at(8, 9))], TOKYO).cards[CARD].memory
    assert not held[GAP].graduated


def test_an_answer_from_the_spelling_counts_for_the_gap_card_and_not_the_other_way_round() -> None:
    begun = [passed(at(1, 9)), passed(at(4, 9))]
    begun.append(event(at(8, 9), Reviewed(GAP, passed=True, method="choice")))
    before = derive(begun, TOKYO).cards

    for answered in (passed, failed):
        after = derive([*begun, answered(at(15, 9))], TOKYO).cards
        expected = review(before[GAP].memory, answered is passed, at(15, 9), TOKYO)
        assert after[GAP].memory == expected
        # What the card itself was asked stays as it was.
        assert replace(after[GAP], memory=before[GAP].memory) == before[GAP]

    from_meaning = event(at(15, 9), Reviewed(GAP, passed=False, method="choice"))
    assert derive([*begun, from_meaning], TOKYO).cards[CARD] == before[CARD]


def test_a_look_up_still_brings_the_spelling_card_after_the_word_is_asked_from_its_meaning() -> (
    None
):
    looked_up = event(at(4, 10), LookedUp(ITEM, "p0", "分かる", "分かる"))
    asked = event(at(5, 9), Reviewed(GAP, passed=True, method="choice"))
    history = [passed(at(1, 9)), passed(at(4, 9)), looked_up]

    assert SUBJECT in derive([*history, asked], TOKYO).made_due
    assert SUBJECT not in derive([*history, passed(at(5, 9))], TOKYO).made_due


def test_graduating_needs_a_pass_on_a_later_study_day() -> None:
    history = [passed(at(1, 9)), passed(at(1, 23))]
    assert not derive(history, TOKYO).cards[CARD].graduated

    history.append(passed(at(2, 3)))  # before the 04:00 start, still the first study day
    assert not derive(history, TOKYO).cards[CARD].graduated

    history.append(passed(at(2, 5)))
    assert derive(history, TOKYO).cards[CARD].graduated


def test_only_on_time_failures_of_graduated_cards_are_lapses() -> None:
    history = [passed(at(1, 9)), failed(at(1, 10)), passed(at(1, 11))]
    assert derive(history, TOKYO).cards[CARD].lapses == 0

    history.append(passed(at(2, 9)))
    history.append(failed(due(history)))
    assert derive(history, TOKYO).cards[CARD].lapses == 1

    history.append(passed(due(history)))
    history.append(failed(due(history) + timedelta(days=30)))
    assert derive(history, TOKYO).cards[CARD].lapses == 1


def test_repeated_lapses_suspend_until_the_item_is_retaught() -> None:
    settings = Settings(zone=TOKYO.zone, lapses_before_suspension=2)
    history = [passed(at(1, 9)), passed(at(2, 9))]
    for _ in range(2):
        history.append(failed(due(history, settings)))
        history.append(passed(due(history, settings)))
    assert derive(history, settings).cards[CARD].suspended

    reteach = event(due(history, settings), Introduced(ITEM, "reteach"))
    state: State = derive([*history, reteach], settings)
    assert not state.cards[CARD].suspended
    assert state.cards[CARD].lapses == 0
    assert SUBJECT in state.made_due


def test_value_is_zero_until_passed_one_while_on_schedule_then_recall_chance() -> None:
    assert value(None, at(1, 9), TOKYO) == 0.0

    card = derive([passed(at(1, 9))], TOKYO).cards[CARD]
    next_day = at(2, 9)
    assert (
        TOKYO.retention <= recall(card.memory, next_day, TOKYO) < value(card, next_day, TOKYO) == 1
    )

    much_later = at(60, 9)
    assert 0.0 < value(card, much_later, TOKYO) == recall(card.memory, much_later, TOKYO) < 0.9

    lapsed = derive([passed(at(1, 9)), failed(at(1, 10))], TOKYO).cards[CARD]
    assert value(lapsed, at(1, 11), TOKYO) == 0.0


def test_a_miss_fails_the_items_first_card_as_a_failed_review_would() -> None:
    history = [event(at(1, 9), Introduced(ITEM, "new")), passed(at(1, 9)), passed(at(2, 9))]
    missed = event(at(4, 9), Missed(ITEM, "p1", "分かる", "よく分かる。"))

    assert (
        derive([*history, missed], TOKYO).cards == derive([*history, failed(at(4, 9))], TOKYO).cards
    )


def test_a_sentence_read_in_one_text_leaves_the_other_texts_holding_it_unread() -> None:
    state = derive([event(at(1, 9), Read("hai", "reading", "rpc-1"))], TOKYO)

    assert set(state.texts_read["reading"]) == {"rpc-1"}


def test_lookup_makes_the_item_due_next_study_day_until_reviewed() -> None:
    lookup = event(at(3, 2), LookedUp(ITEM, "p1", "分かる", "よく分かる。"))
    assert derive([passed(at(1, 9)), lookup], TOKYO).made_due[SUBJECT] == at(3, 9).date()

    reviewed = derive([passed(at(1, 9)), lookup, passed(at(3, 9))], TOKYO)
    assert SUBJECT not in reviewed.made_due


def chose(item: str, when: datetime) -> Event:
    return event(when, Chosen(item))


def test_every_chosen_word_waits_but_one_already_met() -> None:
    words = [f"w:{n}" for n in range(30)]
    met = [
        event(at(1, 8), Introduced(words[0], "new")),
        event(at(1, 8), Marked(words[1], "known", "hand")),
    ]
    chosen = [chose(word, at(1, 9) + timedelta(minutes=n)) for n, word in enumerate(words)]
    assert waiting(derive([*met, *chosen], TOKYO)) == words[2:]

    begun = [passed_card(words[2], at(2, 9)), event(at(2, 9), Marked(words[3], "known", "hand"))]
    state = derive([*met, *chosen, *begun], TOKYO)
    assert waiting(state) == words[4:]
    assert set(state.chosen) == set(words[2:])


def test_what_is_told_of_a_chosen_word_later_keeps_its_place_and_its_day() -> None:
    sentence = "古い結界がある。"
    told = Chosen("w:1", None, "結界", sentence, meaning="barrier", source="A game")
    first = [chose("w:1", at(1, 9)), chose("w:2", at(1, 10))]
    state = derive([*first, event(at(2, 9), told)], TOKYO)
    assert waiting(state) == ["w:1", "w:2"]
    assert state.chosen["w:1"] == Choice(
        at(1, 9).date(), None, "結界", sentence, "barrier", "A game"
    )
    # Also once it is learned, since the list of words added lasts.
    learned = [*first, passed_card("w:1", at(2, 9)), event(at(3, 9), told)]
    assert derive(learned, TOKYO).chosen["w:1"].source == "A game"


def test_a_word_chosen_again_from_a_line_keeps_what_was_told_of_it() -> None:
    told = event(at(1, 9), Chosen("w:1", None, "結界", "古い結界がある。", source="A game"))
    again = event(at(1, 10), Chosen("w:1", "p7", "結界"))
    assert derive([told, again], TOKYO).chosen == derive([told], TOKYO).chosen


def test_a_chosen_word_can_be_taken_back_until_it_was_asked() -> None:
    chosen = [chose("w:1", at(1, 9)), event(at(2, 9), Introduced("w:1", "new"))]
    back = event(at(2, 10), Unchosen("w:1"))
    state = derive([*chosen, back], TOKYO)
    assert (state.chosen, state.introduced, state.taught) == ({}, {}, {})
    assert waiting(derive([*chosen, back, chose("w:1", at(2, 11))], TOKYO)) == ["w:1"]

    asked = derive([*chosen, passed_card("w:1", at(2, 9)), back], TOKYO)
    assert "w:1" in asked.chosen and "w:1" in asked.introduced
    # Nor does it touch a word that came by itself.
    by_itself = [event(at(1, 9), Introduced("w:1", "new")), back]
    assert "w:1" in derive(by_itself, TOKYO).introduced


def passed_card(item: str, when: datetime) -> Event:
    return event(when, Reviewed(f"{item}/recognize", passed=True, method="self"))


def test_an_items_last_ten_answers_are_kept_from_every_card_a_reader_is_asked() -> None:
    asked = [passed(at(day, 9)) for day in range(1, 10)]
    of_meaning = event(at(10, 9), Reviewed(GAP, passed=False, method="choice"))
    said_so = event(at(11, 9), Missed(ITEM, "p", "分かる", ""))

    answers = derive([failed(at(0, 9)), *asked, of_meaning, said_so], TOKYO).answers[ITEM]
    assert answers.passed == (*[True] * (LAST_ANSWERS - 2), False, False)
    assert answers.at == at(11, 9)


def test_answers_to_two_cards_of_an_item_at_one_moment_are_one() -> None:
    kana, kanji = f"{ITEM}/recognize", f"{ITEM}@分かる/recognize"

    def answer(card: str, day: int, passed: bool) -> Event:
        return event(at(day, 9), Reviewed(card, passed, "self"))

    said_once = [answer(kana, 3, False), answer(kanji, 3, False)]
    half_right = [answer(kana, 4, False), answer(kanji, 4, True)]
    right = [answer(kana, 5, True), answer(kanji, 5, True)]
    answers = derive([answer(kana, 1, True), *said_once, *half_right, *right], TOKYO).answers
    assert answers[ITEM] == Answers((True, False, False, True), at(5, 9))


def test_an_imports_typing_and_listening_are_no_answers_of_the_item() -> None:
    elsewhere = [
        event(at(day, 9), Reviewed(f"{ITEM}/{rung}", passed=False, method="import"))
        for day, rung in enumerate(("cloze", "listen"), 1)
    ]
    assert ITEM not in derive(elsewhere, TOKYO).answers


def test_a_lesson_begins_the_card_anew_and_leaves_the_answers() -> None:
    card = "wa.topic/sentence"
    brought = [
        event(at(1, 9), Introduced("wa.topic", "import")),
        event(at(1, 9), Reviewed(card, passed=False, method="import")),
    ]
    taught = derive([*brought, event(at(9, 9), Introduced("wa.topic", "lesson"))], TOKYO)
    assert card not in taught.cards
    assert taught.answers["wa.topic"] == Answers((False,), at(1, 9))
