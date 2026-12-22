"""Candidates for a round: for each grammar form asked for, sentences where few others stand with it.
Run from server/ after gather.py: choose.py COUNT FORM..."""

import json
import random
import sys
from pathlib import Path

CANDIDATES = Path("../data/hmm-candidates.json")
TICKED = set(
    "copula-forms da de.means de.place desu e ga.subject ka.question kara.from made masu-stem"
    " mo.also nai ne ni.goal ni.place ni.target ni.time no.link o.object ta to.and to.with"
    " wa.topic yo".split()
)
# Forms that only carry another item, or colour the tone.
CARRIERS = {"masu", "nai-form", "te-ta", "i-adjective-forms", "wa.contrast", "na-final"}

count, forms = int(sys.argv[1]), sys.argv[2:]
candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))
random.seed(7)
random.shuffle(candidates)

for form in forms:
    print(f"\n## {form}")
    shown = 0
    for c in candidates:
        items = {item for item, *_ in c["grammar"]}
        if form not in items or c["weakest"] < 0.65 or not 9 <= len(c["text"]) <= 20:
            continue
        # A span with several possible uses names them all; count the span once.
        spans: dict[tuple[int, int], set[str]] = {}
        for item, start, end, _ in c["grammar"]:
            spans.setdefault((start, end), set()).add(item)
        others = ["/".join(sorted(s)) for s in spans.values() if not s & (TICKED | CARRIERS)]
        if not 1 <= len(others) <= 4:
            continue
        print(f"{c['text']}  | {c['english']}  | {', '.join(others)}")
        shown += 1
        if shown == count:
            break
