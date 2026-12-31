"""How often words that no card can teach stand in the library's sentences, by their letters."""

import json
import re
import sqlite3
from collections import Counter

from common import OUT, PACK, world

w = world()
levels = json.loads((OUT / "lists.json").read_text())
untaught = {
    word: level
    for level, rows in levels.items()
    for word, item, kind in rows
    if kind == "number" or (kind in ("word", "no entry") and item not in w.ranking.teachable)
}
pattern = re.compile("|".join(sorted(map(re.escape, untaught), key=len, reverse=True)))
db = sqlite3.connect(f"file:{PACK}?mode=ro", uri=True)
sentences = Counter(
    m for (text,) in db.execute("SELECT text FROM passages") for m in set(pattern.findall(text))
)
for word, count in sentences.most_common(150):
    print(word, untaught[word], count)
