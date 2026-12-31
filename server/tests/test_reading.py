from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta

import numpy as np

from core.candidates import ranking
from core.cards import Card, Goal
from core.days import study_day
from core.events import Event, Introduced, LookedUp, Marked, Read, Reviewed, Skipped
from core.pack import Column, Pack
from core.reading import OPEN_TEXTS, lines_read, next_passages, next_text, words_left
from core.settings import Settings
from core.state import derive
from core.stretches import Stretch, longest_stretches
from tests.history import TOKYO, at, event
from tests.packs import everywhere, pack_of

TOPIC, CONTRAST = "wa.topic", "wa.contrast"
FIRST_DAY = date(2026, 11, 1)


def texts(*sources: int) -> Pack:
    pack = pack_of(texts=[[] for _ in sources])
    return replace(pack, text_sources=np.array(sources, dtype=np.int32))


def test_real_texts_take_over_once_enough_say_something_of_their_own() -> None:
    lines = [sentence(n, n + 1, n + 2) for n in range(3 * OPEN_TEXTS)]
    apart = [range(3 * t, 3 * t + 3) for t in range(OPEN_TEXTS)]
    # The last text says a line of the first.
    alike = [*apart[:-1], (0, *apart[-1][1:])]
    found = [Stretch(t, 0, 2, 3) for t in range(OPEN_TEXTS)]
    nothing = derive([], TOKYO)

    assert next_text(found, pack_of(*lines, texts=apart), nothing, FIRST_DAY) == found[0]
    assert next_text(found[1:], pack_of(*lines, texts=apart), nothing, FIRST_DAY) is None
    assert next_text(found, pack_of(*lines, texts=alike), nothing, FIRST_DAY) is None


def test_a_text_read_waits_for_another_day_and_one_skipped_never_comes_back() -> None:
    pack = texts(0, 0, 0, 0)
    found = [Stretch(0, 0, 4, 4), Stretch(1, 0, 9, 9), Stretch(2, 0, 5, 5), Stretch(3, 0, 3, 3)]
    state = derive(
        [
            event(at(1, 9), Read("p", "reading", "t0")),
            event(at(1, 10), Skipped("t1", "another")),
            event(at(1, 11), Skipped("t2", "reads-wrong")),
        ],
        TOKYO,
    )

    assert next_text(found, pack, state, FIRST_DAY) == found[3]
    assert next_text(found, pack, state, FIRST_DAY + timedelta(days=1)) == found[0]


def test_a_text_with_too_few_new_lines_does_not_come_back() -> None:
    lines = [sentence(n, n + 1, n + 2) for n in range(6)]
    pack = pack_of(*lines, texts=[range(6)])
    known = np.ones(len(pack.columns))
    nothing_unknown = np.zeros(len(pack.passages))

    def offered(*read: int) -> Stretch | None:
        state = derive(texts_read(1, read), TOKYO)
        stretches = longest_stretches(known, nothing_unknown, pack, lines_read(state))
        return next_text(stretches, pack, state, FIRST_DAY + timedelta(days=1))

    assert offered(0, 1, 2, 3) is None
    assert offered(0, 1, 2) == Stretch(0, 3, 5, 3)


def test_sources_take_turns_whatever_their_stretches() -> None:
    pack = texts(0, 0, 1, 0)
    found = [Stretch(0, 0, 9, 9), Stretch(1, 0, 8, 8), Stretch(2, 0, 3, 3), Stretch(3, 0, 4, 4)]
    state = derive([event(at(1, 9), Read("p", "reading", "t0"))], TOKYO)

    assert next_text(found, pack, state, FIRST_DAY) == found[2]


def test_a_text_that_comes_back_takes_its_sources_turn() -> None:
    pack = texts(0, 1, 1)
    found = [Stretch(0, 0, 9, 9), Stretch(1, 0, 3, 3), Stretch(2, 0, 4, 4)]
    twice = [event(at(day, 9), Read("p", "reading", "t0")) for day in (1, 2)]
    state = derive([*twice, event(at(2, 10), Read("p", "reading", "t1"))], TOKYO)

    assert next_text(found, pack, state, FIRST_DAY + timedelta(days=2)) == found[2]


def test_a_text_without_english_is_not_offered() -> None:
    pack = replace(texts(0, 0), text_offered=np.array([False, True]))
    found = [Stretch(0, 0, 9, 9), Stretch(1, 0, 3, 3)]
    state = derive([event(at(1, 9), Read("p", "reading", "elsewhere"))], TOKYO)

    assert next_text(found, pack, state, FIRST_DAY) == found[1]


def sentence(*words: int) -> tuple[Column, ...]:
    return tuple(Column(f"w:{word}", None) for word in words)


def test_reading_takes_the_fewest_unknowns_then_the_easiest_and_skips_what_it_may_not_show() -> (
    None
):
    pack = pack_of(
        sentence(1, 2, 3),
        sentence(1, 2, 3, 4),
        sentence(2, 3, 4),
        sentence(1, 2, 3, 4, 5),
        (),
        sentence(3, 4, 5),
        # Fewer words than count in a stretch: never offered on its own.
        sentence(4, 5),
    )
    unknowns = np.array([1.0, 0.0, 0.0, 2.0, 0.0, 0.0, 0.0])
    # The sixth passage is as easy as the easiest, but may not be shown.
    shown = np.array([True, True, True, True, True, False, True])

    assert next_passages(unknowns, pack, set(), shown, 3) == ("p2", "p1", "p0")
    assert next_passages(unknowns, pack, {"p2"}, shown, 3) == ("p1", "p0", "p3")
    assert next_passages(unknowns, pack, {"p0", "p1", "p2", "p3"}, shown, 3) == ()


def test_a_form_with_two_possible_uses_is_one_word_of_a_sentences_three() -> None:
    two_uses = (Column(TOPIC, None), Column(CONTRAST, None))
    pack = pack_of((*two_uses, *sentence(1)), (*two_uses, *sentence(1, 2)))
    # Two words on the page: the form, and the word after it.
    marked = replace(pack, passage_words=np.array([2, 3], dtype=np.int32))

    assert next_passages(np.zeros(2), marked, set(), everywhere(marked), 2) == ("p1",)


def test_a_line_of_a_text_is_not_read_on_its_own() -> None:
    pack = pack_of(sentence(1, 2, 3), sentence(1, 2, 4), sentence(1, 2, 5), texts=[[0, 2]])
    unknowns = np.array([0.0, 1.0, 0.0])

    assert next_passages(unknowns, pack, set(), everywhere(pack), 3) == ("p1",)


# Lines of ten words each, and a line holding only a grammar use.
LINES = pack_of(
    *[tuple(Column(f"w:{line}-{n}", None) for n in range(10)) for line in range(12)],
    (Column(TOPIC, None),),
    grammar={TOPIC},
)
LINES_RANKING = ranking(LINES, TOKYO, everywhere(LINES))
READING = replace(TOKYO, reading_start=30, reading_per_word=2.0, reading_step=0.5)


def left(
    history: list[Event], day: int, settings: Settings = READING, goal: Goal = "reader"
) -> int:
    today = study_day(at(day, 20), settings)
    state = derive(history, settings)
    return words_left(state, LINES, LINES_RANKING, goal, "reading", today, settings)


def texts_read(day: int, *texts: Sequence[int]) -> list[Event]:
    """Each text read on a day, in order, as its lines; a text of one line is a sentence read on
    its own."""
    read: list[Event] = []
    for lines in texts:
        text = None if len(lines) == 1 else f"t{lines[0]}"
        for line in lines:
            when = at(day, 9) + timedelta(minutes=len(read))
            read.append(event(when, Read(f"p{line}", "reading", text)))
    return read


def test_the_days_reading_grows_with_the_words_met_before_it_began() -> None:
    history = [
        event(at(1, 9), Introduced("w:0-0", "new")),
        event(at(1, 9), Introduced(TOPIC, "new")),
        event(at(1, 10), Marked("w:0-1", "known", "import")),
        event(at(2, 9), Introduced("w:0-2", "new")),
    ]

    assert left([], 1) == 30
    assert left(history, 1) == 30
    assert left(history, 2) == 30 + 2 * 2
    assert left(history, 3) == 30 + 3 * 2


def test_words_read_on_the_day_count_it_down_each_line_once_so_that_it_ends() -> None:
    once = texts_read(1, [0, 1])
    twice = [*once, event(at(1, 11), Read("p1", "reading", "t0"))]
    beyond = [*once, *texts_read(1, [2], [3])]

    assert left(once, 1) == 10
    assert left(twice, 1) == 10
    assert left(beyond, 1) == 0


def test_after_a_day_read_past_its_amount_the_next_holds_a_step_more_and_steps_add_up() -> None:
    # The last text was begun before the amount was read: the day was finished, not read past.
    finished = texts_read(1, [0, 1], [2, 3])
    past = [*finished, *texts_read(1, [4])]
    again = [*past, *texts_read(2, [5, 6, 7], [8, 9], [10])]

    assert left(finished, 2) == 30
    assert left(past, 2) == 45
    assert left(again, 3) == round(30 * 1.5 * 1.5)


def test_after_a_day_left_unfinished_or_mostly_skipped_the_next_holds_a_step_less() -> None:
    skips = [event(at(1, 12 + n), Skipped(f"s{n}", "another")) for n in range(2)]
    skipped_more = [*texts_read(1, [0, 1, 2]), *skips]
    # A day with no reading says nothing about how much the learner reads.
    away = [event(at(1, 9), LookedUp("w:0-0", "p0", "", ""))]

    assert left(texts_read(1, [0, 1]), 2) == 15
    assert left(skipped_more, 2) == 15
    assert left(skipped_more[:-1], 2) == 30
    assert left(away, 2) == 30


def test_texts_that_read_wrong_say_nothing_about_how_much_the_learner_reads() -> None:
    wrong = [event(at(1, 12 + n), Skipped(f"s{n}", "reads-wrong")) for n in range(2)]

    assert left([*texts_read(1, [0, 1, 2]), *wrong], 2) == 30
    assert left(wrong, 2) == 30


def test_a_day_whose_due_cards_pass_the_set_number_reads_half_even_once_they_are_reviewed() -> None:
    card = Card(("w:0-0",), None, "recognize").id
    learned = [
        event(at(1, 8), Introduced("w:0-0", "new")),
        event(at(1, 9), Reviewed(card, passed=True, method="self")),
        event(at(2, 9), Reviewed(card, passed=True, method="self")),
    ]
    due = study_day(derive(learned, READING).cards[card].memory.due, READING)
    day = (due - FIRST_DAY).days + 1
    reviewed = [
        *learned,
        event(at(day, 10), Reviewed(card, passed=True, method="self")),
        event(at(day, 11), Marked("w:0-5", "ignored", "hand")),
    ]
    one_due = replace(READING, halving_due=1)
    none_due = replace(READING, halving_due=0)
    unhalved = 30 + 2

    assert left(learned, day, one_due) == unhalved
    assert left(learned, day, none_due) == unhalved // 2
    assert left(reviewed, day, none_due) == unhalved // 2
    assert left(reviewed, day + 1, none_due) == unhalved
    # A halved day is judged by its halved amount: twenty words of sixteen finished it.
    assert left([*reviewed, *texts_read(day, [0, 1])], day + 1, none_due) == unhalved


def test_only_due_cards_the_goal_asks_halve_the_days_reading() -> None:
    """An import brings cards for typing and listening, which a reader is never asked."""
    typed = Card(("w:0-0",), None, "cloze").id
    history = [
        event(at(1, 8), Introduced("w:0-0", "import")),
        event(at(1, 9), Reviewed(typed, passed=True, method="import")),
    ]
    later = 100
    any_due = replace(READING, halving_due=0)
    unhalved = 30 + 2
    assert left(history, later, any_due) == unhalved
    assert left(history, later, any_due, goal="complete") == unhalved // 2

    marked = [*history, event(at(1, 10), Marked("w:0-1", "known", "hand"))]
    assert left(marked, later, any_due) == (30 + 2 * 2) // 2
