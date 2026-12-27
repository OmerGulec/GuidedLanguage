"""Judge files of a round with known faulty questions hidden among the new: plant.py ROUND BATCH... writes judging/BATCH-rN-{a,b}.md and its map."""

import json
import random
import sys

from places import JUDGING, LEAN

# isort: split
# What places.py has made importable.
from build import in_round, read, verdicts

PER = 8


def blocks(p):
    out = {}
    for b in ("\n" + p.read_text(encoding="utf-8")).split("\n## ")[1:]:
        n, rest = b.strip().split(". ", 1)
        out[n] = rest
    return out


bad = []
for old in [*(f"words-{n:02}" for n in range(1, 16))]:
    a, b = (verdicts(read(LEAN / old / f)) for f in ("fair.json", "fair-b.json"))
    q = blocks(LEAN / old / "judge.md")
    for n, t in q.items():
        if a and b and a.get(n) not in (None, "fair") and b.get(n) not in (None, "fair"):
            bad.append((old, n, t, a[n], b[n]))
chance = random.Random("planted")
chance.shuffle(bad)
used = JUDGING / "used.json"
had = set(map(tuple, json.loads(used.read_text(encoding="utf-8")))) if used.exists() else set()
bad = [x for x in bad if (x[0], x[1]) not in had]
rnd = int(sys.argv[1])
for name in sys.argv[2:]:
    new = blocks(LEAN / name / in_round("judge.md", rnd))
    for side in "ab":
        planted = [bad.pop() for _ in range(PER)]
        had |= {(x[0], x[1]) for x in planted}
        rows = [("q", n, t) for n, t in new.items()] + [
            ("p", f"{o} {n}", t) for o, n, t, *_ in planted
        ]
        random.Random(f"{name}{side}{rnd}").shuffle(rows)
        (JUDGING / f"{name}-r{rnd}-{side}.md").write_text(
            "\n\n".join(f"## {i}. {t}" for i, (_, _, t) in enumerate(rows, 1)) + "\n",
            encoding="utf-8",
        )
        (JUDGING / f"{name}-r{rnd}-{side}.map.json").write_text(
            json.dumps([(k, n) for k, n, _ in rows]), encoding="utf-8"
        )
used.write_text(json.dumps(sorted(had)))
print(len(bad), "known faulty left")
