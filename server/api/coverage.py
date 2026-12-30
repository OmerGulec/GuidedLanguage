"""How much of real text a learner knows (013): of 100 lines, in how many they know every word and
grammar form, and in how many all but one."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from api.library import Library
from core.pack import Pack
from core.settings import Settings
from core.state import State
from core.stretches import FEWEST_WORDS, MOST_UNKNOWNS
from core.unknowns import unknowns
from core.values import values

type Kind = Literal["chats", "manga", "work", "novels", "stories"]

# Which sources each kind of text comes from. The kinds count alike, however many lines each has.
KINDS: Mapping[Kind, Sequence[str]] = {
    "chats": ("rpc", "mpc"),
    "manga": ("manga",),
    "work": ("bsd",),
    "novels": ("vn",),
    "stories": ("scp",),
}
# The lines counted of each kind: enough to be within 3 of 100 of what all its lines give.
LINES = 2000
# A line with less unknown in it than this is one the learner knows everything in, as where a
# card's sentence is chosen (013).
NOTHING_UNKNOWN = 0.5


@dataclass(frozen=True, slots=True)
class Known:
    """Of 100 lines, those with nothing unknown and those with one thing."""

    everything: float
    one_missing: float


@dataclass(frozen=True, slots=True)
class Coverage:
    kinds: Mapping[Kind, Known]
    # Of 100 lines, those with every word known, whatever their grammar; and of 100 words in them,
    # those known.
    every_word: float
    words: float

    @property
    def known(self) -> Known:
        kinds = self.kinds.values()
        return Known(
            _mean([kind.everything for kind in kinds]), _mean([kind.one_missing for kind in kinds])
        )


class Sample:
    """The lines a library's texts are judged by, the same ones for every learner and every day."""

    def __init__(self, library: Library) -> None:
        lines = _lines(library.pack)
        chosen = np.unique(np.concatenate([np.empty(0, np.int64), *lines.values()]))
        self._pack = _with_only(library.pack, chosen)
        self._spellings = library.ranking.spellings
        # Each kind's lines, by their place in the pack cut down to the sample.
        self._places: Mapping[Kind, NDArray[np.int64]] = {
            kind: np.searchsorted(chosen, found) for kind, found in lines.items()
        }
        grammar = np.array([c.item in library.pack.grammar for c in self._pack.columns], dtype=bool)
        self._is_word = ~grammar[self._pack.appearance_columns]

    def coverage(self, state: State, settings: Settings, at: datetime) -> Coverage:
        """With readings printed over what is not known yet, whatever the learner has chosen to
        see: another choice changes how the page looks, and not what they have learned."""
        pack = self._pack
        printed = replace(settings, readings="unknown")
        held = values(state, pack, self._spellings, printed, at, "reading").counted
        unknown = unknowns(held, pack)

        words = self._per_line(self._is_word.astype(np.float64))
        missing = self._per_line(self._is_word * (1 - held[pack.appearance_columns]))
        everything = unknown < NOTHING_UNKNOWN
        one_missing = ~everything & (unknown < MOST_UNKNOWNS)
        places = self._places.values()
        kinds: dict[Kind, Known] = {
            kind: Known(_of_100(everything[lines]), _of_100(one_missing[lines]))
            for kind, lines in self._places.items()
        }
        return Coverage(
            kinds,
            every_word=_mean([_of_100(missing[lines] < NOTHING_UNKNOWN) for lines in places]),
            words=_mean([100 * float(1 - missing[at].sum() / words[at].sum()) for at in places]),
        )

    def _per_line(self, weights: NDArray[np.float64]) -> NDArray[np.float64]:
        lines = self._pack.appearance_passages
        return np.bincount(lines, weights=weights, minlength=len(self._pack.passages))


def _lines(pack: Pack) -> dict[Kind, NDArray[np.int64]]:
    """The first lines of each kind by id: ids are hashes, so they are in no order of the text."""
    source_of_line = np.repeat(pack.text_sources, np.diff(pack.text_starts))
    found: dict[Kind, NDArray[np.int64]] = {}
    for kind, names in KINDS.items():
        sources = [pack.sources.index(name) for name in names if name in pack.sources]
        lines = np.unique(pack.text_lines[np.isin(source_of_line, sources)])
        lines = lines[pack.passage_words[lines] >= FEWEST_WORDS]
        if len(lines):
            by_id = sorted(map(int, lines), key=pack.passages.__getitem__)
            found[kind] = np.array(sorted(by_id[:LINES]))
    return found


def _with_only(pack: Pack, lines: NDArray[np.int64]) -> Pack:
    """The pack with these passages alone, as far as values and unknowns read it."""
    place = np.full(len(pack.passages), -1, dtype=np.int32)
    place[lines] = np.arange(len(lines), dtype=np.int32)
    passages = place[pack.appearance_passages]
    kept = passages >= 0
    columns, renumbered = np.unique(pack.appearance_columns[kept], return_inverse=True)
    return replace(
        pack,
        passages=tuple(pack.passages[line] for line in map(int, lines)),
        columns=tuple(pack.columns[column] for column in map(int, columns)),
        appearance_passages=passages[kept],
        appearance_columns=renumbered.astype(np.int32),
        appearance_probabilities=pack.appearance_probabilities[kept],
    )


def _of_100(true: NDArray[np.bool_]) -> float:
    return 100 * float(true.mean())


def _mean(shares: Sequence[float]) -> float:
    """Zero where the library has no texts."""
    return sum(shares) / len(shares) if shares else 0.0
