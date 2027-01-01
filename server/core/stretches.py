"""Stretches (009): consecutive sentences of one text the learner can read now."""

from collections.abc import Mapping, Set
from dataclasses import dataclass
from itertools import accumulate, pairwise

import numpy as np
from numpy.typing import NDArray

from core.pack import Pack

# Studies of reading without help put minimal comprehension at 95% of words known.
KNOWN_SHARE = 0.95
# Unknowns are summed misses, so one unknown with a few fading words around it stays below this.
MOST_UNKNOWNS = 1.5
# A sentence with fewer words and forms as the page marks them (はい) neither breaks a stretch
# nor lengthens it, and is not offered on its own.
FEWEST_WORDS = 3
NOTHING_READ: Mapping[str, Set[str]] = {}


@dataclass(frozen=True, slots=True)
class Stretch:
    text: int
    # The text's lines it spans, the last included.
    first: int
    last: int
    # Those not read before, one said again counted once.
    sentences: int


def longest_stretches(
    values: NDArray[np.float64],
    unknowns: NDArray[np.float64],
    pack: Pack,
    read: Mapping[str, Set[str]] = NOTHING_READ,
    fewest: int = 1,
) -> list[Stretch]:
    """The longest stretch of each text that has one of at least so many sentences, given the
    passages read before in each text: like a short sentence, a line read before, or said earlier in
    the stretch, neither breaks it nor lengthens it. Names and numbers make no words, and grammar
    stays out of the share known: it is nearly as many items as words, and most of it is known
    within two weeks."""
    counted = pack.passage_words[pack.text_lines] >= FEWEST_WORDS
    for text, before in read.items():
        if (place := pack.text_index.get(text)) is not None:
            start, end = pack.text_starts[place], pack.text_starts[place + 1]
            passages = [pack.passage_index[p] for p in before if p in pack.passage_index]
            counted[start:end] &= ~np.isin(pack.text_lines[start:end], passages)
    lines = np.flatnonzero(counted)

    # Runs of sentences that can be read, with none between them that can't.
    readable = unknowns[pack.text_lines[lines]] < MOST_UNKNOWNS
    texts = pack.line_texts[lines]
    goes_on = np.zeros(len(lines), dtype=np.bool_)
    goes_on[1:] = readable[:-1] & (texts[1:] == texts[:-1])
    runs = np.cumsum(readable & ~goes_on)[readable] - 1
    long = np.bincount(runs) >= fewest
    lines, runs = lines[readable][long[runs]], runs[long[runs]]
    passages: list[int] = pack.text_lines[lines].tolist()
    margins = _margins(pack.text_lines[lines], values, pack).tolist()
    text_of: list[int] = pack.line_texts[lines].tolist()

    best: dict[int, Stretch] = {}
    ends: list[int] = (np.flatnonzero(np.diff(runs)) + 1).tolist()
    for start, end in pairwise([0, *ends, len(lines)] if len(lines) else []):
        text = text_of[start]
        most = best[text].sentences if text in best else fewest - 1
        if end - start <= most:
            continue
        # One said again counts where it was said first.
        said: dict[int, int] = {}
        for at in range(start, end):
            said.setdefault(passages[at], at)
        run = [*said.values()]
        longest = _longest([margins[at] for at in run])
        if longest is not None and longest[1] - longest[0] > most:
            first, last = lines[[run[longest[0]], run[longest[1] - 1]]] - pack.text_starts[text]
            best[text] = Stretch(text, int(first), int(last), longest[1] - longest[0])
    return [*best.values()]


def _margins(
    passages: NDArray[np.int32], values: NDArray[np.float64], pack: Pack
) -> NDArray[np.float64]:
    """How far each sentence's known words exceed the share a stretch needs: a stretch holds the
    share exactly when these sum to zero or more over it."""
    found, places = pack.appearances_in(passages)
    columns = pack.appearance_columns[found]
    words = np.bincount(places, weights=pack.of_word[columns], minlength=len(passages))
    understood = pack.of_word[columns] * values[columns]
    known = np.bincount(places, weights=understood, minlength=len(passages))
    return known - KNOWN_SHARE * words


def _longest(margins: list[float]) -> tuple[int, int] | None:
    """The longest part of a run of readable sentences whose margins sum to zero or more: where it
    starts, and where it ends."""
    sums = [0.0, *accumulate(margins)]
    # Starts worth trying are those lower than every start before them.
    lows = [0]
    for i in range(1, len(sums)):
        if sums[i] < sums[lows[-1]]:
            lows.append(i)
    best: tuple[int, int] | None = None
    for end in range(len(sums) - 1, 0, -1):
        # A start at or after this end has met every end it could have.
        while lows and lows[-1] >= end:
            lows.pop()
        while lows and sums[end] >= sums[lows[-1]]:
            start = lows.pop()
            if best is None or end - start > best[1] - best[0]:
                best = (start, end)
    return best
