from collections.abc import Iterable, Mapping, Sequence, Set
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from core.pack import Column, GrammarItem, Pack

FIXTURE = Path(__file__).parent / "fixtures" / "pack.sqlite"


def everywhere(pack: Pack) -> NDArray[np.bool_]:
    """Every passage eligible to be shown."""
    return np.ones(len(pack.passages), dtype=np.bool_)


def pack_of(
    *passages: tuple[Column, ...],
    probabilities: Mapping[Column, float] | None = None,
    grammar: Set[str] = frozenset(),
    nuance: Set[str] = frozenset(),
    graph: Iterable[GrammarItem] = (),
    texts: Sequence[Sequence[int]] = (),
    unlisted: Set[str] = frozenset(),
    unsaid: Set[int] = frozenset(),
) -> Pack:
    """A pack of the given passages. `grammar` names uses with no prerequisites; `graph` adds
    grammar items in full; each text lists its lines as passage numbers; `unlisted` names words
    the dictionary lacks; `unsaid` numbers the passages whose English names none of their items."""
    columns = list(dict.fromkeys(c for passage in passages for c in passage))
    appearances = [(p, columns.index(c)) for p, passage in enumerate(passages) for c in passage]
    chances = probabilities or {}
    items = {use: GrammarItem(use, "use", (), use in nuance) for use in grammar}
    items |= {item.id: item for item in graph}
    ids = tuple(f"p{i}" for i in range(len(passages)))
    return Pack(
        passages=ids,
        passage_index={passage: i for i, passage in enumerate(ids)},
        sources=("tatoeba",),
        passage_sources=np.zeros(len(passages), dtype=np.int32),
        passage_words=np.array([len(passage) for passage in passages], dtype=np.int32),
        columns=tuple(columns),
        appearance_passages=np.array([p for p, _ in appearances], dtype=np.int32),
        appearance_columns=np.array([c for _, c in appearances], dtype=np.int32),
        appearance_probabilities=np.array(
            [chances.get(columns[c], 1.0) for _, c in appearances], dtype=np.float64
        ),
        appearance_said=np.array([p not in unsaid for p, _ in appearances], dtype=np.bool_),
        grammar=items,
        texts=tuple(f"t{i}" for i in range(len(texts))),
        text_sources=np.zeros(len(texts), dtype=np.int32),
        text_lines=np.array([p for text in texts for p in text], dtype=np.int32),
        text_starts=np.cumsum([0] + [len(text) for text in texts], dtype=np.int32),
        text_offered=np.ones(len(texts), dtype=np.bool_),
        unlisted=frozenset(unlisted),
    )
