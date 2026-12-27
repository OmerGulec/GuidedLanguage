"""Prints written words with their sentences, short: look.py BATCH PART [FROM TO]"""

import json
import sys

from places import LEAN, PARTS

b, n, *r = sys.argv[1:]
plan = json.loads((PARTS / f"{b}-{n}.json").read_text(encoding="utf-8"))
ws = json.loads((LEAN / b / "words.json").read_text(encoding="utf-8"))["words"][plan["from"] :]
w = json.loads((LEAN / b / f"written-{n}.json").read_text(encoding="utf-8"))
a, z = (int(x) for x in r) if r else (0, 999)
if a == 0:
    print(
        "; ".join(
            f"{k} {c['means']}: {c['word']} {c['reading']} {c['word_means']}"
            for k, c in w["kanji"].items()
        )
    )
for x, m in list(zip(ws, w["words"]))[a:z]:
    s = x["sentences"]
    sh = s[m.get("shown", 1) - 1]
    q = m.get("asked", 2)
    print(
        f"## {x['word']} ({x['reading']}): {m.get('means', x['means'])}{' *' if 'means' in m else ''}\n  H {m['hook']}\n  S {sh['text']} | {sh['english']}"
    )
    if q:
        t = s[q - 1]
        print(
            f"  Q {t['text'][: t['start']]}[{m.get('answer', x['word'])}]{t['text'][t['start'] :]} | {t['english']} | {'/'.join(m.get('forms', m['wrong']))}"
        )
    else:
        print("  Q null")
    print(f"  W {'、'.join(m['wrong'])}  R {'、'.join(m.get('wrong_readings', []))}")
    for y in m.get("mixed", []):
        print(f"  M {y['word']} {y['reading']} {y['means']}: {y['apart']}")
    for f, y in m.get("why", {}).items():
        print(f"  not {f}: {y}")
