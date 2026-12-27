"""Several sets of wrong readings for one word in the questions of a round, to keep one that passes: variants.py ROUND BATCH WORD RIGHT SET... ; a set is a、b、c."""

import json
import random
import sys

from places import JUDGING

# isort: split
# What places.py has made importable.
import readings

rnd, name, word, right, *sets = sys.argv[1:]
q = JUDGING / f"readings-r{rnd}-1.md"
k = JUDGING / f"readings-r{rnd}-1.key.json"
keep = [
    (e, line.split(" | ")[1])
    for e, line in zip(
        json.loads(k.read_text(encoding="utf-8")), q.read_text(encoding="utf-8").splitlines()
    )
    if "planted" in e
]
ch = random.Random(rnd)
for s in sets:
    w = s.split("、")
    p = {"word": word, "reading": right, "wrong_readings": w}
    print(s, "middle" if readings.in_the_middle(p) else "", readings.faults(p, set()))
    c = [right, *w]
    ch.shuffle(c)
    keep.append(
        (
            {"what": "new", "batch": name, "word": word, "id": s, "right": "abcd"[c.index(right)]},
            " ".join(f"{letter} {x}" for letter, x in zip("abcd", c)),
        )
    )
ch.shuffle(keep)
q.write_text(
    "".join(f"{i}. {e['word']} | {t}\n" for i, (e, t) in enumerate(keep, 1)), encoding="utf-8"
)
k.write_text(json.dumps([e for e, _ in keep], ensure_ascii=False), encoding="utf-8")
