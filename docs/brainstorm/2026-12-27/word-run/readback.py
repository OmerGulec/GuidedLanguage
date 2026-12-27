"""What the judge of the readings said, against the key and the known bad ones: readback.py ROUND HALVES"""

import json
import sys

from places import JUDGING

rnd, halves = sys.argv[1], int(sys.argv[2])
for h in range(1, halves + 1):
    s = json.loads((JUDGING / f"readings-r{rnd}-{h}.json").read_text(encoding="utf-8"))
    k = json.loads((JUDGING / f"readings-r{rnd}-{h}.key.json").read_text(encoding="utf-8"))
    q = (JUDGING / f"readings-r{rnd}-{h}.md").read_text(encoding="utf-8").splitlines()
    a = "".join(s["answers"])
    print(
        "half",
        h,
        len(a),
        "answers of",
        len(k),
        "wrong:",
        [(i + 1, q[i], x) for i, (x, e) in enumerate(zip(a, k)) if x != e["right"]],
    )
    pl = [str(i + 1) for i, e in enumerate(k) if "planted" in e]
    print(
        "planted found",
        sum(n in s["struck"] and (k[int(n) - 1]["planted"] in s["struck"][n]) for n in pl),
        "of",
        len(pl),
        "missed",
        [
            q[int(n) - 1] + " (" + k[int(n) - 1]["planted"] + ")"
            for n in pl
            if not (n in s["struck"] and k[int(n) - 1]["planted"] in s["struck"][n])
        ],
    )
    for n, why in s["struck"].items():
        if n not in pl:
            print(" ", k[int(n) - 1]["batch"], q[int(n) - 1], "right", k[int(n) - 1]["right"], why)
