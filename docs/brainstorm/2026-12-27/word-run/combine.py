"""The questions of a round of several batches in one file for the blind answers and one for each judge, with known faulty ones hidden: combine.py ROUND PLANTED BATCH[:ITS_ROUND]..."""

import json
import random
import sys

from places import JUDGING, LEAN

# isort: split
# What places.py has made importable.
from build import in_round, read, verdicts

rnd, n_pl, *names = sys.argv[1:]
n_pl = int(n_pl)


def blocks(p):
    return dict(
        b.strip().split(". ", 1) for b in ("\n" + p.read_text(encoding="utf-8")).split("\n## ")[1:]
    )


bad = []
for old in [f"words-{n:02}" for n in range(1, 16)]:
    a, b = (verdicts(read(LEAN / old / f)) for f in ("fair.json", "fair-b.json"))
    q = blocks(LEAN / old / "judge.md")
    bad += [
        (old, n, t)
        for n, t in q.items()
        if a and b and a.get(n) not in (None, "fair") and b.get(n) not in (None, "fair")
    ]
random.Random("planted").shuffle(bad)
used = JUDGING / "used.json"
had = {tuple(x) for x in json.loads(used.read_text(encoding="utf-8"))}
bad = [x for x in bad if (x[0], x[1]) not in had]
rows = []
qs = []
for nm in names:
    name, _, r = nm.partition(":")
    r = int(r or rnd)
    rows += [
        ("q", [name, r, n], t) for n, t in blocks(LEAN / name / in_round("judge.md", r)).items()
    ]
    qs += [
        ([name, r, line.split(". ", 1)[0]], line.split(". ", 1)[1])
        for line in (LEAN / name / in_round("questions.md", r))
        .read_text(encoding="utf-8")
        .splitlines()
    ]
random.Random(f"blind{rnd}").shuffle(qs)
(JUDGING / f"all-r{rnd}-blind.md").write_text(
    "\n".join(f"{i}. {t}" for i, (_, t) in enumerate(qs, 1)) + "\n", encoding="utf-8"
)
(JUDGING / f"all-r{rnd}-blind.map.json").write_text(json.dumps([k for k, _ in qs]))
for side in "ab":
    pl = [bad.pop() for _ in range(n_pl)]
    had |= {(x[0], x[1]) for x in pl}
    mix = rows + [("p", f"{o} {n}", t) for o, n, t in pl]
    random.Random(f"{side}{rnd}").shuffle(mix)
    (JUDGING / f"all-r{rnd}-{side}.md").write_text(
        "\n\n".join(f"## {i}. {t}" for i, (_, _, t) in enumerate(mix, 1)) + "\n", encoding="utf-8"
    )
    (JUDGING / f"all-r{rnd}-{side}.map.json").write_text(json.dumps([(k, n) for k, n, _ in mix]))
used.write_text(json.dumps(sorted(had)))
print(len(qs), "questions", len(rows), "to judge")
