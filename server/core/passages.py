"""The passage a card shows (013)."""

from collections.abc import Iterable, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

from core.cards import Card
from core.pack import Column, Pack
from core.state import State
from core.unknowns import unknowns_in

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
    pack: Pack,
    index: Mapping[Column, int],
    eligible: NDArray[np.bool_],
) -> dict[str, str | None]:
    """The passage each card shows, from the eligible passages holding a column of the card: one
    that says more than the item, if any does; then the rest known if possible; then one whose
    English names the item, since the analyser's slips are where it doesn't; then one the item
    has not shown, or else showed longest ago; then one with the card's own spelling; then the
    fewest other unknowns; then the fewest items. None when no passage qualifies or the card holds
    no column. Values are the plan's, for reading; the index gives each of the pack's columns its
    position."""
    chosen: dict[str, str | None] = {}
    for card in cards:
        held = _columns(Card.parse(card), index)
        found = pack.by_column.holding(np.array(held, dtype=np.int64))
        found = found[eligible[pack.appearance_passages[found]]]
        if any(pack.columns[column].item in pack.grammar for column in held):
            found = found[pack.appearance_probabilities[found] >= SETTLED]
        if len(found) == 0:
            chosen[card] = None
            continue
        passages = pack.appearance_passages[found]
        shown_in = pack.appearance_columns[found]
        item = pack.columns[held[0]].item

        missing = pack.appearance_probabilities[found] * (1.0 - values[shown_in])
        rest = unknowns_in(passages, values, pack) - missing
        # How long ago the item showed each passage: -1 for never, so those come first.
        age = np.full(len(found), -1)
        for n, passage in enumerate(state.shown.get(item, ())):
            age[passages == pack.passage_index.get(passage)] = n
        other = shown_in != held[0]
        alone = pack.passage_words[passages] <= ALONE
        unsaid = ~pack.appearance_said[found]
        first = _first(
            (alone, rest >= KNOWN_REST, unsaid, age, other, rest, pack.passage_items[passages])
        )
        chosen[card] = pack.passages[min(passages[first].tolist())]
    return chosen


def _first(keys: Sequence[NDArray[np.bool_ | np.integer | np.floating]]) -> NDArray[np.int64]:
    """Where all keys are least, the first telling most and each later one only among equals."""
    left = np.arange(len(keys[0]))
    for key in keys:
        among = key[left]
        left = left[among == among.min()]
    return left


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
    pack: Pack,
    eligible: NDArray[np.bool_],
    cited: Iterable[int] = (),
) -> list[str]:
    """Passages that show any of the columns, best first: those a lesson cites, then those that
    say more than the item, then the rest known if possible, then those whose English names the
    item, then the fewest other unknowns, then the fewest items."""
    rows = pack.by_column.holding(np.array([*columns], dtype=np.int64))
    rows = rows[
        eligible[pack.appearance_passages[rows]] & (pack.appearance_probabilities[rows] >= SETTLED)
    ]
    passages = pack.appearance_passages[rows]
    rest = unknowns_in(passages, values, pack) - (1.0 - values[pack.appearance_columns[rows]])
    alone = pack.passage_words[passages] <= ALONE
    unsaid = ~pack.appearance_said[rows]
    uncited = ~np.isin(passages, [*cited])
    sizes = pack.passage_items[passages]
    keys = np.array([uncited, alone, rest >= KNOWN_REST, unsaid, rest, sizes, passages])

    chosen: list[str] = []
    while len(chosen) < count and keys.shape[1] > 0:
        best = keys[-1, _first([*keys])[0]]
        chosen.append(pack.passages[int(best)])
        keys = keys[:, keys[-1] != best]
    return chosen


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


def _columns(card: Card, index: Mapping[Column, int]) -> list[int]:
    """The columns a card's passage may hold: its own spelling, then the one that writes the sound,
    since few sentences have some spellings and some have none. Pair cards hold none yet, and
    formations none at all, since they have no occurrences."""
    if len(card.items) != 1:
        return []
    held = dict.fromkeys(Column(card.items[0], spelling) for spelling in (card.spelling, None))
    return [index[column] for column in held if column in index]
