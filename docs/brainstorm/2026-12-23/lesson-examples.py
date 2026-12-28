"""Short translated Tatoeba sentences in which the rules are certain of a grammar item, found by their text
rather than by loading the whole pack as `pipeline.examples` does. Run from server/: lesson-examples.py ITEM LONGEST PATTERN..."""

import re
import sqlite3
import sys
from pathlib import Path

from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from store.paths import GRAMMAR_RULES

sys.stdout.reconfigure(encoding="utf-8")
item, longest, patterns = sys.argv[1], int(sys.argv[2]), sys.argv[3:]

pack = sqlite3.connect(f"file:{Path('../data/packs/ja/pack.sqlite')}?mode=ro", uri=True)
sentences = pack.execute(
    "SELECT p.id, p.position, p.text, t.text FROM translations t JOIN passages p ON p.id = t.passage"
    " WHERE p.source = 'tatoeba' AND length(p.text) <= ? ORDER BY length(p.text)",
    (longest,),
).fetchall()
analyser, grammar = Analyser(), Grammar(read_rules(GRAMMAR_RULES))
for pattern in patterns:
    print(f"\n## {item}  {pattern}")
    shown = 0
    for id, position, text, english in sentences:
        if not re.search(pattern, text):
            continue
        if all(form.uses != (item,) for form in grammar.find(analyser.tokens(text))):
            continue
        print(f"{position}\t{text}\t{english}")
        shown += 1
        if shown == 30:
            break
