from dataclasses import replace
from datetime import timedelta
from typing import Literal

import numpy as np

from core.candidates import Authored, Ranking, candidates, offered_item, ranking
from core.cards import Card
from core.events import Chosen, Event, Introduced, LookedUp, Marked, Reviewed, Unchosen
from core.pack import Column, GrammarItem
from core.plan import Plan, Situation, plan, readable_gaps
from core.settings import Settings
from core.state import derive
from core.unknowns import unknowns
from tests.history import TOKYO, at, event
from tests.packs import everywhere, pack_of

WAKARU, KOTO = "w:1606560", "w:1313580"
IN_KANA, IN_KANJI, KOTO_IN_KANA = Column(WAKARU, None), Column(WAKARU, "分かる"), Column(KOTO, None)
PACK = pack_of(
    (IN_KANJI,),
    (IN_KANJI,),
    (IN_KANJI,),
    (IN_KANA,),
    (KOTO_IN_KANA,),
    (KOTO_IN_KANA,),
    (KOTO_IN_KANA,),
)
RANKING = ranking(PACK, TOKYO, everywhere(PACK))
RECOGNIZE = Card((WAKARU,), "分かる", "recognize").id
LISTEN = Card((WAKARU,), None, "listen").id
KOTO_RECOGNIZE = Card((KOTO,), None, "recognize").id
GAP = Card((WAKARU,), None, "gap").id
ASKED_BOTH_WAYS = ranking(PACK, TOKYO, everywhere(PACK), Authored(gaps={WAKARU: "p0"}))
# The first day an item's other cards may come after its card was answered on day 2.
RESTED = 2 + TOKYO.spacing_days


def review(card: str, day: int, passed: bool = True, hour: int = 9) -> Event:
    return event(at(day, hour), Reviewed(card, passed=passed, method="self"))


def learned(card: str, item: str = WAKARU) -> list[Event]:
    return [event(at(1, 8), Introduced(item, "new")), review(card, 1), review(card, 2)]


def planned(history: list[Event], day: int, settings: Settings = TOKYO, **situation: bool) -> Plan:
    state = derive(history, settings)
    return plan(
        state,
        PACK,
        RANKING,
        "listener",
        Situation(**situation),
        settings,
        at(day, 20),
        state,
        RANKING.gaps.keys(),
    )


def reader(history: list[Event], day: int, ranking: Ranking = ASKED_BOTH_WAYS) -> Plan:
    state = derive(history, TOKYO)
    return plan(
        state, PACK, ranking, "reader", Situation(), TOKYO, at(day, 20), state, ranking.gaps
    )


def test_new_items_start_in_their_most_common_spelling_most_frequent_first() -> None:
    assert candidates(derive([], TOKYO), RANKING, "reader") == [RECOGNIZE, KOTO_RECOGNIZE]


def test_a_later_rung_unlocks_once_the_previous_graduates_and_only_if_the_goal_has_it() -> None:
    first_day = [event(at(1, 8), Introduced(WAKARU, "new")), review(RECOGNIZE, 1)]
    assert LISTEN not in candidates(derive(first_day, TOKYO), RANKING, "listener")

    graduated = derive([*first_day, review(RECOGNIZE, 2)], TOKYO)
    assert LISTEN in candidates(graduated, RANKING, "listener")
    assert LISTEN not in candidates(graduated, RANKING, "reader")


def test_marked_known_unlocks_the_next_rung_and_ignored_items_never_return() -> None:
    marks = [
        event(at(1, 8), Marked(WAKARU, "known", "hand")),
        event(at(1, 8), Marked(KOTO, "ignored", "hand")),
    ]
    assert candidates(derive(marks, TOKYO), RANKING, "listener") == [LISTEN]


def test_an_item_shown_but_never_answered_is_offered_again() -> None:
    shown = derive([event(at(1, 8), Introduced(WAKARU, "new"))], TOKYO)
    assert RECOGNIZE in candidates(shown, RANKING, "reader")


def test_cards_are_reviewed_when_due_and_not_before() -> None:
    history = learned(RECOGNIZE)
    due = derive(history, TOKYO).cards[RECOGNIZE].memory.due
    due_day = (due.astimezone(TOKYO.zone) - at(1, 4)).days + 1

    assert RECOGNIZE not in planned(history, due_day - 1).reviews
    assert RECOGNIZE in planned(history, due_day).reviews


def test_cards_outside_the_goal_are_kept_but_not_reviewed() -> None:
    cloze = Card((WAKARU,), None, "cloze").id
    history = [*learned(RECOGNIZE), review(cloze, 1), review(cloze, 2)]
    reviews = planned(history, 30).reviews
    assert RECOGNIZE in reviews
    assert cloze not in reviews


def test_without_sound_listening_cards_wait_and_only_reading_is_offered() -> None:
    history = [*learned(RECOGNIZE), review(LISTEN, 2, hour=10)]
    later = 30
    assert LISTEN in planned(history, later).reviews

    silent = planned(history, later, sound=False)
    assert LISTEN not in silent.reviews and RECOGNIZE in silent.reviews
    assert list(silent.reading) == ["reading"]


def test_suspended_items_are_retaught_first_out_of_the_new_budget() -> None:
    settings = replace(TOKYO, lapses_before_suspension=1, new_budget=2)
    history = learned(RECOGNIZE)
    due = derive(history, settings).cards[RECOGNIZE].memory.due
    history.append(event(due, Reviewed(RECOGNIZE, passed=False, method="self")))

    today = planned(history, 40, settings)
    assert today.reteach == (WAKARU,)
    assert len(today.new) == 1


def test_what_is_taught_again_keeps_its_place_once_its_page_was_read() -> None:
    settings = replace(TOKYO, lapses_before_suspension=1, new_budget=3)
    forgotten, words = "w:forgotten", [f"w:new-{n}" for n in range(4)]
    pack = pack_of(*((Column(word, None),) for word in (forgotten, *words)))
    order = ranking(pack, settings, everywhere(pack))
    answers = learned(first_card(forgotten))
    due = derive(answers, settings).cards[first_card(forgotten)].memory.due
    answers.append(event(due, Reviewed(first_card(forgotten), passed=False, method="self")))

    def day(*pages: Event) -> Plan:
        state, now = derive([*answers, *pages], settings), at(40, 20)
        return plan(state, pack, order, "reader", Situation(), settings, now, state, order.gaps)

    page_read = day(event(at(40, 9), Introduced(forgotten, "reteach")))
    assert (day().reteach, page_read.reteach) == ((forgotten,), ())
    assert len(day().new) == len(page_read.new) == 2


def test_unlocked_rungs_get_their_own_allowance_beside_the_new_items() -> None:
    settings = replace(TOKYO, new_budget=1)
    history = learned(RECOGNIZE)
    assert planned(history, RESTED, settings).new == (LISTEN, KOTO_RECOGNIZE)

    history.append(review(LISTEN, RESTED, hour=10))
    assert planned(history, RESTED, settings).new == (KOTO_RECOGNIZE,)


def test_a_rung_that_unlocked_waits_as_long_after_an_answer_as_the_items_other_cards() -> None:
    history = learned(RECOGNIZE)
    assert LISTEN not in planned(history, RESTED - 1).new
    assert LISTEN in planned(history, RESTED).new


def test_only_a_word_with_a_gap_question_is_asked_from_its_meaning() -> None:
    history = learned(RECOGNIZE)
    assert GAP in reader(history, RESTED).new
    assert GAP not in reader(history, RESTED, RANKING).new
    # A gap card without its question, such as one whose page was taken back, is not reviewed.
    asked = [*history, review(GAP, RESTED, passed=False)]
    assert GAP in reader(asked, RESTED + 1).reviews
    assert GAP not in reader(asked, RESTED + 1, RANKING).reviews


def test_a_gap_question_waits_until_one_other_thing_at_most_is_unknown_in_its_sentence() -> None:
    held, new, newer, fading = (Column(f"w:{n}", None) for n in ("held", "new", "newer", "fading"))
    pack = pack_of((held, new), (held, new, fading), (held, new, newer))
    value = {new: 0.0, newer: 0.0, fading: 0.8}
    unknown = unknowns(np.array([value.get(column, 1.0) for column in pack.columns]), pack)
    lines = {"one unknown": "p0", "and one fading": "p1", "two unknown": "p2"}
    assert readable_gaps(unknown, pack, lines) == {"one unknown", "and one fading"}


def test_only_the_first_time_does_a_gap_question_wait_to_be_readable() -> None:
    def planned(history: list[Event], day: int) -> Plan:
        state, now = derive(history, TOKYO), at(day, 20)
        return plan(
            state, PACK, ASKED_BOTH_WAYS, "reader", Situation(), TOKYO, now, state, readable=()
        )

    history = learned(RECOGNIZE)
    assert GAP not in planned(history, RESTED).new
    asked = [*history, review(GAP, RESTED, passed=False)]
    assert GAP in planned(asked, RESTED + 1).reviews


def test_a_word_due_from_its_spelling_is_not_asked_from_its_meaning_the_same_day() -> None:
    history = [*learned(RECOGNIZE), review(GAP, RESTED)]
    cards = derive(history, TOKYO).cards
    due = max(cards[RECOGNIZE].memory.due, cards[GAP].memory.due)
    both_due = (due.astimezone(TOKYO.zone) - at(1, 4)).days + 1

    today = reader(history, both_due)
    assert RECOGNIZE in today.reviews
    assert GAP not in today.reviews

    # Passed from its spelling, it needs no asking from its meaning until much later.
    answered = [*history, review(RECOGNIZE, both_due)]
    assert GAP not in reader(answered, both_due + TOKYO.spacing_days).reviews

    # Nor is it first asked from its meaning on such a day.
    unasked = learned(RECOGNIZE)
    first_due = derive(unasked, TOKYO).cards[RECOGNIZE].memory.due
    due_day = (first_due.astimezone(TOKYO.zone) - at(1, 4)).days + 1
    assert due_day > RESTED
    assert GAP in reader(unasked, due_day - 1).new
    assert GAP not in reader(unasked, due_day).new


def test_past_the_review_cap_the_most_frequent_items_come_first() -> None:
    history = [*learned(RECOGNIZE), *learned(KOTO_RECOGNIZE, KOTO)]
    assert planned(history, 60, replace(TOKYO, review_cap=1)).reviews == (RECOGNIZE,)


def test_the_cap_counts_todays_reviews_but_never_holds_back_todays_learning_steps() -> None:
    history = [*learned(RECOGNIZE), *learned(KOTO_RECOGNIZE, KOTO)]
    capped = replace(TOKYO, review_cap=1)
    history.append(review(RECOGNIZE, 60, hour=8))
    assert planned(history, 60, capped).reviews == ()

    missed = review(KOTO_RECOGNIZE, 5, passed=False, hour=8)
    learning = [event(at(5, 8), Introduced(KOTO, "new")), missed]
    assert planned(learning, 5, replace(TOKYO, review_cap=0)).reviews == (KOTO_RECOGNIZE,)


def test_a_learning_step_left_from_an_earlier_day_waits_with_the_overdue_cards() -> None:
    missed = review(KOTO_RECOGNIZE, 5, passed=False, hour=8)
    learning = [event(at(5, 8), Introduced(KOTO, "new")), missed]

    assert planned(learning, 6, replace(TOKYO, review_cap=0)).reviews == ()
    assert planned(learning, 6, replace(TOKYO, review_cap=1)).reviews == (KOTO_RECOGNIZE,)


def test_a_missed_new_card_comes_first_once_due_and_waits_to_last_until_then() -> None:
    history = [
        *learned(RECOGNIZE),
        event(at(30, 9), Introduced(KOTO, "new")),
        review(KOTO_RECOGNIZE, 30, passed=False, hour=9),
    ]
    state = derive(history, TOKYO)

    def minutes_after(minutes: int) -> Plan:
        now = at(30, 9) + timedelta(minutes=minutes)
        return plan(state, PACK, RANKING, "reader", Situation(), TOKYO, now, state, RANKING.gaps)

    soon, later = minutes_after(1), minutes_after(60)
    assert (soon.reviews, soon.later) == ((RECOGNIZE,), (KOTO_RECOGNIZE,))
    assert (later.reviews, later.later) == ((KOTO_RECOGNIZE, RECOGNIZE), ())


def test_after_a_review_the_items_other_cards_wait_the_spacing() -> None:
    history = [*learned(RECOGNIZE), review(LISTEN, 2, hour=10), review(RECOGNIZE, 30)]
    assert LISTEN not in planned(history, 30).reviews
    assert LISTEN not in planned(history, 30 + TOKYO.spacing_days - 1).reviews
    assert LISTEN in planned(history, 30 + TOKYO.spacing_days).reviews


def test_a_lookup_makes_the_first_rung_due_the_next_day() -> None:
    history = [*learned(RECOGNIZE), event(at(3, 12), LookedUp(WAKARU, "p0", "分かる", "分かる。"))]
    assert RECOGNIZE not in planned(history, 3).reviews
    assert RECOGNIZE in planned(history, 4).reviews


# Five words, the first the most frequent.
WORDS = tuple(f"w:{n}" for n in range(1, 6))
WORDS_PACK = pack_of(*((Column(word, None),) for n, word in enumerate(WORDS) for _ in range(5 - n)))
WORDS_RANKING = ranking(WORDS_PACK, TOKYO, everywhere(WORDS_PACK))


def first_card(word: str) -> str:
    return Card((word,), None, "recognize").id


def words_plan(history: list[Event], day: int, hour: int = 20) -> tuple[str, ...]:
    settings = replace(TOKYO, new_budget=4)
    state = derive(history, settings)
    return plan(
        state,
        WORDS_PACK,
        WORDS_RANKING,
        "reader",
        Situation(),
        settings,
        at(day, hour),
        state,
        WORDS_RANKING.gaps.keys(),
    ).new


def test_chosen_words_come_first_the_next_day_three_a_day_in_the_order_chosen() -> None:
    chosen = [event(at(1, 9), Chosen(word, "p0")) for word in reversed(WORDS[1:])]
    assert words_plan(chosen, 1) == tuple(map(first_card, WORDS[:4]))
    assert words_plan(chosen, 2) == tuple(map(first_card, (*WORDS[:1:-1], WORDS[0])))

    learned = [
        *chosen,
        event(at(2, 9), Introduced(WORDS[4], "new")),
        review(first_card(WORDS[4]), 2),
    ]
    assert words_plan(learned, 2) == tuple(map(first_card, (WORDS[3], WORDS[2], WORDS[0])))
    assert words_plan(learned, 3)[:3] == tuple(map(first_card, WORDS[3:0:-1]))


def test_a_word_the_dictionary_lacks_is_never_taught_however_frequent_or_chosen() -> None:
    pack = pack_of(
        *((Column(word, None),) for n, word in enumerate(WORDS) for _ in range(5 - n)),
        unlisted={WORDS[0]},
    )
    lacking = ranking(pack, TOKYO, everywhere(pack))
    history = [event(at(1, 9), Chosen(WORDS[0], "p0"))]
    state = derive(history, TOKYO)

    offered = plan(
        state, pack, lacking, "reader", Situation(), TOKYO, at(2, 20), state, lacking.gaps
    ).new
    assert offered == tuple(map(first_card, WORDS[1:]))


def test_a_chosen_word_needs_no_sentence_and_is_learned_as_it_was_spelled() -> None:
    known = ranking(PACK, TOKYO, everywhere(PACK), choosable={"w:barrier", *WORDS})
    history = [event(at(1, 9), Chosen("w:barrier", spelling="結界"))]

    def offered(order: Ranking) -> tuple[str, ...]:
        state = derive(history, TOKYO)
        return plan(
            state, PACK, order, "reader", Situation(), TOKYO, at(2, 9), state, order.gaps
        ).new

    assert offered(known)[0] == Card(("w:barrier",), "結界", "recognize").id
    # A word with no meaning, or that no dictionary has, is not.
    unlisted = offered(ranking(PACK, TOKYO, everywhere(PACK)))
    assert all("w:barrier" not in offer for offer in unlisted)


def test_a_word_taken_back_does_not_come_by_itself_the_same_day() -> None:
    first = WORDS[0]
    chosen = [event(at(1, 9), Chosen(first)), event(at(2, 9), Introduced(first, "new"))]
    back = [*chosen, event(at(2, 10), Unchosen(first))]
    assert words_plan(chosen, 2)[0] == first_card(first)
    assert first_card(first) not in words_plan(back, 2)
    assert first_card(first) in words_plan(back, 3)
    assert first_card(first) in words_plan([*back, event(at(2, 11), Chosen(first))], 3)


def test_words_to_be_typed_come_with_the_chosen_first() -> None:
    settings = replace(TOKYO, typed_per_day=1)
    order = ranking(PACK, settings, everywhere(PACK), Authored(gaps=dict.fromkeys(WORDS, "p0")))
    days = (1, 2, 6, 20, 60)
    learned = [review(first_card(word), day) for word in WORDS for day in days]
    chosen = event(at(0, 9), Chosen(WORDS[-1]))

    def typed(history: list[Event]) -> list[str]:
        state = derive(history, settings, order.gaps.keys())
        found = plan(
            state, PACK, order, "reader", Situation(), settings, at(125, 9), state, order.gaps
        ).reviews
        return [card for card in found if card.endswith("/cloze")]

    assert typed(learned) == [f"{WORDS[0]}/cloze"]
    assert typed([chosen, *learned]) == [f"{WORDS[-1]}/cloze"]


def test_past_the_days_limit_a_chosen_word_comes_before_every_other_but_one_looked_up() -> None:
    settings = replace(TOKYO, review_cap=2)
    learned = [review(first_card(word), 1) for word in WORDS]
    chosen = [
        event(at(0, 9), Chosen("w:rare", spelling=None)),
        event(at(1, 8), Introduced("w:rare", "new")),
        review("w:rare/recognize", 1),
    ]
    looked = event(at(39, 9), LookedUp(WORDS[-1], "p0", "", ""))

    def asked(history: list[Event]) -> tuple[str, ...]:
        state = derive(history, settings)
        return plan(
            state, PACK, RANKING, "reader", Situation(), settings, at(40, 9), state, RANKING.gaps
        ).reviews

    assert asked([*learned, *chosen]) == ("w:rare/recognize", first_card(WORDS[0]))
    assert asked([*learned, *chosen, looked]) == (first_card(WORDS[-1]), "w:rare/recognize")


def test_a_chosen_word_met_but_not_yet_asked_keeps_its_place() -> None:
    chosen = [event(at(1, 9), Chosen(WORDS[4], "p0"))]
    met = [*chosen, event(at(2, 9), Introduced(WORDS[4], "new"))]
    assert words_plan(met, 2)[0] == first_card(WORDS[4])


# Grammar: a system, a formation built on it, a frequent use built on the formation, a use
# that needs nothing, and a word.
SHAPE = GrammarItem("verb-classes", "system", (), nuance=False)
TE = GrammarItem("te-ta", "formation", ("verb-classes",), nuance=False)
TEIRU = GrammarItem("teiru.ongoing", "use", ("te-ta",), nuance=False)
TOPIC = GrammarItem("wa.topic", "use", (), nuance=False)
GRAMMAR_PACK = pack_of(
    *[(Column(TEIRU.id, None), Column(TOPIC.id, None), IN_KANJI)] * 9,
    (KOTO_IN_KANA,),
    graph=[SHAPE, TE, TEIRU, TOPIC],
)
GRAMMAR_RANKING = ranking(GRAMMAR_PACK, TOKYO, everywhere(GRAMMAR_PACK))
TEIRU_SENTENCE = Card((TEIRU.id,), None, "sentence").id
TOPIC_SENTENCE = Card((TOPIC.id,), None, "sentence").id
TE_UNDO = Card((TE.id,), None, "undo").id


def grammar_plan(history: list[Event], day: int, settings: Settings = TOKYO) -> Plan:
    state = derive(history, settings)
    return plan(
        state,
        GRAMMAR_PACK,
        GRAMMAR_RANKING,
        "reader",
        Situation(),
        settings,
        at(day, 20),
        state,
        GRAMMAR_RANKING.gaps.keys(),
    )


def test_rank_is_frequency_over_effort_and_building_blocks_take_their_best_dependent() -> None:
    rank = GRAMMAR_RANKING.rank
    assert rank[WAKARU] == 9 and rank[TOPIC.id] == rank[TEIRU.id] == 9 / TOKYO.grammar_effort
    assert rank[TE.id] == rank[SHAPE.id] == rank[TEIRU.id]
    halved = pack_of(
        (Column(TOPIC.id, None),) * 1,
        probabilities={Column(TOPIC.id, None): 0.5},
        grammar={TOPIC.id},
    )
    assert ranking(halved, TOKYO, everywhere(halved)).frequency == {TOPIC.id: 0.5}


def test_grammar_the_authored_order_lists_comes_first_in_that_order_whatever_its_frequency() -> (
    None
):
    rare = GrammarItem("rare", "use", (), nuance=False, position=0)
    common = GrammarItem("common", "use", (), nuance=False, position=1)
    unlisted = GrammarItem("unlisted", "use", (), nuance=False)
    everyday = (Column("common", None), Column("unlisted", None), Column("word", None))
    pack = pack_of(everyday, everyday, (Column("rare", None),), graph=[rare, common, unlisted])

    assert ranking(pack, TOKYO, everywhere(pack)).order == ("rare", "common", "word", "unlisted")


def test_words_with_a_page_come_after_grammar_and_before_the_rest_each_the_most_common_first() -> (
    None
):
    topic = GrammarItem("topic", "use", (), nuance=False, position=0)
    pack = pack_of(
        *((Column(word, None),) for n, word in enumerate(WORDS) for _ in range(5 - n)),
        (Column("topic", None),),
        graph=[topic],
    )
    paged = Authored(pages={WORDS[1], WORDS[3], "w:not in the library"})
    order = ranking(pack, TOKYO, everywhere(pack), paged).order

    assert order == ("topic", WORDS[1], WORDS[3], WORDS[0], WORDS[2], WORDS[4])


def test_grammar_waits_for_its_formation_page_and_never_for_a_system() -> None:
    def offered(history: list[Event]) -> list[str]:
        return candidates(derive(history, TOKYO), GRAMMAR_RANKING, "reader")

    after_its_page = [RECOGNIZE, TE.id, TEIRU_SENTENCE, TOPIC_SENTENCE, KOTO_RECOGNIZE]
    assert offered([]) == after_its_page
    assert TEIRU_SENTENCE not in offered([event(at(1, 8), Introduced(TE.id, "import"))])
    shown = [event(at(1, 8), Introduced(TE.id, "new"))]
    assert TE.id not in offered(shown) and TEIRU_SENTENCE in offered(shown)
    assert TE_UNDO not in offered(shown)


def test_new_grammar_spends_the_new_budget_and_stops_at_the_grammar_cap() -> None:
    settings = replace(TOKYO, grammar_cap=1, new_budget=3)
    assert grammar_plan([], 1, settings).new == (RECOGNIZE, TE.id, KOTO_RECOGNIZE)
    shown = [event(at(1, 9), Introduced(TE.id, "new"))]
    assert grammar_plan(shown, 1, settings).new == (RECOGNIZE, KOTO_RECOGNIZE)


def test_a_day_holds_one_lesson_of_the_advanced_grammar_beside_the_others() -> None:
    uses = [GrammarItem(f"use-{n}", "use", (), nuance=False, position=n) for n in range(4)]
    shape = GrammarItem("shape", "formation", (), nuance=False, position=4)
    built = GrammarItem("built", "use", ("shape",), nuance=False, position=5)
    items = [*uses, shape, built]
    pack = pack_of(tuple(Column(item.id, None) for item in items), graph=items)
    past = Authored(advanced={"use-1", "use-2", "shape", "built"})
    order = ranking(pack, TOKYO, everywhere(pack), past)

    def lessons(history: list[Event], day: int = 1, cap: int = 2) -> list[str]:
        settings = replace(TOKYO, grammar_cap=cap)
        state = derive(history, settings)
        now = at(day, 20)
        new = plan(state, pack, order, "reader", Situation(), settings, now, state, order.gaps).new
        return [offered_item(offer, order) for offer in new]

    def read(item: str) -> list[Event]:
        card = Card((item,), None, "sentence").id
        return [event(at(1, 8), Introduced(item, "new")), review(card, 1)]

    assert lessons([]) == ["use-0", "use-1"]
    assert lessons(read("use-1")) == ["use-0"]
    assert lessons(read("use-1"), cap=3) == ["use-0", "use-3"]
    assert lessons([*read("use-0"), *read("use-3")]) == []
    assert lessons([*read("use-0"), *read("use-3")], day=2) == ["use-1"]
    assert lessons([event(at(1, 8), Introduced("shape", "new"))]) == ["use-0"]


FIRST, SHAPE_OF_IT = "first", "shape-of-it"
COURSE = [
    GrammarItem(FIRST, "use", (), nuance=False, position=0),
    GrammarItem("on-first", "use", (FIRST,), nuance=False, position=1),
    GrammarItem(SHAPE_OF_IT, "formation", (), nuance=False, position=2),
    GrammarItem("on-shape", "use", (SHAPE_OF_IT,), nuance=False, position=3),
    GrammarItem("alone", "use", (), nuance=False, position=4),
    GrammarItem("alone-too", "use", (), nuance=False, position=5),
]
COURSE_PACK = pack_of(tuple(Column(item.id, None) for item in COURSE), graph=COURSE)
COURSE_RANKING = ranking(COURSE_PACK, TOKYO, everywhere(COURSE_PACK))


def course(before: list[Event], today: list[Event], day: int) -> list[str]:
    """The grammar New holds on a day, by what happened before it and since it began."""
    began, state = derive(before, TOKYO), derive([*before, *today], TOKYO)
    found = plan(
        state,
        COURSE_PACK,
        COURSE_RANKING,
        "reader",
        Situation(),
        TOKYO,
        at(day, 20),
        began,
        COURSE_RANKING.gaps,
    )
    return [offered_item(offer, COURSE_RANKING) for offer in found.new]


def asked_of(item: str, day: int, passed: bool = True) -> Event:
    return review(Card((item,), None, "sentence").id, day, passed)


def test_a_days_reviews_change_nothing_of_the_grammar_it_teaches() -> None:
    learned = [event(at(1, 8), Introduced(FIRST, "new")), asked_of(FIRST, 1)]
    morning = course(learned, [], 2)
    assert morning == [SHAPE_OF_IT, "on-shape"]
    remembered = asked_of(FIRST, 2)
    assert course(learned, [remembered], 2) == morning
    assert course([*learned, remembered], [], 3) == ["on-first", SHAPE_OF_IT]
    # Missed, it holds back what builds on it from the next day on.
    missed = [asked_of(FIRST, 3, passed=False)]
    assert course([*learned, remembered], missed, 3) == ["on-first", SHAPE_OF_IT]
    assert course([*learned, remembered, *missed], [], 4) == [SHAPE_OF_IT, "on-shape"]


def test_a_page_read_brings_what_is_built_on_it_as_the_morning_said() -> None:
    learned = [event(at(1, 8), Introduced(FIRST, "new")), asked_of(FIRST, 1)]
    assert course(learned, [], 2) == [SHAPE_OF_IT, "on-shape"]
    page_read = event(at(2, 9), Introduced(SHAPE_OF_IT, "new"))
    assert course(learned, [page_read], 2) == ["on-shape"]


def test_what_the_learner_says_they_know_brings_what_builds_on_it_at_once() -> None:
    knew_it = [event(at(1, 9), Marked(FIRST, "known", "lesson"))]
    assert course([], [], 1) == [FIRST, SHAPE_OF_IT]
    assert course([], knew_it, 1) == ["on-first", SHAPE_OF_IT]


def test_what_was_marked_known_long_ago_is_judged_as_the_day_began_too() -> None:
    marked = [event(at(1, 9), Marked(FIRST, "known", "lesson")), asked_of(FIRST, 1)]
    morning = course(marked, [], 5)
    assert morning[0] == "on-first"
    missed = asked_of(FIRST, 5, passed=False)
    assert course(marked, [missed], 5) == morning
    assert "on-first" not in course([*marked, missed], [], 6)

    marked_only = marked[:1]
    assert course(marked_only, [], 5) == morning
    # By that miss it has taken a place of the day's itself.
    assert course(marked_only, [missed], 5) == morning[:1]
    taken_back = event(at(5, 9), Marked(FIRST, "unknown", "hand"))
    assert "on-first" not in course(marked_only, [taken_back], 5)


def test_only_a_miss_of_what_was_marked_known_takes_a_new_place() -> None:
    settings = replace(TOKYO, new_budget=3)
    marked = [f"w:known-{n}" for n in range(3)]
    words = (*marked, *(f"w:new-{n}" for n in range(4)))
    pack = pack_of(*((Column(word, None),) for word in words))
    order = ranking(pack, settings, everywhere(pack))
    marks = [event(at(1, 8), Marked(word, "known", "hand")) for word in marked]

    def new(*answers: bool) -> int:
        checks = zip(map(first_card, marked), answers, strict=False)
        state = derive([*marks, *(review(card, 1, right) for card, right in checks)], settings)
        now = at(1, 20)
        found = plan(state, pack, order, "reader", Situation(), settings, now, state, order.gaps)
        return len(found.new)

    assert new() == new(True, True, True) == 3
    assert new(True, False, True) == 2


def test_a_marked_item_comes_up_for_review_sooner_when_nobody_checked_it() -> None:
    def first_due(reason: Literal["hand", "import"]) -> int:
        history = [event(at(1, 8), Marked(WAKARU, "known", reason))]
        return next(d for d in range(1, 200) if RECOGNIZE in planned(history, d).reviews)

    assert first_due("hand") <= TOKYO.doubtful_review_days + 1
    assert first_due("import") > TOKYO.marked_stability_days


def test_a_failed_first_review_withdraws_the_mark_reteaches_and_brings_its_dependents_due() -> None:
    marks = [event(at(1, 8), Marked(i, "known", "lesson")) for i in (TE.id, TEIRU.id)]
    history = [*marks, review(TE_UNDO, 2, passed=False)]
    state = derive(history, TOKYO)
    assert TE.id not in state.marks and TEIRU.id in state.marks
    assert grammar_plan(history, 2).reteach == (TE.id,)
    assert TEIRU_SENTENCE not in grammar_plan(history, 2).reviews
    assert TEIRU_SENTENCE in grammar_plan(history, 3).reviews
