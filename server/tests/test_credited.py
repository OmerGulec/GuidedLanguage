"""Grammar credited from elsewhere is taught here before it is reviewed (014)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, datetime, timedelta

import pytest

from core.candidates import candidates, lessons_waiting, ranking
from core.cards import Card
from core.days import study_day
from core.events import Event, Introduced, LookedUp, Marked, Reviewed
from core.pack import Column, GrammarItem
from core.plan import Plan, Situation, plan
from core.settings import Settings
from core.state import derive
from sim.learner import Simulation
from sim.learners import importer
from store.pack import read_eligible, read_pack
from tests.history import TOKYO, at, event
from tests.packs import FIXTURE, everywhere, pack_of

TE = GrammarItem("te-ta", "formation", (), nuance=False, position=1)
USES = tuple(
    GrammarItem(id, "use", prerequisites, nuance=False, position=n)
    for n, (id, prerequisites) in enumerate(
        {
            "wa.topic": (),
            "te-ta": (),
            "te.and": (TE.id,),
            "ga.subject": (),
            "no.link": (),
            "teiru.ongoing": ("te.and",),
            "ya": (),
        }.items()
    )
    if id != TE.id
)
TOPIC, TE_AND, SUBJECT, LINK, TEIRU, YA = USES
WORD = Column("w:1", None)
PACK = pack_of(
    *[(WORD, *(Column(use.id, None) for use in USES))] * 3,
    graph=(TE, *USES),
)
RANKING = ranking(PACK, TOKYO, everywhere(PACK))
LONG_AGO = -700
YEAR = 365


def sentence(item: GrammarItem) -> str:
    return Card((item.id,), None, "sentence").id


def imported(item: GrammarItem) -> list[Event]:
    """Answered rightly in another app over two months, two years ago."""
    days = (LONG_AGO, LONG_AGO + 3, LONG_AGO + 13, LONG_AGO + 60)
    return [
        event(at(LONG_AGO, 12), Introduced(item.id, "import")),
        *(event(at(d, 12), Reviewed(sentence(item), passed=True, method="import")) for d in days),
    ]


def ticked(item: GrammarItem) -> Event:
    return event(at(1, 8), Marked(item.id, "known", "hand"))


def read(item: GrammarItem, day: int, hour: int = 9) -> Event:
    return event(at(day, hour), Introduced(item.id, "lesson"))


def skipped(item: GrammarItem, day: int, hour: int = 9) -> Event:
    return event(at(day, hour), Marked(item.id, "known", "lesson"))


def answered(item: GrammarItem, day: int, passed: bool = True, hour: int = 10) -> Event:
    return event(at(day, hour), Reviewed(sentence(item), passed=passed, method="self"))


def planned(history: list[Event], day: int, settings: Settings = TOKYO) -> Plan:
    state = derive(history, settings)
    return plan(
        state, PACK, RANKING, "reader", Situation(), settings, at(day, 20), state, RANKING.gaps
    )


def test_a_credited_items_card_waits_for_its_lesson_however_often_it_was_answered_before() -> None:
    since = [*imported(TOPIC), ticked(SUBJECT), answered(TOPIC, 1)]
    before = planned(since, 40)
    assert before.lessons == (TOPIC.id, SUBJECT.id)
    assert before.checks == (sentence(TOPIC), sentence(SUBJECT))
    assert before.reviews == ()

    after = planned([*since, read(TOPIC, 40)], 40)
    assert after.lessons == (SUBJECT.id,)
    assert after.checks == (sentence(TOPIC), sentence(SUBJECT))
    assert sentence(TOPIC) not in after.new

    asked = planned([*since, read(TOPIC, 40), answered(TOPIC, 40)], 40)
    assert asked.checks == (sentence(SUBJECT),)


def test_after_its_lesson_a_card_goes_on_as_just_taught_whatever_was_answered_elsewhere() -> None:
    history = [*imported(TOPIC), ticked(TOPIC)]
    taught = derive([*history, read(TOPIC, 2), answered(TOPIC, 2)], TOKYO).cards[sentence(TOPIC)]
    anew = [event(at(2, 9), Introduced(TOPIC.id, "new")), answered(TOPIC, 2)]

    assert taught == derive(anew, TOKYO).cards[sentence(TOPIC)]
    # As it went on before: gone for years on one pass.
    untaught = derive([*history, answered(TOPIC, 2)], TOKYO).cards[sentence(TOPIC)]
    assert untaught.memory.due > at(2 + YEAR, 9)


def test_a_missed_check_comes_back_in_the_reviews_and_a_passed_one_on_a_later_day() -> None:
    history = [ticked(TOPIC), read(TOPIC, 2)]
    missed = planned([*history, answered(TOPIC, 2, passed=False)], 2)
    assert (missed.checks, missed.reviews) == ((), (sentence(TOPIC),))

    passed = planned([*history, answered(TOPIC, 2)], 2)
    assert (passed.checks, passed.reviews, passed.later) == ((), (), ())


def test_what_a_credited_item_builds_on_is_taught_first_where_it_was_never_met() -> None:
    assert planned([ticked(TEIRU)], 2).lessons == (TE.id, TE_AND.id, TEIRU.id)

    met = [event(at(1, 8), Introduced(TE.id, "new")), ticked(TEIRU)]
    assert planned(met, 2).lessons == (TE_AND.id, TEIRU.id)


def test_what_lessons_teach_is_not_also_offered_as_new() -> None:
    learned = [event(at(1, 7), Introduced(TOPIC.id, "new")), answered(TOPIC, 1)]
    brought = event(at(1, 8), Introduced(TE_AND.id, "import"))
    today = planned([*learned, brought], 2)
    # The day has room for one more lesson, which goes to the next in order.
    assert today.lessons == (TE.id, TE_AND.id)
    assert today.new == (sentence(SUBJECT), "w:1/recognize")


def test_a_day_holds_three_lessons_in_all_and_new_grammar_waits_for_the_credited() -> None:
    credited = [ticked(use) for use in (TOPIC, SUBJECT, LINK, YA)]
    morning = planned(credited, 2)
    assert morning.lessons == (TOPIC.id, SUBJECT.id, LINK.id)
    assert TE.id not in morning.new

    three_read = [*credited, *(read(use, 2) for use in (TOPIC, SUBJECT, LINK))]
    evening = planned(three_read, 2)
    assert evening.lessons == ()
    assert TE.id not in evening.new

    # One left the next day leaves room for new grammar, up to its own cap.
    asked = [*three_read, *(answered(use, 2) for use in (TOPIC, SUBJECT, LINK))]
    next_day = planned(asked, 3, replace(TOKYO, grammar_cap=1))
    assert (next_day.lessons, next_day.new) == ((YA.id,), (TE.id, "w:1/recognize"))


def test_lessons_and_their_questions_take_nothing_from_the_days_new_items() -> None:
    one_new = replace(TOKYO, new_budget=1)
    history = [ticked(TOPIC), read(TOPIC, 2), answered(TOPIC, 2), read(TE, 2)]
    assert len(planned(history, 2, one_new).new) == len(planned([], 2, one_new).new) == 1


def test_new_grammar_met_earlier_in_the_day_takes_room_from_its_lessons() -> None:
    met = [event(at(2, 7), Introduced(use.id, "new")) for use in (TOPIC, SUBJECT)]
    credited = [event(at(2, 8), Marked(use.id, "known", "hand")) for use in (LINK, YA)]
    assert planned([*met, *credited], 2).lessons == (LINK.id,)


def test_an_item_marked_after_its_lesson_is_not_asked_and_an_ignored_one_never_taught() -> None:
    marked = event(at(2, 10), Marked(TOPIC.id, "known", "hand"))
    assert planned([ticked(TOPIC), read(TOPIC, 2), marked], 2).checks == ()

    ignored = event(at(1, 9), Marked(TOPIC.id, "ignored", "hand"))
    assert planned([*imported(TOPIC), ignored], 2).lessons == ()


def test_new_grammar_met_but_not_asked_yet_stays_in_new() -> None:
    met = planned([event(at(2, 9), Introduced(TOPIC.id, "new"))], 2)
    assert sentence(TOPIC) in met.new
    assert met.checks == ()


def test_a_credited_card_missed_too_often_elsewhere_gets_one_lesson_not_two() -> None:
    strict = replace(TOKYO, lapses_before_suspension=1)
    history = imported(TOPIC)
    due = derive(history, strict).cards[sentence(TOPIC)].memory.due
    history.append(event(due, Reviewed(sentence(TOPIC), passed=False, method="import")))
    assert derive(history, strict).cards[sentence(TOPIC)].suspended

    today = planned(history, 2, strict)
    assert (today.lessons, today.reteach) == ((TOPIC.id,), ())


def test_a_higher_grammar_cap_raises_the_days_lessons() -> None:
    credited = [ticked(use) for use in (TOPIC, SUBJECT, LINK, YA)]
    assert len(planned(credited, 2, replace(TOKYO, grammar_cap=4)).lessons) == 4


def test_a_skipped_lesson_leaves_its_place_to_the_next_and_its_item_to_be_checked_soon() -> None:
    credited = [*imported(TOPIC), *(ticked(use) for use in (TOPIC, SUBJECT, LINK, YA))]
    skip = [*credited, skipped(TOPIC, 2)]
    today = planned(skip, 2)
    assert today.lessons == (SUBJECT.id, LINK.id, YA.id)
    assert sentence(TOPIC) not in today.checks

    soon = 2 + int(TOKYO.doubtful_review_days) + 1
    assert sentence(TOPIC) in planned(skip, soon).reviews

    # Nor does an old look-up bring it at once.
    looked_up = event(at(1, 9), LookedUp(TOPIC.id, "p0", "は", "はは。"))
    assert planned([looked_up, *skip], 2).reviews == ()

    # Not known after all: the lesson comes, as after any failed first review of a mark.
    failed = planned([*skip, answered(TOPIC, soon, passed=False)], soon)
    assert failed.reteach == (TOPIC.id,)


def test_a_lesson_read_or_skipped_here_never_comes_again_and_undoing_it_brings_it_back() -> None:
    taught = [event(at(1, 8), Introduced(TOPIC.id, "new")), answered(TOPIC, 1)]
    ticked_later = event(at(2, 8), Marked(TOPIC.id, "known", "hand"))
    assert planned([*taught, ticked_later], 3).lessons == ()

    # A page left open on another device, answered after the lesson was read here, starts nothing
    # anew.
    history = [ticked(TOPIC), read(TOPIC, 2), answered(TOPIC, 2)]
    twice = [*history, read(TOPIC, 2, hour=11), skipped(TOPIC, 2, hour=12)]
    assert derive(twice, TOKYO).cards == derive(history, TOKYO).cards


def test_what_builds_on_a_credited_item_waits_until_its_lesson_was_read_and_held() -> None:
    history = [event(at(1, 7), Introduced(TE.id, "new")), ticked(TE_AND)]

    def offered(events: list[Event]) -> bool:
        return sentence(TEIRU) in candidates(derive(events, TOKYO), RANKING, "reader")

    assert not offered(history)
    just_read = [*history, read(TE_AND, 2), answered(TE_AND, 2)]
    assert not offered(just_read)
    assert offered([*just_read, answered(TE_AND, 5)])
    assert offered([*history, skipped(TE_AND, 2)])


def test_an_item_no_sentence_shows_has_no_lesson_to_wait_for() -> None:
    bare = pack_of(
        (Column(TEIRU.id, None),),
        (Column(TE_AND.id, None),),
        probabilities={Column(TE_AND.id, None): 0.9},
        graph=(TE, *USES),
    )
    shown = ranking(bare, TOKYO, everywhere(bare))
    state = derive([ticked(TE_AND)], TOKYO)

    assert lessons_waiting(state, shown) == []
    assert sentence(TEIRU) in candidates(state, shown, "reader")


def test_looking_up_a_credited_item_does_not_bring_its_card_before_its_lesson() -> None:
    looked_up = event(at(2, 9), LookedUp(TOPIC.id, "p0", "は", "はは。"))
    assert planned([ticked(TOPIC), looked_up], 3).reviews == ()


# A learner who brought grammar along, over the days its lessons take.
SETTINGS = Settings()
FULL_PACK, ELIGIBLE = read_pack(FIXTURE), read_eligible(FIXTURE)
FULL_RANKING = ranking(FULL_PACK, SETTINGS, ELIGIBLE)
MONTH = 28
# Longer than this, and a point just taught again would be as good as gone.
FAR_OUT = timedelta(days=90)


@pytest.fixture(scope="module")
def newcomer() -> Simulation:
    simulation = importer(FULL_PACK, FULL_RANKING, ELIGIBLE, SETTINGS)
    assert len(lessons_waiting(simulation.state, FULL_RANKING)) > MONTH
    simulation.run(MONTH)
    return simulation


def test_no_card_of_a_newcomers_grammar_is_asked_here_before_its_lesson(
    newcomer: Simulation,
) -> None:
    lessons: dict[str, datetime] = {}
    asked = 0
    for happened in newcomer.events:
        match happened.payload:
            case Introduced(item=item, reason="lesson" | "new"):
                lessons.setdefault(item, happened.at)
            case Reviewed(card=card, method="self") if card.endswith("/sentence"):
                assert Card.parse(card).items[0] in lessons
                asked += 1
            case _:
                pass
    assert asked > len(lessons)


def test_a_newcomer_gets_three_lessons_a_day_each_after_what_it_builds_on(
    newcomer: Simulation,
) -> None:
    lessons: defaultdict[date, list[str]] = defaultdict(list)
    credited_on: set[date] = set()
    for happened in newcomer.events:
        match happened.payload:
            case Introduced(item=item, reason="lesson" | "new" as reason) if (
                item in FULL_PACK.grammar
            ):
                day = study_day(happened.at, SETTINGS)
                lessons[day].append(item)
                if reason == "lesson":
                    credited_on.add(day)
            case _:
                pass
    a_day = [len(items) for items in lessons.values()]
    while_credited_wait = a_day[: len(credited_on) - 1]
    assert set(while_credited_wait) == {max(a_day)} == {SETTINGS.lessons_per_day}

    order = [item for day in lessons.values() for item in day]
    for place, item in enumerate(order):
        needed = FULL_RANKING.teachable.intersection(FULL_PACK.grammar[item].prerequisites)
        assert needed <= set(order[:place])


def test_a_newcomers_grammar_stays_in_the_reviews_after_its_lessons(newcomer: Simulation) -> None:
    now = newcomer.events[-1].at
    answered_before = {
        happened.payload.card
        for happened in newcomer.events
        if isinstance(happened.payload, Reviewed) and happened.payload.method == "import"
    }
    taught = {
        card: held
        for card, held in newcomer.state.cards.items()
        if card in answered_before and Card.parse(card).items[0] in newcomer.state.taught
    }

    assert len(taught) > MONTH / 2
    assert all(held.memory.due - now < FAR_OUT for held in taught.values())


def test_a_newcomers_state_is_the_same_derived_whole(newcomer: Simulation) -> None:
    assert derive(newcomer.events, SETTINGS) == newcomer.state
