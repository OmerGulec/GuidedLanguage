"""Texts learners said read wrong, for the next cleaning of their sources (`docs/sources.md`).

`uv run python -m pipeline.reads_wrong` prints one line per text, most often flagged first: how
many learners said so, the text, its source and where the source has it.
"""

import sqlite3
from collections.abc import Mapping

import console
from store.database import open_database
from store.events import reads_wrong
from store.paths import PACK, USERS
from store.texts import open_texts, read_sources, read_text


def listing(flagged: Mapping[str, int], texts: sqlite3.Connection) -> list[str]:
    sources = read_sources(texts)
    lines: list[str] = []
    for id, learners in sorted(flagged.items(), key=lambda pair: (-pair[1], pair[0])):
        text = read_text(texts, id)
        if text is None:
            lines.append(f"{learners}\t{id}\tnot in this pack")
            continue
        source = sources[text.source]
        lines.append(
            f"{learners}\t{id}\t{source.name}\t{source.link.format(position=text.position)}"
        )
    return lines


if __name__ == "__main__":
    console.use_utf8()
    for line in listing(reads_wrong(open_database(USERS)), open_texts(PACK)):
        print(line)
