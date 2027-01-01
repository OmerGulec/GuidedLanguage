from collections.abc import Iterable, Iterator, Mapping, Sequence, Set
from dataclasses import dataclass, field
from functools import cache

import numpy as np
from numpy.typing import NDArray

from core.card_state import CardState
from core.cards import GAP, LADDERS, RECOGNIZE, SPELLING, Card, Goal, Rung, ladder
from core.events import NOT_TOLD
from core.pack import Column, GrammarItem, Pack
from core.passages import exemplified
from core.settings import Settings
from core.state import State, begun_by_lesson


@dataclass(frozen=True, slots=True)
class OtherSpelling:
    """A spelling, other than the most common, that a word is asked in too."""

    item: str
    spelling: str
    # Whether a word not met yet begins with it instead.
    first: bool


@dataclass(frozen=True, slots=True)
class Authored:
    """What was written ahead of time for the course, and decides what it teaches when."""

    # The words with a page.
    pages: Set[str] = frozenset()
    # The passage each gap question takes its word out of; no other word is asked one.
    gaps: Mapping[str, str] = field(default_factory=dict[str, str])
    other_spellings: Sequence[OtherSpelling] = ()
    # Grammar from N3 on, of which a day teaches less.
    advanced: Set[str] = frozenset()


NOTHING_AUTHORED = Authored()


@dataclass(frozen=True, slots=True, eq=False)
class Ranking:
    # Passages holding the item: a word counts each passage once, a grammar use by its highest
    # probability there (009).
    frequency: Mapping[str, float]
    # Frequency over effort; formations and systems take the rank of their best dependent.
    rank: Mapping[str, float]
    # Each word's most common spelling in the library, None for a sound spelling. One in Latin
    # letters only where the word has no other.
    spellings: Mapping[str, str | None]
    # The spelling a word not met yet begins with, where that is another (004).
    first_spellings: Mapping[str, str]
    # The other spellings words are asked in, in the order they are taken up.
    other_spellings: tuple[OtherSpelling, ...]
    grammar: Mapping[str, GrammarItem]
    # The items that can be taught: those an eligible passage shows, since nothing is taught
    # without an example, but for words the dictionary lacks, which have no meaning, and those in
    # Latin letters, which every learner reads.
    teachable: frozenset[str]
    # The words that can be learned once a learner chooses them: any that has a meaning, whether or
    # not the library holds it.
    choosable: Set[str]
    # Every ranked item in the order it is taught in (009), and the place of each in it.
    order: tuple[str, ...]
    place: Mapping[str, int]
    # The passage of each gap question, by its word.
    gaps: Mapping[str, str]
    advanced: Set[str]


def ranking(
    pack: Pack,
    settings: Settings,
    eligible: NDArray[np.bool_],
    authored: Authored = NOTHING_AUTHORED,
    choosable: Set[str] | None = None,
) -> Ranking:
    """Eligible passages are those the shell may show: translated, and allowed by their
    source's display policy. Without the words of a dictionary, those that can be taught can be
    chosen."""
    items = sorted({column.item for column in pack.columns})
    index = {item: i for i, item in enumerate(items)}
    item_of_column = np.array([index[c.item] for c in pack.columns], dtype=np.int64)
    in_grammar = np.array([item in pack.grammar for item in items], dtype=bool)

    # One count per passage that contains the item, whichever spellings it appears in.
    pairs = pack.appearance_passages.astype(np.int64) * len(items)
    pairs += item_of_column[pack.appearance_columns]
    counts = np.bincount(np.unique(pairs) % len(items), minlength=len(items)).astype(float)
    # A grammar use has one column, so each of its appearances is a passage at its highest.
    chances = np.bincount(
        item_of_column[pack.appearance_columns],
        weights=pack.appearance_probabilities,
        minlength=len(items),
    )
    totals = np.where(in_grammar, chances, counts)

    per_column = np.bincount(pack.appearance_columns, minlength=len(pack.columns))
    spellings: dict[str, str | None] = {}
    best: dict[str, int] = {}
    for column, count in zip(pack.columns, per_column.tolist(), strict=True):
        if column.item in pack.grammar:
            continue
        # Latin letters are read by everyone, so they are taught by no card.
        rank = -1 if column in pack.latin else count
        if column.item not in best or rank > best[column.item]:
            best[column.item], spellings[column.item] = rank, column.spelling
    latin = {item for item, spelling in spellings.items() if Column(item, spelling) in pack.latin}
    asked = tuple(other for other in authored.other_spellings if other.item in spellings)
    first_spellings = {other.item: other.spelling for other in asked if other.first}

    frequency = {item: n for item, n in zip(items, totals.tolist(), strict=True) if n}
    ranks = _ranks(frequency, pack.grammar, settings)
    order = tuple(sorted(ranks, key=lambda item: _place(item, ranks, pack.grammar, authored.pages)))
    teachable = exemplified(pack, eligible) - pack.unlisted - latin
    return Ranking(
        frequency,
        ranks,
        spellings,
        first_spellings,
        asked,
        pack.grammar,
        teachable,
        teachable - pack.grammar.keys() if choosable is None else choosable - latin,
        order,
        {item: place for place, item in enumerate(order)},
        authored.gaps,
        authored.advanced,
    )


def _ranks(
    frequency: Mapping[str, float], grammar: Mapping[str, GrammarItem], settings: Settings
) -> dict[str, float]:
    dependents: dict[str, list[str]] = {}
    for item in grammar.values():
        for prerequisite in item.prerequisites:
            dependents.setdefault(prerequisite, []).append(item.id)

    @cache
    def rank(item: str) -> float:
        kind = grammar[item].kind if item in grammar else "word"
        if kind in ("formation", "system"):
            return max((rank(d) for d in dependents.get(item, ())), default=0.0)
        effort = settings.word_effort if kind == "word" else settings.grammar_effort
        return frequency.get(item, 0.0) / effort

    return {item: rank(item) for item in {*frequency, *grammar}}


def _place(
    item: str, ranks: Mapping[str, float], grammar: Mapping[str, GrammarItem], pages: Set[str]
) -> tuple[int, float, str]:
    """Grammar the authored order lists comes first, in that order, so that grammar is taught
    as a system rather than as the library happens to use it; then the words with a page, since
    those are the ones the course is made of; then everything else, both by rank (009)."""
    position = grammar[item].position if item in grammar else None
    if position is not None:
        return (0, position, item)
    return (1 if item in pages else 2, -ranks[item], item)


def ranked(frequency: Mapping[str, float], excluded: Set[str]) -> list[str]:
    return sorted((i for i in frequency if i not in excluded), key=lambda i: (-frequency[i], i))


def lesson_waits(item: str, state: State, ranking: Ranking) -> bool:
    """Whether the learner is credited with a grammar item, by an import or a tick, and its lesson
    has never come up here: it does once, before any review of the item (014)."""
    grammar = ranking.grammar.get(item)
    if grammar is None or grammar.kind == "system" or item not in ranking.teachable:
        return False
    mark = state.marks.get(item)
    credited = item in state.introduced if mark is None else mark.status == "known"
    return credited and item not in state.taught


def lessons_waiting(state: State, ranking: Ranking) -> list[str]:
    """Credited grammar whose lesson waits, and what it builds on where the learner has never met
    it, in the authored order, which puts what an item builds on before it."""

    def never_met(item: str) -> bool:
        taught = ranking.grammar[item].kind != "system" and item in ranking.teachable
        return taught and item not in state.introduced and item not in state.marks

    waiting = {item for item in ranking.grammar if lesson_waits(item, state, ranking)}
    unfollowed = list(waiting)
    while unfollowed:
        prerequisites = ranking.grammar[unfollowed.pop()].prerequisites
        found = {p for p in prerequisites if never_met(p)} - waiting
        waiting |= found
        unfollowed += found
    return sorted(waiting, key=ranking.place.__getitem__)


def candidates(state: State, ranking: Ranking, goal: Goal) -> list[str]:
    """Every new item and every rung that just unlocked, in rank order (009)."""
    return in_order((*new_items(state, state, ranking), *unlocked(state, ranking, goal)), ranking)


def in_order(offers: Iterable[str], ranking: Ranking) -> list[str]:
    return sorted(offers, key=lambda offer: ranking.place[offered_item(offer, ranking)])


def new_items(state: State, began: State, ranking: Ranking) -> Iterator[str]:
    """New items in rank order, as many as are taken, each by its first card: those whose
    prerequisites are known and that have an example to show (009). A formation is offered by its
    item id: its page teaches it, and the grammar built on it practises it. A system is never
    offered; the pages of what builds on it explain it. Nor is grammar taught in Lessons, whose
    first card is asked there (014).

    `began` is the state as the study day began, which tells what is known: else what a day's
    lessons and reviews bring would take the place of what Today listed in the morning. A page read
    in New counts at once, and so does what the learner says they know, or takes back."""
    asked = _held(state)
    in_lessons = frozenset(lessons_waiting(state, ranking))
    formations = {
        item
        for item, page in state.taught.items()
        if page.reason == "new" and is_formation(item, ranking)
    }

    def ready(prerequisite: str) -> bool:
        marked_since = state.marks.get(prerequisite) != began.marks.get(prerequisite)
        # A mark that a miss took away says nothing the learner said.
        missed = state.withdrawn.get(prerequisite) != began.withdrawn.get(prerequisite)
        told_by = state if marked_since and not missed else began
        return prerequisite in formations or known(prerequisite, told_by, ranking)

    for item in ranking.order:
        if item in state.marks or item in in_lessons or item not in ranking.teachable:
            continue
        grammar = ranking.grammar.get(item)
        if grammar is not None and (
            grammar.kind == "system" or not all(map(ready, grammar.prerequisites))
        ):
            continue
        if grammar is not None and grammar.kind == "formation":
            if item not in state.introduced:
                # Its page comes before what is built on it, which may follow the same day.
                formations.add(item)
                yield item
            continue

        first = first_card(item, state, ranking)
        if first is None or first.rung in asked.get(item, {}) or begun_by_lesson(first, state):
            continue
        yield first.id


def unlocked(state: State, ranking: Ranking, goal: Goal) -> Iterator[str]:
    """The next card of each item whose last one graduated (009)."""
    held = _held(state)
    in_lessons = frozenset(lessons_waiting(state, ranking))

    for item in {*held, *state.marks}:
        mark, grammar = state.marks.get(item), ranking.grammar.get(item)
        ignored = mark is not None and mark.status == "ignored"
        if ignored or item in in_lessons or item not in ranking.teachable:
            continue
        if grammar is not None and (
            grammar.kind != "use"
            or not all(known(p, state, ranking) for p in grammar.prerequisites)
        ):
            continue
        first, *later = ladder("word" if grammar is None else "grammar", goal)
        later = [rung for rung in later if rung.name != GAP or item in ranking.gaps]
        card = _next_rung(item, first, later, held.get(item, {}), marked_known=mark is not None)
        if card is not None:
            yield card


def first_card(item: str, state: State, ranking: Ranking) -> Card | None:
    """The card an item is first asked by; a formation or a system has none."""
    grammar = ranking.grammar.get(item)
    if grammar is not None:
        use = grammar.kind == "use"
        return Card((item,), None, LADDERS["grammar"][0].name) if use else None

    usual, mark = ranking.spellings.get(item), state.marks.get(item)
    if mark is not None:
        return Card((item,), usual if mark.spelling == NOT_TOLD else mark.spelling, RECOGNIZE)
    choice = state.chosen.get(item)
    if choice is not None and choice.spelling != NOT_TOLD:
        return Card((item,), choice.spelling, RECOGNIZE)
    # A word that came with the learner was met as texts mostly write it.
    brought_along = item in state.introduced and item not in state.taught
    begins = usual if brought_along else ranking.first_spellings.get(item, usual)
    return Card((item,), begins, RECOGNIZE)


def learned_in(word: str, cards: Iterable[Card], state: State, ranking: Ranking) -> Set[str | None]:
    """The spellings a word was learned in, going by the cards that ask it; of one never asked, the
    one it will be asked in first."""
    learned = {card.spelling for card in cards if card.rung == RECOGNIZE and word in card.items}
    first = first_card(word, state, ranking)
    return learned or (set() if first is None else {first.spelling})


def spellings_waiting(state: State, ranking: Ranking, settings: Settings) -> Iterator[Card]:
    """The first cards of other spellings, in their order: those of a word well known in the one it
    was learned in, and never asked in this (009)."""
    asked: set[str] = set()
    well_known: set[str] = set()
    for card_id, held in state.cards.items():
        card = Card.parse(card_id)
        asked.add(card.subject)
        lasting = held.memory.stability >= settings.well_known_days
        if card.rung == RECOGNIZE and held.graduated and held.passed and lasting:
            well_known.update(card.items)
    for other in ranking.other_spellings:
        card = Card((other.item,), other.spelling, SPELLING)
        mark = state.marks.get(other.item)
        ignored = mark is not None and mark.status == "ignored"
        if other.item in well_known and card.subject not in asked and not ignored:
            yield card


def showable(card: Card, ranking: Ranking) -> bool:
    """A gap card needs its question written, a grammar use's cards a passage that settles it
    (013)."""
    if card.rung == GAP:
        return ranking.gaps.keys() >= set(card.items)
    uses = (i for i in card.items if i in ranking.grammar and ranking.grammar[i].kind == "use")
    return ranking.teachable.issuperset(uses)


def is_formation(item: str, ranking: Ranking) -> bool:
    grammar = ranking.grammar.get(item)
    return grammar is not None and grammar.kind == "formation"


def offered_item(offer: str, ranking: Ranking) -> str:
    """The item a candidate offers: a formation by its id, anything else through its card."""
    return offer if offer in ranking.grammar else Card.parse(offer).items[0]


def known(item: str, state: State, ranking: Ranking) -> bool:
    """Of a grammar item: its first rung graduated and last passed, or it was marked known, and no
    lesson of it waits. A formation once its page was shown; a system always, since it holds nothing
    back."""
    if lesson_waits(item, state, ranking):
        return False
    grammar, mark = ranking.grammar[item], state.marks.get(item)
    marked = mark is not None and mark.status == "known"
    if grammar.kind == "system":
        return True
    if grammar.kind == "formation":
        return item in state.introduced or marked
    first = first_card(item, state, ranking)
    card = None if first is None else state.cards.get(first.id)
    return marked if card is None else card.graduated and card.passed


def _held(state: State) -> dict[str, dict[str, CardState]]:
    held: dict[str, dict[str, CardState]] = {}
    for card_id, card_state in state.cards.items():
        card = Card.parse(card_id)
        for item in card.items:
            rungs = held.setdefault(item, {})
            current = rungs.get(card.rung)
            if current is None or (card_state.graduated and not current.graduated):
                rungs[card.rung] = card_state
    return held


def _next_rung(
    item: str,
    first: Rung,
    later: Iterable[Rung],
    held: Mapping[str, CardState],
    marked_known: bool,
) -> str | None:
    if any(card.suspended for card in held.values()):
        return None
    begun = held.get(first.name)
    if begun is None and not marked_known:
        return None
    graduated = begun is None or begun.graduated
    for rung in later:
        if rung.name not in held:
            return Card((item,), None, rung.name).id if graduated else None
        graduated = held[rung.name].graduated
    return None
