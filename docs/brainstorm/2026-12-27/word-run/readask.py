"""The reading questions of the pages as they stand now, with known bad ones hidden: readask.py ROUND HALVES BATCH... ; words in only.json (if there) alone."""

import json
import random
import re
import sys

from places import JUDGING, LEAN

# isort: split
# What places.py has made importable.
import build
import fugashi

rnd, halves, *names = sys.argv[1:]
halves = int(halves)
d, t = build.Dictionary(), fugashi.Tagger()
rows = []
only = json.loads((JUDGING / "only.json").read_text(encoding="utf-8")) if rnd != "1" else None
for name in names:
    b = build.load(LEAN / name, d, t)
    for mine, p in zip(b.written["words"], b.pages):
        if "left_out" in mine or p["word"] == p["reading"]:
            continue
        if only is None or [name, p["word"]] in only:
            rows.append(
                (
                    {"what": "new", "batch": name, "id": p["id"], "word": p["word"]},
                    p["reading"],
                    p["wrong_readings"],
                )
            )
planted = []
for s in ("", "-2"):
    j = json.loads((LEAN / f"readings/judged{s}.json").read_text(encoding="utf-8"))
    k = json.loads((LEAN / f"readings/key{s}.json").read_text(encoding="utf-8"))
    q = (LEAN / f"readings/questions{s}.md").read_text(encoding="utf-8").splitlines()
    for n, why in j["struck"].items():
        e = k[int(n) - 1]
        if e["what"] != "planted" or e["planted"] not in why:
            continue
        c = dict(
            zip(
                "abcd",
                [
                    x[1:].strip()
                    for x in re.split(r" (?=[a-d] )", " " + q[int(n) - 1].split(" | ")[1])[1:]
                ],
            )
        )
        planted.append(
            (
                {**e, "planted": c[e["planted"]]},
                c[e["right"]],
                [v for letter, v in c.items() if letter != e["right"]],
            )
        )
ch = random.Random("readings" + rnd)
ch.shuffle(planted)
ch.shuffle(rows)
each = 20 if rnd == "1" else 8
for h in range(halves):
    part = rows[h::halves] + planted[h * each : (h + 1) * each]
    ch.shuffle(part)
    lines = []
    key = []
    for n, (e, right, wrong) in enumerate(part, 1):
        c = [right, *wrong]
        ch.shuffle(c)
        lines.append(
            f"{n}. {e['word']} | " + " ".join(f"{letter} {x}" for letter, x in zip("abcd", c))
        )
        key.append(
            {
                **e,
                "right": "abcd"[c.index(right)],
                **({"planted": "abcd"[c.index(e["planted"])]} if "planted" in e else {}),
            }
        )
    (JUDGING / f"readings-r{rnd}-{h + 1}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (JUDGING / f"readings-r{rnd}-{h + 1}.key.json").write_text(
        json.dumps(key, ensure_ascii=False), encoding="utf-8"
    )
    print(len(part), "questions in half", h + 1, sum("planted" in e for e in key), "planted")
