"""Twenty finished questions of each batch, drawn at random, with their wrong readings: draw.py SEED BATCH..."""

import random
import sys

from places import LEAN

# isort: split
# What places.py has made importable.
import build
import fugashi

d, t = build.Dictionary(), fugashi.Tagger()
for name in sys.argv[2:]:
    b = build.load(LEAN / name, d, t)
    asked = build.rounds(b.folder)
    now = b.now
    ok = [i for i, q in now.items() if not build.standing(q, asked)]
    pick = random.Random(sys.argv[1] + name).sample(ok, 20)
    print("##", name, len(ok), "finished")
    for i in pick:
        mine, p = b.by_id[i]
        q = now[i]
        print(
            f"{p['word']} ({p['reading']}) {p['means']} | {q.line} | {q.answer} / {'、'.join(o['form'] for o in p['gap']['others'])} | R {'、'.join(p['wrong_readings'])}"
        )
