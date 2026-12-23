"""Real translated sentences where て joins two clauses and nothing else is new to the owner.
Run from server/ after ../2026-12-22/gather.py. Read-only on the app's data."""

import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

JOINING = {"te.and", "te.cause"}
# Ticked, or carried by the word it stands on, or landed in an earlier round.
FAMILIAR = JOINING | set(
    "copula-forms da de.means de.place desu e ga.subject ga.object ka.question kara.from made masu-stem"
    " mo.also nai ne ni.goal ni.place ni.target ni.time ni.purpose ni.result ni.agent ni.rate no.link"
    " relative.no-as-subject o.object o.motion ta to.and to.with wa.topic wa.contrast yo masu nai-form te-ta"
    " i-adjective-forms na-final".split()
)

candidates = json.loads(Path("../data/hmm-candidates.json").read_text(encoding="utf-8"))
for c in sorted(candidates, key=lambda c: -c["weakest"]):
    items = {item for item, *_ in c["grammar"]}
    if not items & JOINING or items - FAMILIAR or c["weakest"] < 0.66 or not 10 <= len(c["text"]) <= 24:
        continue
    joints = [c["text"][:end] for item, _, end, _ in c["grammar"] if item in JOINING]
    if all(len(joint) == len(c["text"].rstrip("。！？")) for joint in joints):
        continue
    print(f"{c['weakest']:.2f}  {c['text']}  | {c['english']}")
