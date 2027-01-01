from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from itertools import chain, islice

import numpy as np
from numpy.typing import NDArray

from core.candidates import (
    Ranking,
    first_card,
    in_order,
    is_formation,
    lesson_waits,
    lessons_waiting,
    new_items,
    offered_item,
    showable,
    spellings_waiting,
    unlocked,
)
from core.card_state import CardState
from core.cards import (
    CLOZE,
    FIRST_RUNGS,
    GAP,
    LADDERS,
    NEW_RUNGS,
    RUNGS,
    SPELLING,
    Card,
    Goal,
    ladder,
)
from core.days import next_boundary, study_day
from core.events import Modality
from core.pack import Pack
from core.reading import words_left
from core.settings import Settings
from core.state import State, begun_by_lesson, marked_known, starting, typed_first, waiting
from core.stretches import MOST_UNKNOWNS

LISTENING_GOALS: frozenset[Goal] = frozenset({"listener", "complete"})


@dataclass(frozen=True, slots=True)
class Situation:
    sound: bool = True
    keyboard: bool = True


@dataclass(frozen=True, slots=True)
class Plan:
    # Grammar taught before its reviews: credited from elsewhere, or what such an item builds on
    # (014).
    lessons: tuple[str, ...]
    # The first card of each item already taught so and not asked yet, then of the day's lessons.
    checks: tuple[str, ...]
    # Cards, and among them the typing questions of words at the end of a long interval, each named
    # by its word's `cloze` card (013).
    reviews: tuple[str, ...]
    # Learning steps due later in the study day: shown after everything else.
    later: tuple[str, ...]
    reteach: tuple[str, ...]
    new: tuple[str, ...]
    # Words left in the day's reading, in each modality the goal and situation allow (013).
    reading: Mapping[Modality, int]


def readable_gaps(
    unknown: NDArray[np.float64], pack: Pack, gaps: Mapping[str, str]
) -> frozenset[str]:
    """The words whose gap question can be asked for the first time: at most one thing in its
    sentence is unknown, or the learner could not tell what is missing (013). The word itself is
    known by the time it is asked."""
    return frozenset(
        word for word, line in gaps.items() if unknown[pack.passage_index[line]] < MOST_UNKNOWNS
    )


def plan(
    state: State,
    pack: Pack,
    ranking: Ranking,
    goal: Goal,
    situation: Situation,
    settings: Settings,
    now: datetime,
    began: State,
    readable: Collection[str],
) -> Plan:
    """`began` is the state as the study day began, and `readable` names the words whose gap
    question the learner could read then. New goes by both, since the day's reviews and its own
    pages would otherwise change what it holds."""
    today = study_day(now, settings)
    reteach = _reteach(state, ranking)
    lessons = lessons_waiting(state, ranking)[: _lessons_left(state, ranking, today, settings)]
    reviews, later = _reviews(state, ranking, goal, situation, settings, now)

    modalities: list[Modality] = ["reading"]
    if goal in LISTENING_GOALS and situation.sound:
        modalities.append("listening")
    reading: dict[Modality, int] = {
        m: words_left(state, pack, ranking, goal, m, today, settings) for m in modalities
    }

    return Plan(
        lessons=tuple(lessons),
        checks=_checks(state, lessons, ranking),
        reviews=reviews,
        later=later,
        reteach=tuple(reteach),
        new=_new(
            state,
            ranking,
            goal,
            situation,
            settings,
            now,
            began,
            readable,
            reteach=reteach,
            lessons=len(lessons),
        ),
        reading=reading,
    )


def _reteach(state: State, ranking: Ranking) -> list[str]:
    suspended = (Card.parse(card).items for card, held in state.cards.items() if held.suspended)
    items = {item for items in suspended for item in items}
    return sorted(item for item in items if not lesson_waits(item, state, ranking))


def _lessons_left(state: State, ranking: Ranking, today: date, settings: Settings) -> int:
    """Grammar lessons the study day still has room for: those that come before reviews take it
    first, and new grammar what they leave (014)."""
    most = max(settings.lessons_per_day, settings.grammar_cap)
    read = sum(
        lesson.day == today and lesson.reason in ("new", "lesson") and item in ranking.grammar
        for item, lesson in state.taught.items()
    )
    return max(0, most - read)


def _checks(state: State, lessons: list[str], ranking: Ranking) -> tuple[str, ...]:
    """The questions that follow the lessons; a formation has none."""
    read = [
        first_card(item, state, ranking)
        for item, lesson in state.taught.items()
        if lesson.reason == "lesson" and item not in state.marks
    ]
    to_read = [first_card(item, state, ranking) for item in lessons]
    unasked = [card for card in read if card is not None and card.id not in state.cards]
    return tuple(card.id for card in (*unasked, *to_read) if card is not None)


def _new(
    state: State,
    ranking: Ranking,
    goal: Goal,
    situation: Situation,
    settings: Settings,
    now: datetime,
    began: State,
    readable: Collection[str],
    *,
    reteach: Collection[str],
    lessons: int,
) -> tuple[str, ...]:
    """New items and other spellings of known words spend the new budget; rungs that unlocked get an
    equal allowance of their own, so a goal with more rungs adds cards without slowing the pace of
    new words. New grammar also spends the grammar cap, that from N3 on a smaller one within it, and
    the lessons left of the day's."""
    today = study_day(now, settings)
    learned_today = [
        card
        for card, held in ((Card.parse(id), held) for id, held in state.cards.items())
        if held.learned == today
        and card.id not in state.begun_by_miss
        and not begun_by_lesson(card, state)
        and not marked_known(card, state)
    ]
    formations_today = [
        item
        for item, lesson in state.taught.items()
        if lesson.day == today and lesson.reason == "new" and is_formation(item, ranking)
    ]
    started = Counter(card.rung in NEW_RUNGS for card in learned_today)
    # What is taught again keeps its place once its page was read. What was marked known and missed
    # today has one already, by that answer.
    retaught = {
        item
        for item, page in state.taught.items()
        if page.day == today and page.reason == "reteach"
    }
    answered = {item for card in learned_today if card.rung in NEW_RUNGS for item in card.items}
    reteaching = len({*reteach, *retaught} - answered)
    later_rungs = any(len(ladder(kind, goal)) > 1 for kind in LADDERS)
    budget = settings.new_budget - started[True] - len(formations_today) - reteaching
    rungs_left = settings.new_budget - started[False] if later_rungs else 0
    grammar_started = [
        *formations_today,
        *(
            card.items[0]
            for card in learned_today
            if card.rung in FIRST_RUNGS and card.items[0] in ranking.grammar
        ),
    ]
    grammar_left = max(0, settings.grammar_cap - len(grammar_started))
    advanced_started = sum(item in ranking.advanced for item in grammar_started)
    advanced_left = max(0, settings.advanced_grammar_cap - advanced_started)
    lessons_left = _lessons_left(state, ranking, today, settings) - lessons
    chosen_started = sum(
        card.rung in FIRST_RUNGS and card.items[0] in state.chosen for card in learned_today
    )

    chosen = _chosen(state, ranking, today, settings.chosen_per_day - chosen_started)
    ranked = (
        offer
        for offer in new_items(state, began, ranking)
        if offer not in chosen and state.unchosen.get(offered_item(offer, ranking)) != today
    )
    rested = _rested(state, today, settings)
    carrying = _coming(state, now, settings, lambda card: card.rung in FIRST_RUNGS)
    practice = [
        card
        for card in unlocked(state, ranking, goal)
        if _comes_now(Card.parse(card), situation, readable, carrying, rested)
    ]
    practice = in_order(practice, ranking)[: max(0, rungs_left)]

    in_goal = {rung.name for rung in RUNGS.values() if goal in rung.goals}
    due_today = _coming(
        state, now, settings, lambda card: card.rung in in_goal and showable(card, ranking)
    )
    asked_today = due_today | {item for card in practice for item in Card.parse(card).items}
    spellings_started = sum(card.rung == SPELLING for card in learned_today)
    spellings = _other_spellings(state, ranking, settings, asked_today, rested, spellings_started)
    ahead = [*chosen, *spellings]
    new: list[str] = []
    for offer in chain(ahead, ranked):
        if len(new) >= budget:
            break
        item = offered_item(offer, ranking)
        grammar, advanced = item in ranking.grammar, item in ranking.advanced
        lesson = grammar and item not in state.introduced
        if (
            (grammar and grammar_left == 0)
            or (advanced and advanced_left == 0)
            or (lesson and lessons_left == 0)
            or not (is_formation(offer, ranking) or _possible(offer, situation))
        ):
            continue
        new.append(offer)
        grammar_left -= grammar
        advanced_left -= advanced
        lessons_left -= lesson

    by_rank = in_order({*new, *practice}.difference(ahead), ranking)
    return (*(offer for offer in ahead if offer in new), *by_rank)


def _comes_now(
    card: Card,
    situation: Situation,
    readable: Collection[str],
    carrying: Collection[str],
    rested: Callable[[str, str], bool],
) -> bool:
    """A rung that unlocked waits as its item's other cards do, and a word's first gap question
    until it can be read."""
    gap_waits = any(item in carrying or item not in readable for item in card.items)
    return (
        _possible(card.id, situation)
        and not (card.rung == GAP and gap_waits)
        and all(rested(item, card.id) for item in card.items)
    )


def _other_spellings(
    state: State,
    ranking: Ranking,
    settings: Settings,
    asked_today: Collection[str],
    rested: Callable[[str, str], bool],
    started: int,
) -> list[str]:
    """Those the day still takes up. A word that was asked lately, or is to be today, lets its
    other spelling wait."""
    ready = (
        card.id
        for card in spellings_waiting(state, ranking, settings)
        if all(item not in asked_today and rested(item, card.id) for item in card.items)
    )
    most = min(settings.spellings_per_day, settings.new_budget // 2)
    return [*islice(ready, max(0, most - started))]


def _chosen(state: State, ranking: Ranking, today: date, room: int) -> list[str]:
    """First cards of words chosen with Learn this on an earlier study day, in the order chosen,
    as many as the day has room for: they come first among new words, and need no sentence of the
    library's (009)."""
    cards: list[str] = []
    for item in waiting(state):
        if len(cards) >= room:
            break
        earlier = state.chosen[item].day < today
        first = first_card(item, state, ranking)
        if earlier and item in ranking.choosable and first is not None:
            cards.append(first.id)
    return cards


def _possible(card: str, situation: Situation) -> bool:
    rung = RUNGS[Card.parse(card).rung]
    return (situation.sound or not rung.needs_sound) and (
        situation.keyboard or not rung.needs_keyboard
    )


def _rested(state: State, today: date, settings: Settings) -> Callable[[str, str], bool]:
    """Whether a card may be asked for all its item's other cards say: after any answer on an
    item, its other cards wait the set spacing (013)."""
    latest = {
        item: (typed.at, Card((item,), None, CLOZE).id) for item, typed in state.typed.items()
    }
    for card_id, held in state.cards.items():
        for item in Card.parse(card_id).items:
            if item not in latest or held.asked > latest[item][0]:
                latest[item] = (held.asked, card_id)
    spacing = timedelta(days=settings.spacing_days)

    def rested(item: str, card_id: str) -> bool:
        if item not in latest:
            return True
        asked, asked_card = latest[item]
        return asked_card == card_id or study_day(asked, settings) + spacing <= today

    return rested


def _coming(
    state: State, now: datetime, settings: Settings, counts: Callable[[Card], bool]
) -> frozenset[str]:
    """Items that one of the cards that count is about to ask or teach again."""
    today, end_of_day = study_day(now, settings), next_boundary(now, settings)

    def coming(card: Card, held: CardState) -> bool:
        looked_up = state.made_due.get(card.subject, date.max) <= today
        return held.suspended or looked_up or held.due < end_of_day

    cards = ((Card.parse(card_id), held) for card_id, held in state.cards.items())
    return frozenset(
        item for card, held in cards if counts(card) and coming(card, held) for item in card.items
    )


def _reviews(
    state: State,
    ranking: Ranking,
    goal: Goal,
    situation: Situation,
    settings: Settings,
    now: datetime,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Cards due now, then learning steps due later in the study day."""
    today = study_day(now, settings)
    end_of_day = next_boundary(now, settings)
    rested = _rested(state, today, settings)
    # The answer to a word's first card counts for its gap card too, which would otherwise ask the
    # same word twice (013).
    carrying = _coming(state, now, settings, lambda card: card.rung in FIRST_RUNGS)
    typed_today = sum(study_day(typed.at, settings) == today for typed in state.typed.values())

    # The cap limits reviews of learned cards. Same-day learning steps are never capped, or
    # reaching the cap would leave just-learned words half taught; a step left from an earlier
    # study day is overdue like any other card.
    reviewed_today = typed_today + sum(
        study_day(held.asked, settings) == today and held.learned < today
        for held in state.cards.values()
    )
    steps: list[tuple[datetime, str]] = []
    # A look-up's first, then words the learner chose, which the library may hardly have, then by
    # how common the item is (009).
    due: list[tuple[bool, bool, float, str]] = []

    def place(items: Iterable[str]) -> tuple[bool, float]:
        chosen = any(item in state.chosen for item in items)
        return not chosen, -max(ranking.frequency.get(item, 0) for item in items)

    to_type: set[str] = set()
    for card_id, held in state.cards.items():
        card = Card.parse(card_id)
        # Cards outside the goal, such as imported ones, are kept but not reviewed (013). Cards
        # the situation rules out, with nothing to show, that the first card answers for, or whose
        # lesson has yet to come, wait.
        if (
            held.suspended
            or goal not in RUNGS[card.rung].goals
            or not _possible(card_id, situation)
            or not showable(card, ranking)
            or (card.rung == GAP and not carrying.isdisjoint(card.items))
            or any(lesson_waits(item, state, ranking) for item in card.items)
        ):
            continue
        if held.due < end_of_day and typed_first(
            card, held, state.made_due, state.typed, ranking.gaps.keys(), today, settings
        ):
            to_type.update(card.items)
            continue

        made_due = card.rung in NEW_RUNGS and state.made_due.get(card.subject, date.max) <= today
        scheduled = held.due < end_of_day and all(rested(i, card_id) for i in card.items)
        stepping = held.memory.phase != "review" and study_day(held.due, settings) == today
        if scheduled and stepping:
            steps.append((held.due, card_id))
        elif made_due or scheduled:
            due.append((not made_due, *place(card.items), card_id))

    # Every device the app runs on can type, so no situation rules a typing question out.
    by_place = sorted(to_type, key=lambda item: (*place((item,)), item))
    asked = ((item, Card((item,), None, CLOZE).id) for item in by_place)
    ready = [(True, *place((item,)), card_id) for item, card_id in asked if rested(item, card_id)]
    due += ready[: max(0, settings.typed_per_day - typed_today)]

    # A marked item's first card comes due from its starting memory (013, 014). It comes the
    # next study day if a lookup made it due or a mark it builds on was withdrawn.
    first_held = {
        item
        for card in map(Card.parse, state.cards)
        if card.rung in FIRST_RUNGS
        for item in card.items
    }
    for item, mark in state.marks.items():
        card = first_card(item, state, ranking)
        if (
            mark.status != "known"
            or card is None
            or item in first_held
            or lesson_waits(item, state, ranking)
            or not showable(card, ranking)
        ):
            continue
        grammar = ranking.grammar.get(item)
        prerequisites = () if grammar is None else grammar.prerequisites
        made_due = state.made_due.get(item, date.max) <= today or any(
            state.withdrawn.get(p, date.max) < today for p in prerequisites
        )
        scheduled = starting(item, mark, settings).memory.due < end_of_day
        if made_due or scheduled:
            due.append((not made_due, *place((item,)), card.id))

    # A learning step comes once due, so a just-learned card returns with other cards between.
    # One due later in the day waits until the rest is done, then comes early rather than
    # leaving the learner waiting.
    steps.sort()
    due.sort()
    capped = due[: max(0, settings.review_cap - reviewed_today)]
    reviews = tuple(card for at, card in steps if at <= now) + tuple(c for *_, c in capped)
    return reviews, tuple(card for at, card in steps if at > now)
