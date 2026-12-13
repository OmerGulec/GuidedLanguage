"""Library sentences that show a grammar item, simplest first, for lesson authors (010).

`uv run python -m pipeline.examples ITEM [COUNT]` prints each sentence's Tatoeba number, text and
translation. Only translated sentences where the item is settled are listed, so every one can
also be shown to a learner.
"""

import sys

import numpy as np

import console
from core.passages import columns_showing, examples
from core.unknowns import unknowns
from store.pack import read_eligible, read_pack
from store.paths import PACK
from store.texts import open_texts, read_passage, read_translation

DEFAULT_COUNT = 40


def show(item: str, count: int) -> None:
    pack = read_pack(PACK)
    if item not in pack.grammar:
        raise SystemExit(f"{item} is not a grammar item")
    nothing_known = np.zeros(len(pack.columns))
    found = examples(
        columns_showing(item, pack),
        count,
        nothing_known,
        unknowns(nothing_known, pack),
        pack,
        read_eligible(PACK),
    )

    texts = open_texts(PACK)
    for passage_id in found:
        passage = read_passage(texts, passage_id)
        assert passage is not None, f"{passage_id} was found but is missing"
        print(f"{passage.position}\t{passage.text}\t{read_translation(texts, passage_id)}")


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case [item]:
            show(item, DEFAULT_COUNT)
        case [item, count] if count.isdigit():
            show(item, int(count))
        case _:
            raise SystemExit("usage: python -m pipeline.examples ITEM [COUNT]")
