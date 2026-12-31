"""Stretches (009): consecutive sentences of one text the learner can read now."""

from collections.abc import Mapping, Set
from dataclasses import dataclass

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
) -> list[Stretch]:
    """The longest stretch of each text that has one, given the passages read before in each text:
    like a short sentence, a line read before, or said earlier in the stretch, neither breaks it nor
    lengthens it. Names and numbers make no words, and grammar stays out of the share known: it is
    nearly as many items as words, and most of it is known within two weeks."""
    is_word = np.array([c.item not in pack.grammar for c in pack.columns], dtype=np.float64)
    word_appearances = is_word[pack.appearance_columns]
    passages = len(pack.passages)
    words = np.bincount(pack.appearance_passages, weights=word_appearances, minlength=passages)
    known = np.bincount(
        pack.appearance_passages,
        weights=word_appearances * values[pack.appearance_columns],
        minlength=passages,
    )
    # How far each sentence's known words exceed the share a stretch needs: a stretch holds
    # the share exactly when these sum to zero or more over it.
    margin = (known - KNOWN_SHARE * words).tolist()
    readable = (unknowns < MOST_UNKNOWNS).tolist()
    counted = (pack.passage_words >= FEWEST_WORDS).tolist()

    found: list[Stretch] = []
    starts: list[int] = pack.text_starts.tolist()
    lines: list[int] = pack.text_lines.tolist()
    for text in range(len(pack.texts)):
        best: Stretch | None = None
        run: list[int] = []
        said: set[int] = set()
        text_lines = lines[starts[text] : starts[text + 1]]
        before = {pack.passage_index.get(p) for p in read.get(pack.texts[text], ())}
        for number, passage in [*enumerate(text_lines), (len(text_lines), -1)]:
            if passage >= 0 and (not counted[passage] or passage in before or passage in said):
                continue
            if passage >= 0 and readable[passage]:
                run.append(number)
                said.add(passage)
                continue
            candidate = _longest(run, text_lines, margin)
            if candidate and (best is None or candidate[2] > best.sentences):
                best = Stretch(text, *candidate)
            run, said = [], set()
        if best is not None:
            found.append(best)
    return found


def _longest(run: list[int], lines: list[int], margin: list[float]) -> tuple[int, int, int] | None:
    """The longest part of a run of readable sentences whose margins sum to zero or more: its
    first and last line, and how many sentences it holds."""
    if not run:
        return None
    sums = [0.0]
    for number in run:
        sums.append(sums[-1] + margin[lines[number]])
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
    if best is None:
        return None
    start, end = best
    return run[start], run[end - 1], end - start
