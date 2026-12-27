"""Takes the judges' answers of a round back to the batches' own numbers: unplant.py ROUND BATCH..."""

import json
import sys

from places import JUDGING, LEAN

# isort: split
# What places.py has made importable.
from build import in_round, verdicts

rnd = int(sys.argv[1])
found = planted = 0
for name in sys.argv[2:]:
    for side, file in (("a", "fair.json"), ("b", "fair-b.json")):
        said = json.loads((JUDGING / f"{name}-r{rnd}-{side}.json").read_text(encoding="utf-8"))
        m = json.loads((JUDGING / f"{name}-r{rnd}-{side}.map.json").read_text(encoding="utf-8"))
        if len(said) != len(m):
            print(
                name,
                side,
                len(said),
                "of",
                len(m),
                [str(i) for i in range(1, len(m) + 1) if str(i) not in said][:20],
            )
        v = verdicts(said)
        out = {}
        back = 0
        for i, (k, n) in enumerate(m, 1):
            if str(i) not in said:
                continue
            if k == "q":
                out[n] = said[str(i)]
                back += v[str(i)] != "fair"
            else:
                planted += 1
                found += v[str(i)] != "fair"
        out = dict(sorted(out.items(), key=lambda x: int(x[0])))
        (LEAN / name / in_round(file, rnd)).write_text(
            "{\n"
            + ",\n".join(
                f"{json.dumps(n)}: {json.dumps(x, ensure_ascii=False)}" for n, x in out.items()
            )
            + "\n}\n",
            encoding="utf-8",
        )
        print(name, side, len(out), "judged", back, "sent back")
print("planted found", found, "of", planted)
