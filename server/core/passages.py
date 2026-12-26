"""The passage a card shows (013)."""

from collections.abc import Iterable, Mapping

import numpy as np
from numpy.typing import NDArray

from core.cards import Card
from core.pack import Column, Pack
from core.state import State

# A grammar use is settled in a passage only when certain there: a rule that leaves one use, or
# a label two models agree on. A share, however high, is true of the form, not of the passage.
SETTLED = 1.0
# Fewer unknowns than this besides the card's own, and the rest of the passage counts as known.
KNOWN_REST = 0.5
# A passage of one word shows it in no use, and its English can say another meaning of it.
ALONE = 1


def card_passages(
    cards: Iterable[str],
    state: State,
    values: NDArray[np.float64],
    unknowns: NDArray[np.float64],
    pack: Pack,
    index: Mapping[Column, int],
    eligible: NDArray[np.bool_],
) -> dict[str, str | None]:
    """The passage each card shows, from the eligible passages holding the card's column: one
    that says more than the item, if any does; then the rest known if possible; then one the item
    has not shown, or else showed longest ago; then the fewest other unknowns; then the fewest
    items. None when no passage qualifies or the card holds no column. Values and unknowns are
    the plan's, for reading; the index gives each of the pack's columns its position."""
    columns = {card: _column(Card.parse(card), index) for card in cards}
    wanted = np.array(sorted({c for c in columns.values() if c is not None}), dtype=np.int32)

    # Every appearance of a wanted column in an eligible passage, grouped by column.
    rows = np.flatnonzero(
        np.isin(pack.appearance_columns, wanted) & eligible[pack.appearance_passages]
    )
    rows = rows[np.argsort(pack.appearance_columns[rows], kind="stable")]
    grouped = pack.appearance_columns[rows]
    starts = dict(zip(wanted.tolist(), np.searchsorted(grouped, wanted).tolist(), strict=True))
    ends = dict(
        zip(wanted.tolist(), np.searchsorted(grouped, wanted, "right").tolist(), strict=True)
    )

    sizes = np.bincount(pack.appearance_passages, minlength=len(pack.passages))
    chosen: dict[str, str | None] = {}
    for card, column in columns.items():
        if column is None:
            chosen[card] = None
            continue
        found = rows[starts[column] : ends[column]]
        passages = pack.appearance_passages[found]
        probabilities = pack.appearance_probabilities[found]
        if pack.columns[column].item in pack.grammar:
            settled = probabilities >= SETTLED
            passages, probabilities = passages[settled], probabilities[settled]
        if len(passages) == 0:
            chosen[card] = None
            continue

        rest = unknowns[passages] - probabilities * (1.0 - values[column])
        # How long ago the item showed each passage: -1 for never, so those come first.
        indices: list[int] = passages.tolist()
        found = {pack.passages[i]: n for n, i in enumerate(indices)}
        age = np.full(len(passages), -1, dtype=np.int64)
        for n, shown in enumerate(state.shown.get(pack.columns[column].item, ())):
            if shown in found:
                age[found[shown]] = n
        alone = pack.passage_words[passages] <= ALONE
        order = np.lexsort((passages, sizes[passages], rest, age, rest >= KNOWN_REST, alone))
        chosen[card] = pack.passages[passages[order[0]]]
    return chosen


def exemplified(pack: Pack, eligible: NDArray[np.bool_]) -> frozenset[str]:
    """Items some eligible passage shows: a word anywhere, a grammar use only where settled,
    a formation through a use built on it."""
    # A word's every occurrence is certain, so one threshold serves words and uses alike.
    certain = (pack.appearance_probabilities >= SETTLED) & eligible[pack.appearance_passages]
    columns: list[int] = np.unique(pack.appearance_columns[certain]).tolist()
    shown = {pack.columns[c].item for c in columns}
    formations = {
        prerequisite
        for item in shown & pack.grammar.keys()
        for prerequisite in pack.grammar[item].prerequisites
        if pack.grammar[prerequisite].kind == "formation"
    }
    return frozenset(shown | formations)


def examples(
    columns: Iterable[int],
    count: int,
    values: NDArray[np.float64],
    unknowns: NDArray[np.float64],
    pack: Pack,
    eligible: NDArray[np.bool_],
    cited: Iterable[int] = (),
) -> list[str]:
    """Passages that show any of the columns, best first: those a lesson cites, then those that
    say more than the item, then the rest known if possible, then the fewest other unknowns, then
    the fewest items."""
    wanted = np.zeros(len(pack.columns), dtype=bool)
    wanted[list(columns)] = True
    uncited = np.ones(len(pack.passages), dtype=bool)
    uncited[list(cited)] = False

    rows = np.flatnonzero(
        wanted[pack.appearance_columns]
        & eligible[pack.appearance_passages]
        & (pack.appearance_probabilities >= SETTLED)
    )
    passages = pack.appearance_passages[rows]
    columns = pack.appearance_columns[rows]
    rest = unknowns[passages] - (1.0 - values[columns])
    sizes = np.bincount(pack.appearance_passages, minlength=len(pack.passages))[passages]
    alone = pack.passage_words[passages] <= ALONE
    order = np.lexsort((passages, sizes, rest, rest >= KNOWN_REST, alone, uncited[passages]))

    best: list[int] = passages[order].tolist()
    chosen: list[str] = []
    for i in best:
        if pack.passages[i] not in chosen:
            chosen.append(pack.passages[i])
        if len(chosen) == count:
            break
    return chosen


def only_unknown(
    columns: Iterable[int],
    values: NDArray[np.float64],
    unknowns: NDArray[np.float64],
    pack: Pack,
    eligible: NDArray[np.bool_],
) -> frozenset[int]:
    """The columns some eligible passage shows with the rest known, so that a word met there is
    its only unknown (docs/reading.md)."""
    wanted = np.zeros(len(pack.columns), dtype=bool)
    wanted[list(columns)] = True

    rows = np.flatnonzero(
        wanted[pack.appearance_columns]
        & eligible[pack.appearance_passages]
        & (pack.appearance_probabilities >= SETTLED)
    )
    passages = pack.appearance_passages[rows]
    found = pack.appearance_columns[rows]
    rest = unknowns[passages] - (1.0 - values[found])
    return frozenset(np.unique(found[rest < KNOWN_REST]).tolist())


def columns_showing(item: str, pack: Pack) -> list[int]:
    """The columns whose appearances show an item on its page."""
    shown = showing(item, pack)
    return [i for i, column in enumerate(pack.columns) if column.item in shown]


def showing(item: str, pack: Pack) -> frozenset[str]:
    """The items whose appearances show an item: itself, or for a formation, the uses built on
    it, since a formation has no occurrences of its own."""
    grammar = pack.grammar.get(item)
    if grammar is None or grammar.kind != "formation":
        return frozenset({item})
    return frozenset(g.id for g in pack.grammar.values() if item in g.prerequisites)


def _column(card: Card, index: Mapping[Column, int]) -> int | None:
    """The column a card's passage must hold. Pair cards hold none yet, and formations none at
    all, since they have no occurrences."""
    if len(card.items) != 1:
        return None
    return index.get(Column(card.items[0], card.spelling))
