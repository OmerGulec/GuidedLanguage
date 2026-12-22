"""Real translated sentences for the lesson on てもらう, the building and the read after it.
Run from server/ after ../2026-12-22/gather.py. Read-only on the app's data."""

import json
import re
import sqlite3
import sys
from pathlib import Path

DATA = Path("../data")
sys.stdout.reconfigure(encoding="utf-8")

candidates = json.loads((DATA / "hmm-candidates.json").read_text(encoding="utf-8"))
statement = re.compile(r"[てで]もら(った|いました|う|います|って)")
print("## studied words only, plain statements")
for c in sorted(candidates, key=lambda c: len(c["text"])):
    if statement.search(c["text"]):
        print(f"{c['weakest']:.2f}  {c['text']}  | {c['english']}")

pack = sqlite3.connect(f"file:{DATA / 'packs/ja/pack.sqlite'}?mode=ro", uri=True)
print("\n## もらう alone: getting a thing from someone")
for text, english in pack.execute(
    "SELECT p.text, t.text FROM translations t JOIN passages p ON p.id = t.passage"
    " WHERE p.source = 'tatoeba' AND length(p.text) < 20"
    " AND (p.text LIKE '%をもらった%' OR p.text LIKE '%にもらった%') LIMIT 60"
):
    print(f"{text}  | {english}")

print("\n## a person with に and a plain verb: the に person gets it")
plain = re.compile(r"(母|父|友達|彼|彼女|トム|先生|兄|姉|弟|妹|息子|娘)に.*(を).*(た|だ|ました)。$")
for c in sorted(candidates, key=lambda c: len(c["text"])):
    if plain.search(c["text"]) and not re.search(r"もら|くれ|あげ|やっ|られ|れた|せた|くだ", c["text"]) and c["weakest"] >= 0.6:
        print(f"{c['weakest']:.2f}  {c['text']}  | {c['english']}")
