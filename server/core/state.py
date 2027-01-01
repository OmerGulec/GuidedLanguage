import hashlib
from collections import Counter
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import Literal, assert_never

from core.card_state import CardState, Typed, answered, earned_interval, waits_for_typing
from core.cards import (
    ASKED_BY_ALL,
    CLOZE,
    FIRST_RUNGS,
    GAP,
    NEW_RUNGS,
    RECOGNIZE,
    RUNGS,
    SPELLING,
    Card,
    Goal,
)
from core.days import end_of, study_day
from core.events import (
    NOT_TOLD,
    Chosen,
    Event,
    Exercised,
    Introduced,
    LookedUp,
    Marked,
    Missed,
    Modality,
    Read,
    Retracted,
    Reviewed,
    Skipped,
    SkipReason,
    Unchosen,
)
from core.memory import Memory, review
from core.settings import Settings

# Midway on the scheduler's 1 to 10 difficulty scale, for memories that never had a review.
STARTING_DIFFICULTY = 5.0
# Marks nobody has checked: their first review comes sooner (014).
DOUBTFUL = frozenset({"hand", "course", "lesson"})
# How many of an item's answers are kept, to say how often it was missed lately.
LAST_ANSWERS = 10


# Cards due on a study day, by rung; under None, first cards of items marked known and never asked.
type Due = Mapping[str | None, int]


@dataclass(frozen=True, slots=True)
class Mark:
    status: Literal["known", "ignored"]
    at: datetime
    reason: Literal["hand", "placement", "course", "import", "lesson"]
    # The spelling the learner says they know the word in, where it was told.
    spelling: str | None = NOT_TOLD


@dataclass(frozen=True, slots=True)
class Taught:
    """The last time an item's page came up here, read or skipped."""

    day: date
    reason: Literal["new", "reteach", "explanation", "lesson", "skipped"]


@dataclass(frozen=True, slots=True)
class Choice:
    """A word chosen with Learn this, with what was last said of it (009)."""

    # The study day it was first chosen on.
    day: date
    passage: str | None
    spelling: str | None
    sentence: str | None
    meaning: str | None
    source: str | None


@dataclass(frozen=True, slots=True)
class Answers:
    """How an item's last answers went, here or in the app they were imported from."""

    # Oldest first, at most LAST_ANSWERS.
    passed: tuple[bool, ...]
    # When the last was given.
    at: datetime

    @property
    def missed(self) -> int:
        return self.passed.count(False)


@dataclass(frozen=True, slots=True)
class Skip:
    day: date
    reason: SkipReason


@dataclass(frozen=True, slots=True)
class State:
    introduced: Mapping[str, datetime]
    marks: Mapping[str, Mark]
    cards: Mapping[str, CardState]
    # What a lookup, miss or failed exercise made due on a study day: first cards and those of
    # other spellings by their subject, an item marked known and never asked by its id.
    made_due: Mapping[str, date]
    # The study day each passage was last read on.
    read: Mapping[Modality, Mapping[str, date]]
    # The study day each text was last read in.
    texts_read: Mapping[Modality, Mapping[str, date]]
    # Texts skipped, never to be offered again.
    skipped: Mapping[str, Skip]
    # Items whose mark a failed first review withdrew, by study day (014).
    withdrawn: Mapping[str, date]
    # The passages each item has shown, oldest first, each once (013).
    shown: Mapping[str, tuple[str, ...]]
    # Every passage read, in order, with its study day: the day's reading counts them (013).
    reads: tuple[tuple[date, Read], ...]
    # The cards due as each study day began, among days with events: those a goal asks halve the
    # day's reading past a set number (013).
    due: Mapping[date, Due]
    # Words chosen with Learn this, in the order chosen (009).
    chosen: Mapping[str, Choice]
    # The study day each word that was chosen was last taken back on, when it is not to come after
    # all.
    unchosen: Mapping[str, date]
    # Items whose page came up here, in the order they first did.
    taught: Mapping[str, Taught]
    # Of the cards every goal asks, so an import's typing and listening do not count; a lesson,
    # which begins the item's card anew, leaves them (014).
    answers: Mapping[str, Answers]
    # How each word typed into its sentence last went (013).
    typed: Mapping[str, Typed]
    # Cards that a miss in a text began, which the learner practises and never met as new.
    begun_by_miss: Set[str]


NOTHING_READ: Mapping[Modality, Mapping[str, date]] = {"reading": {}, "listening": {}}
EMPTY = State(
    {}, {}, {}, {}, NOTHING_READ, NOTHING_READ, {}, {}, {}, (), {}, {}, {}, {}, {}, {}, frozenset()
)


def derive(events: Iterable[Event], settings: Settings, gaps: Set[str] = frozenset()) -> State:
    """Everything a learner's events say of them. `gaps` names the words that have a sentence to be
    typed into, which a word away for long must be (013)."""
    unique = {event.id: event for event in events}
    retracted: set[str] = set()
    for event in unique.values():
        match event.payload:
            case Retracted(event=target):
                retracted.add(target)
            case _:
                pass
    kept = (e for e in unique.values() if e.id not in retracted)
    return advance(EMPTY, kept, settings, gaps)


def advance(
    state: State, events: Iterable[Event], settings: Settings, gaps: Set[str] = frozenset()
) -> State:
    """Continue a state with events that all come after its history; derive handles the rest."""
    introduced = dict(state.introduced)
    marks = dict(state.marks)
    cards = dict(state.cards)
    made_due = dict(state.made_due)
    read: dict[Modality, dict[str, date]] = {m: dict(p) for m, p in state.read.items()}
    texts_read: dict[Modality, dict[str, date]] = {m: dict(t) for m, t in state.texts_read.items()}
    skipped = dict(state.skipped)
    withdrawn = dict(state.withdrawn)
    shown = dict(state.shown)
    reads = list(state.reads)
    due = dict(state.due)
    chosen = dict(state.chosen)
    unchosen = dict(state.unchosen)
    taught = dict(state.taught)
    answers = dict(state.answers)
    typed = dict(state.typed)
    begun_by_miss = set(state.begun_by_miss)

    def longest(card: Card, event: Event) -> timedelta | None:
        """The most a card may be away after an answer. Only words are held to it, and only by
        answers given here since they are: an import, or an older app, set its date without."""
        imported = isinstance(event.payload, Reviewed) and event.payload.method == "import"
        if card.rung != RECOGNIZE or imported or not event.limits_intervals:
            return None
        item, held = card.items[0], cards.get(card.id)
        return earned_interval(
            item, typed.get(item), None if held is None else held.asked, gaps, settings
        )

    for event in sorted(events, key=lambda e: (e.at, e.id)):
        day = study_day(event.at, settings)
        # An undo leaves the state as if the event undone never happened.
        if day not in due and not isinstance(event.payload, Retracted):
            due[day] = due_cards(cards, marks, made_due, typed, gaps, day, settings)
        match event.payload:
            case Introduced(item=item, reason=reason, passage=passage):
                introduced.setdefault(item, event.at)
                _record_shown(shown, (item,), passage)
                if reason == "lesson" and item not in taught:
                    _begin_anew(item, cards, marks, made_due)
                if reason != "import":
                    taught[item] = Taught(day, reason)
                if reason == "reteach":
                    made_due.update(dict.fromkeys(_asked_again(item, cards), day))
                    for card, held in cards.items():
                        if item in Card.parse(card).items:
                            cards[card] = replace(held, lapses=0, suspended=False)
            case Reviewed(card=card, passed=passed, method="typed", passage=passage) if (
                Card.parse(card).rung == CLOZE
            ):
                items = Card.parse(card).items
                _record_shown(shown, items, passage)
                typed.update(dict.fromkeys(items, Typed(event.at, passed)))
            case Reviewed(card=card, passed=passed, passage=passage):
                parsed, first_answer = Card.parse(card), card not in cards
                _record_shown(shown, parsed.items, passage)
                if parsed.rung in ASKED_BY_ALL:
                    _record_answer(answers, parsed.items, passed, event.at)
                marked = _marked_item(card, marks) if first_answer else None
                if marked is not None and not passed:
                    # A failed first review refutes the mark: memory restarts from real reviews
                    # and the item is re-taught, as a suspended one is (014).
                    del marks[marked]
                    withdrawn[marked] = day
                    fresh = answered(None, passed, event.at, settings)
                    cards[card] = replace(fresh, suspended=True)
                elif parsed.rung == GAP and first_answer:
                    start = _spelling_memory(parsed.items[0], cards, marks, settings)
                    cards[card] = answered(None, passed, event.at, settings, start)
                else:
                    start = None if marked is None else starting(marked, marks[marked], settings)
                    cards[card] = answered(
                        cards.get(card) or start,
                        passed,
                        event.at,
                        settings,
                        longest_interval=longest(parsed, event),
                    )
                _carry(parsed, passed, cards, event.at, settings)
                if parsed.rung in NEW_RUNGS:
                    made_due.pop(parsed.subject, None)
                if parsed.rung in FIRST_RUNGS and first_answer:
                    for item in parsed.items:
                        made_due.pop(item, None)
            case Missed(item=item, spelling=spelling) if _is_another(spelling, item, cards, marks):
                # Asked from now on; of the word itself it says nothing.
                card = Card((item,), spelling, SPELLING).id
                cards[card] = answered(None, False, event.at, settings)
                begun_by_miss.add(card)
            case LookedUp(item=item, spelling=spelling) if _is_another(
                spelling, item, cards, marks
            ):
                pass
            case Missed(item=item, spelling=spelling) if _first_cards(item, cards):
                # The learner says they did not know it, which a look-up alone does not say.
                missed = [Card.parse(card) for card in _cards_in(spelling, item, cards)]
                if any(card.rung in FIRST_RUNGS for card in missed):
                    _record_answer(answers, (item,), False, event.at)
                for parsed in missed:
                    cards[parsed.id] = answered(
                        cards[parsed.id],
                        False,
                        event.at,
                        settings,
                        longest_interval=longest(parsed, event),
                    )
                    _carry(parsed, False, cards, event.at, settings)
            case LookedUp(item=item, spelling=spelling) if _first_cards(item, cards):
                for card in _cards_in(spelling, item, cards):
                    made_due[Card.parse(card).subject] = day + timedelta(days=1)
            case LookedUp(item=item) | Missed(item=item):
                made_due[item] = day + timedelta(days=1)
            case Exercised(passed=False, items=items):
                for item in items:
                    made_due.update(dict.fromkeys(_asked_by(item, cards), day + timedelta(days=1)))
            case Marked(item=item, status=status, reason=reason, spelling=spelling):
                if reason == "lesson" and item not in taught:
                    _begin_anew(item, cards, marks, made_due)
                    taught[item] = Taught(day, "skipped")
                if status == "unknown":
                    marks.pop(item, None)
                else:
                    marks[item] = Mark(status, event.at, reason, spelling)
            case Read(passage=passage, modality=modality, text=text) as payload:
                read[modality][passage] = day
                if text is not None:
                    texts_read[modality][text] = day
                reads.append((day, payload))
            case Skipped(text=text, reason=reason):
                skipped[text] = Skip(day, reason)
            case Chosen(item=item, passage=passage) if item in chosen and passage not in (
                None,
                chosen[item].passage,
            ):
                # Learn this on a page opened before the word was chosen: what was told stands.
                pass
            case Chosen(item=item) as said if item in chosen or (
                item not in introduced and item not in marks
            ):
                first = chosen[item].day if item in chosen else day
                unchosen.pop(item, None)
                chosen[item] = Choice(
                    first, said.passage, said.spelling, said.sentence, said.meaning, said.source
                )
            case Unchosen(item=item) if item in chosen and not _first_cards(item, cards):
                # As if it had never been chosen, nor its page seen.
                del chosen[item]
                unchosen[item] = day
                introduced.pop(item, None)
                taught.pop(item, None)
            case Exercised() | Chosen() | Unchosen() | Retracted():
                pass
            case _:
                assert_never(event.payload)

    return State(
        introduced,
        marks,
        cards,
        made_due,
        read,
        texts_read,
        skipped,
        withdrawn,
        shown,
        tuple(reads),
        due,
        chosen,
        unchosen,
        taught,
        answers,
        typed,
        frozenset(begun_by_miss),
    )


def waiting(state: State) -> list[str]:
    """Words chosen with Learn this whose cards have not begun, in the order chosen (009)."""
    learned = {item for card in state.cards for item in Card.parse(card).items}
    return [item for item in state.chosen if item not in learned and item not in state.marks]


def begun_by_lesson(card: Card, state: State) -> bool:
    """Whether this is the first card of grammar taught in Lessons, and so no new item's (014)."""
    if card.rung not in FIRST_RUNGS:
        return False
    lessons = (state.taught.get(item) for item in card.items)
    return any(lesson is not None and lesson.reason == "lesson" for lesson in lessons)


def marked_known(card: Card, state: State) -> bool:
    """Whether this is the first card of an item the learner says they know, so that its first
    answer checks that and learns nothing new (014). One that fails withdraws the mark."""
    marks = (state.marks.get(item) for item in card.items)
    return card.rung in FIRST_RUNGS and any(m is not None and m.status == "known" for m in marks)


def typed_first(
    card: Card,
    held: CardState,
    made_due: Mapping[str, date],
    typed: Mapping[str, Typed],
    gaps: Set[str],
    day: date,
    settings: Settings,
) -> bool:
    """Whether a due card waits until its word is typed into its sentence. A look-up brings a card
    at once."""
    item = card.items[0]
    return (
        card.rung == RECOGNIZE
        and item in gaps
        and made_due.get(card.subject, date.max) > day
        and waits_for_typing(held, typed.get(item), day, settings)
    )


def due_cards(
    cards: Mapping[str, CardState],
    marks: Mapping[str, Mark],
    made_due: Mapping[str, date],
    typed: Mapping[str, Typed],
    gaps: Set[str],
    day: date,
    settings: Settings,
) -> Due:
    """The cards due on a study day as things stand: those scheduled for it and not suspended,
    first cards a lookup made due, and first cards of items marked known whose starting memory
    falls due (013). Cards every goal rules out, such as imported ones, are among them. Of the
    words to be typed before their cards, as many count as a day has typed."""
    end = end_of(day, settings)
    held_first: set[str] = set()
    to_type: set[str] = set()
    due: Counter[str | None] = Counter()
    for id, held in cards.items():
        card = Card.parse(id)
        first = card.rung in FIRST_RUNGS
        if first:
            held_first.update(card.items)
        looked_up = card.rung in NEW_RUNGS and made_due.get(card.subject, date.max) <= day
        if held.suspended or not (held.due < end or looked_up):
            continue
        if typed_first(card, held, made_due, typed, gaps, day, settings):
            to_type.update(card.items)
        else:
            due[card.rung] += 1
    due[RECOGNIZE] += min(len(to_type), settings.typed_per_day)

    for item, mark in marks.items():
        if mark.status == "known" and item not in held_first:
            looked_up = made_due.get(item, date.max) <= day
            if looked_up or starting(item, mark, settings).memory.due < end:
                due[None] += 1
    return due


def due_on(day: date, state: State, gaps: Set[str], settings: Settings) -> Due:
    return due_cards(state.cards, state.marks, state.made_due, state.typed, gaps, day, settings)


def asked(due: Due, goal: Goal) -> int:
    """How many due cards the goal asks. Every goal has the first rung of what can be marked."""
    return sum(n for rung, n in due.items() if rung is None or goal in RUNGS[rung].goals)


def _begin_anew(
    item: str,
    cards: dict[str, CardState],
    marks: dict[str, Mark],
    made_due: dict[str, date],
) -> None:
    """Drop what an item was credited with once its lesson has come up. Kept, answers from years ago
    would make a pass minutes after the lesson count as recall over all that time, and the card
    would not come back for years (014)."""
    for card in [card for card in cards if item in Card.parse(card).items]:
        del cards[card]
    marks.pop(item, None)
    made_due.pop(item, None)


def _first_cards(item: str, cards: Mapping[str, CardState]) -> list[str]:
    return [
        card
        for card in cards
        if (parsed := Card.parse(card)).rung in FIRST_RUNGS and item in parsed.items
    ]


def _cards_in(spelling: str | None, item: str, cards: Mapping[str, CardState]) -> list[str]:
    """The cards that ask an item in the spelling a learner stopped at. A word is known in kana
    through any first card, so where none asks it in kana, or the spelling was not told, those
    stand for it (013)."""
    own = [Card((item,), spelling, rung).id for rung in NEW_RUNGS]
    return [card for card in own if card in cards] or _first_cards(item, cards)


def _is_another(
    spelling: str | None, item: str, cards: Mapping[str, CardState], marks: Mapping[str, Mark]
) -> bool:
    """Whether a learner stopped at a known word in a kanji spelling they are neither asked it in
    nor marked it known in."""
    if spelling is None or spelling == NOT_TOLD:
        return False
    if any(Card((item,), spelling, rung).id in cards for rung in NEW_RUNGS):
        return False
    if _first_cards(item, cards):
        return True
    mark = marks.get(item)
    return mark is not None and mark.status == "known" and mark.spelling not in (NOT_TOLD, spelling)


def _asked_by(item: str, cards: Mapping[str, CardState]) -> list[str]:
    """The subjects of an item's first cards; of one never asked, the item."""
    return [Card.parse(card).subject for card in _first_cards(item, cards)] or [item]


def _asked_again(item: str, cards: Mapping[str, CardState]) -> list[str]:
    """The subjects a re-taught item is asked by next: those missed so often that its page came
    up, or its first cards where only a later one was."""
    missed = [Card.parse(id) for id, held in cards.items() if held.suspended]
    subjects = [c.subject for c in missed if c.rung in NEW_RUNGS and item in c.items]
    return subjects or _asked_by(item, cards)


def _carry(
    card: Card, passed: bool, cards: dict[str, CardState], at: datetime, settings: Settings
) -> None:
    """An answer from a word's spelling counts for its gap card too: who can read the word and
    say what it means can mostly find it from its meaning. The other way round does not hold
    (013)."""
    if card.rung != RECOGNIZE:
        return
    gap = Card(card.items, None, GAP).id
    if (held := cards.get(gap)) is not None:
        cards[gap] = replace(held, memory=review(held.memory, passed, at, settings))


def _spelling_memory(
    item: str, cards: Mapping[str, CardState], marks: Mapping[str, Mark], settings: Settings
) -> Memory | None:
    """What a word's gap card starts from: the best memory of its spellings, or of its mark."""
    held = [cards[card].memory for card in _first_cards(item, cards)]
    if held:
        return max(held, key=lambda memory: memory.stability)
    mark = marks.get(item)
    if mark is None or mark.status != "known":
        return None
    return starting(item, mark, settings).memory


def _record_shown(
    shown: dict[str, tuple[str, ...]], items: Iterable[str], passage: str | None
) -> None:
    """Move the passage to the end of each item's list, so the front is what was seen longest
    ago."""
    if passage is None:
        return
    for item in items:
        shown[item] = (*(p for p in shown.get(item, ()) if p != passage), passage)


def _record_answer(
    answers: dict[str, Answers], items: Iterable[str], passed: bool, at: datetime
) -> None:
    """Answers to several cards of an item at one moment are one answer to it, right if all were:
    the learner said once that they forgot it, or an import knows only the day."""
    for item in items:
        last = answers.get(item)
        if last is None:
            given = (passed,)
        elif last.at == at:
            given = (*last.passed[:-1], last.passed[-1] and passed)
        else:
            given = (*last.passed, passed)
        answers[item] = Answers(given[-LAST_ANSWERS:], at)


def starting(item: str, mark: Mark, settings: Settings) -> CardState:
    """The memory of a first rung whose item was marked known: as if learned long ago. A mark
    nobody has checked keeps that memory but comes up for review within a few weeks (014)."""
    digest = hashlib.sha256(item.encode()).digest()
    place = int.from_bytes(digest[:4]) / 2**32
    stability = settings.marked_stability_days + place * settings.marked_spread_days
    wait = place * settings.doubtful_review_days if mark.reason in DOUBTFUL else stability
    memory = Memory(
        stability=stability,
        difficulty=STARTING_DIFFICULTY,
        phase="review",
        step=None,
        due=mark.at + timedelta(days=wait),
        last_review=mark.at,
    )
    learned = study_day(mark.at, settings)
    return CardState(
        memory, mark.at, learned, graduated=True, passed=True, lapses=0, suspended=False
    )


def _marked_item(card: str, marks: Mapping[str, Mark]) -> str | None:
    """The item whose mark known gives this first rung its starting memory."""
    parsed = Card.parse(card)
    if parsed.rung not in FIRST_RUNGS:
        return None
    for item in parsed.items:
        mark = marks.get(item)
        if mark is not None and mark.status == "known":
            return item
    return None
