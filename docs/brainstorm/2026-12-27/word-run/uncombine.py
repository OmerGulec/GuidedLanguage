"""Takes the answers to the questions of several batches back to each: uncombine.py ROUND"""

import collections
import json
import sys

from places import JUDGING, LEAN

# isort: split
# What places.py has made importable.
from build import in_round, verdicts

rnd = sys.argv[1]
files = collections.defaultdict(dict)
found = pl = 0
b = json.loads((JUDGING / f"all-r{rnd}-blind.json").read_text(encoding="utf-8"))
for i, (name, r, n) in enumerate(
    json.loads((JUDGING / f"all-r{rnd}-blind.map.json").read_text(encoding="utf-8")), 1
):
    files[(name, in_round("blind.json", r))][n] = b[str(i)]
for side, file in (("a", "fair.json"), ("b", "fair-b.json")):
    s = json.loads((JUDGING / f"all-r{rnd}-{side}.json").read_text(encoding="utf-8"))
    v = verdicts(s)
    for i, (k, x) in enumerate(
        json.loads((JUDGING / f"all-r{rnd}-{side}.map.json").read_text(encoding="utf-8")), 1
    ):
        if k == "p":
            pl += 1
            found += v[str(i)] != "fair"
        else:
            files[(x[0], in_round(file, x[1]))][x[2]] = s[str(i)]
for (name, f), d in files.items():
    d = dict(sorted(d.items(), key=lambda x: int(x[0])))
    (LEAN / name / f).write_text(
        "{\n"
        + ",\n".join(f"{json.dumps(n)}: {json.dumps(x, ensure_ascii=False)}" for n, x in d.items())
        + "\n}\n",
        encoding="utf-8",
    )
print("planted found", found, "of", pl)
