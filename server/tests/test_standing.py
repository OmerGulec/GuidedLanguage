"""Where an item stands in the Dictionary, and what comes of it next (docs/dictionary.md)."""

from dataclasses import replace
from functools import cache

import pytest

from api.standing import Back, Coming, Standings
from core.candidates import Authored, offered_item, ranking
from core.cards import Card
from core.events import (
    Chosen,
    Event,
    Introduced,
    LookedUp,
    Marked,
    Missed,
    Payload,
    Reviewed,
)
from core.pack import Column, GrammarItem
from core.plan import Situation, plan
from core.settings import Settings
from core.state import derive
from sim.learner import Simulation
from sim.learners import (
    back_after_months,
    gap_for_every_word,
    importer,
    second_day,
    third_day,
)
from store.pack import read_eligible, read_pack
from tests.history import TOKYO, at, event
from tests.packs import FIXTURE, everywhere, pack_of

READER = Situation(sound=False, keyboard=False)
WORD, IN_KANA, SPELLED = "w:1", "w:1/recognize", "w:1@分かる/recognize"
GAP = "w:1/gap"
LINK = GrammarItem("verb-classes", "system", (), nuance=False, position=0)
TE = GrammarItem("te-ta", "formation", (LINK.id,), nuance=False, position=1)
AND = GrammarItem("te.and", "use", (TE.id,), nuance=False, position=2)
NE = GrammarItem("ne", "use", (AND.id,), nuance=True, position=3)
PACK = pack_of(
    *[(Column(WORD, "分かる"), Column(WORD, None), Column(AND.id, None), Column(NE.id, None))] * 3,
    graph=(LINK, TE, AND, NE),
)
RANKING = ranking(PACK, TOKYO, everywhere(PACK), Authored(gaps={WORD: "p0"}))
NEW, LESSON, QUESTION, AGAIN, REVIEWS, NEVER = (
    Coming(when=when) for when in ("new", "lesson", "question", "again", "reviews", "never")
)


def answered(card: str, day: int, passed: bool = True, hour: int = 9) -> Event:
    return event(at(day, hour), Reviewed(card, passed, "self"))


def on(day: int, payload: Payload, hour: int = 8) -> Event:
    return event(at(day, hour), payload)


def standings(history: list[Event], day: int, settings: Settings = TOKYO) -> Standings:
    return Standings(derive(history, settings), RANKING, settings, at(day, 20))


def stands(history: list[Event], day: int, item: str = WORD) -> tuple[str, Coming | Back]:
    found = standings(history, day)
    return found.standing(item), found.next(item)


MET = [on(1, Introduced(WORD, "new")), answered(IN_KANA, 1)]


def test_a_word_is_held_until_its_review_comes_then_fades_until_it_is_asked() -> None:
    standing, back = stands(MET, 1)
    assert standing == "held"
    assert isinstance(back, Back)
    assert stands(MET, back.days) == ("held", Back(days=1))
    assert stands(MET, 1 + back.days)[1] == REVIEWS
    assert stands(MET, 30) == ("fading", REVIEWS)


def test_a_word_stands_the_same_all_day() -> None:
    state = derive(MET, TOKYO)
    for day in range(2, 30):
        early, late = (Standings(state, RANKING, TOKYO, at(day, hour)) for hour in (5, 23))
        assert early.standing(WORD) == late.standing(WORD)


def test_after_one_of_its_questions_the_other_waits_its_turn() -> None:
    _, back = stands(MET, 1)
    assert isinstance(back, Back)
    asked = [*MET, answered(GAP, back.days)]
    assert stands(asked, back.days) == ("held", Back(days=TOKYO.spacing_days))


def test_an_answer_typed_elsewhere_puts_off_its_question_here_too() -> None:
    known = [*MET, answered(IN_KANA, 2), answered(IN_KANA, 5)]
    typed = event(at(30, 9), Reviewed("w:1/cloze", passed=True, method="import"))
    assert standings(known, 30).next(WORD) == REVIEWS
    assert standings([*known, typed], 30).next(WORD) == Back(days=TOKYO.spacing_days)


def test_a_word_just_typed_is_read_once_it_has_rested() -> None:
    known = [*MET, answered(IN_KANA, 2), answered(IN_KANA, 5)]
    typed = event(at(30, 9), Reviewed("w:1/cloze", passed=False, method="typed"))
    assert standings([*known, typed], 30).next(WORD) == Back(days=TOKYO.spacing_days)


def test_a_word_missed_last_time_waits_in_the_reviews() -> None:
    assert stands([*MET, answered(IN_KANA, 9, passed=False)], 9) == ("missed", REVIEWS)


def test_a_word_missed_over_and_over_has_its_page_again() -> None:
    settings = replace(TOKYO, lapses_before_suspension=1)
    history = [*MET, answered(IN_KANA, 2), answered(IN_KANA, 3, passed=False)]
    found = standings(history, 3, settings)
    assert (found.standing(WORD), found.next(WORD)) == ("missed", AGAIN)


def test_a_word_stands_by_the_best_of_its_spellings() -> None:
    both = [*MET, answered(IN_KANA, 5), answered(SPELLED, 5, passed=False)]
    assert stands(both, 5) == ("held", REVIEWS)


def test_a_mark_stands_by_its_memory_and_a_failed_answer_ends_it() -> None:
    marked = [on(1, Marked(WORD, "known", "hand"))]
    standing, back = stands(marked, 1)
    assert standing == "held"
    assert isinstance(back, Back) and back.days <= TOKYO.doubtful_review_days
    assert stands(marked, 400) == ("fading", REVIEWS)

    card = Card((WORD,), RANKING.spellings[WORD], "recognize").id
    assert standings(marked, 1).forgotten_by(WORD) == [card]
    assert stands([*marked, answered(card, 1, passed=False)], 1) == ("missed", AGAIN)


def test_what_is_met_and_not_asked_yet_is_to_come_and_its_question_is_next() -> None:
    assert stands(MET[:1], 1) == ("coming", QUESTION)
    lesson = [on(1, Marked(AND.id, "known", "hand"), 7), on(1, Introduced(AND.id, "lesson"))]
    assert stands(lesson, 1, AND.id) == ("coming", QUESTION)


def test_a_word_only_typed_or_heard_elsewhere_is_to_come_in_new() -> None:
    brought = [
        on(1, Introduced(WORD, "import")),
        answered("w:1/cloze", 1),
        answered("w:1/listen", 1),
    ]
    assert stands(brought, 1) == ("coming", NEW)
    assert stands([], 1) == ("coming", NEW)


def test_credited_grammar_stands_by_its_card_or_mark_and_its_lesson_comes_first() -> None:
    brought = [on(1, Introduced(AND.id, "import")), answered("te.and/sentence", 1, passed=False)]
    assert stands(brought, 1, AND.id) == ("missed", LESSON)
    assert stands([on(1, Marked(AND.id, "known", "hand"))], 1, AND.id) == ("held", LESSON)
    # What it builds on was never met, so Lessons brings that too.
    assert stands(brought, 1, TE.id) == ("coming", LESSON)


def test_a_formation_is_held_once_its_lesson_came_or_it_was_credited() -> None:
    assert stands([], 1, TE.id) == ("coming", NEW)
    assert stands([on(1, Introduced(TE.id, "new"))], 400, TE.id) == ("held", NEVER)
    assert stands([on(1, Marked(TE.id, "known", "hand"))], 400, TE.id) == ("held", LESSON)


def test_nuance_stands_by_its_own_card_though_no_text_counts_it_unknown() -> None:
    history = [on(1, Introduced(NE.id, "new")), answered("ne/sentence", 1, passed=False)]
    assert stands(history, 1, NE.id) == ("missed", REVIEWS)
    assert stands([], 1, NE.id) == ("coming", NEW)


def test_a_mark_comes_back_the_day_after_one_it_builds_on_proved_wrong() -> None:
    skipped = [on(1, Marked(item.id, "known", "lesson")) for item in (TE, AND, NE)]
    refuted = [*skipped, answered("te.and/sentence", 3, passed=False)]
    assert stands(skipped, 3, NE.id)[1] != Back(days=1)
    assert stands(refuted, 3, NE.id) == ("held", Back(days=1))
    assert stands(refuted, 4, NE.id) == ("held", REVIEWS)


def test_nothing_comes_of_a_background_page_or_a_word_without_a_sentence() -> None:
    assert standings([], 1).next(LINK.id) == NEVER
    assert stands([], 1, "w:2") == ("coming", NEVER)


def test_an_ignored_word_stands_nowhere() -> None:
    found = standings([*MET, on(2, Marked(WORD, "ignored", "hand"))], 2)
    assert found.ignores(WORD) and WORD not in found.learned


def test_a_look_up_brings_a_held_word_back_the_next_day() -> None:
    looked = [*MET, answered(IN_KANA, 5), on(5, LookedUp(WORD, "p", "分かる", ""), 10)]
    assert stands(looked, 5) == ("held", Back(days=1))


def test_saying_a_word_is_forgotten_fails_every_spelling_that_held_it() -> None:
    both = [*MET, answered(GAP, 4), answered(IN_KANA, 5), answered(SPELLED, 5)]
    forgotten = standings(both, 5).forgotten_by(WORD)
    assert sorted(forgotten) == sorted([IN_KANA, SPELLED])

    said = [*both, *(answered(card, 5, passed=False, hour=10) for card in forgotten)]
    found = standings(said, 5)
    assert (found.standing(WORD), found.next(WORD)) == ("missed", REVIEWS)
    assert found.forgotten_by(WORD) == []
    # What waits in the reviews already has nothing to say.
    assert standings(both, 60).forgotten_by(WORD) == []


def test_only_what_held_a_word_fails_when_it_is_forgotten() -> None:
    missed_in_kanji = [answered(SPELLED, 5, passed=False, hour=9), answered(IN_KANA, 5, hour=10)]
    half = standings([*MET, answered(IN_KANA, 2), *missed_in_kanji], 5)
    assert (half.standing(WORD), half.next(WORD)) == ("held", Back(days=TOKYO.spacing_days))
    assert half.forgotten_by(WORD) == [IN_KANA]

    never_asked_itself = standings([MET[0], answered(GAP, 4), answered(GAP, 5)], 5)
    assert never_asked_itself.standing(WORD) == "coming"
    assert never_asked_itself.forgotten_by(WORD) == []


@cache
def simulated(name: str) -> Simulation:
    pack, eligible = read_pack(FIXTURE), read_eligible(FIXTURE)
    order = ranking(pack, TOKYO, eligible, Authored(gaps=gap_for_every_word(pack)))
    # The plan caps a day's reviews and typing; without the caps it says all that waits.
    settings = replace(TOKYO, review_cap=100_000, typed_per_day=100_000)
    match name:
        case "importer":
            simulation = importer(pack, order, eligible, settings)
            simulation.run(4)
        case "back after months":
            simulation = back_after_months(pack, order, eligible, settings)
        case "second day":
            simulation = second_day(pack, order, eligible, settings)
        case _:
            simulation = third_day(pack, order, eligible, settings)
    return simulation


def misread(simulation: Simulation) -> list[Event]:
    """In the evening after the last day, words looked up, missed and chosen in a text."""
    items = [Card.parse(card).items[0] for card in simulation.state.cards][:9]
    unmet = [i for i in simulation.ranking.order if i not in simulation.state.introduced][-1]
    when = max(e.at for e in simulation.events)
    said: list[Payload] = [LookedUp(item, "p", "", "") for item in items[:4]]
    said += [Missed(item, "p", "", "") for item in items[4:]]
    return [event(when, payload) for payload in (*said, Chosen(unmet, "p"))]


@pytest.mark.parametrize("name", ["second day", "third day", "importer", "back after months"])
@pytest.mark.parametrize("days", [0, 1, 2, 9, 40])
def test_what_comes_next_is_what_the_days_plan_holds(name: str, days: int) -> None:
    simulation = simulated(name)
    settings, order = simulation.settings, simulation.ranking
    state = derive([*simulation.events, *misread(simulation)], settings, order.gaps.keys())
    now = max(e.at for e in simulation.events) + days * (at(2, 0) - at(1, 0))
    today = plan(state, simulation.pack, order, "reader", READER, settings, now, state, order.gaps)
    found = Standings(state, order, settings, now)

    waiting = {i for card in (*today.reviews, *today.later) for i in Card.parse(card).items}
    everything = {*order.order, *state.introduced, *state.marks}
    coming = {item: found.next(item) for item in everything if not found.ignores(item)}
    again = {item for item, next in coming.items() if next == AGAIN}
    assert again == set(today.reteach)
    assert {item for item, next in coming.items() if next == REVIEWS} == waiting - again

    lessons = [item for item in order.order if coming.get(item) == LESSON]
    assert lessons[: len(today.lessons)] == list(today.lessons)
    offered = {offered_item(offer, order) for offer in today.new}
    first = {item for item in offered if item not in found.learned}
    assert {coming[item].when for item in first} <= {"new", "question"}
    # The first day's work is done; every other has some of each.
    assert days == 0 or (waiting and first)
