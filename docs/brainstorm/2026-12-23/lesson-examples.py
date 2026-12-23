"""Short translated Tatoeba sentences in which a grammar item is certain, found by their text rather than by loading
the whole pack as `pipeline.examples` does. Run from server/: lesson-examples.py ITEM LONGEST PATTERN..."""

import re
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
item, longest, patterns = sys.argv[1], int(sys.argv[2]), sys.argv[3:]

pack = sqlite3.connect(f"file:{Path('../data/packs/ja/pack.sqlite')}?mode=ro", uri=True)
sentences = pack.execute(
    "SELECT p.id, p.position, p.text, t.text FROM translations t JOIN passages p ON p.id = t.passage"
    " WHERE p.source = 'tatoeba' AND length(p.text) <= ? ORDER BY length(p.text)",
    (longest,),
).fetchall()
for pattern in patterns:
    print(f"\n## {item}  {pattern}")
    shown = 0
    for id, position, text, english in sentences:
        if not re.search(pattern, text):
            continue
        certain = pack.execute(
            "SELECT max(probability) FROM occurrences WHERE passage = ? AND item = ?", (id, item)
        ).fetchone()[0]
        if certain != 1:
            continue
        print(f"{position}\t{text}\t{english}")
        shown += 1
        if shown == 30:
            break
