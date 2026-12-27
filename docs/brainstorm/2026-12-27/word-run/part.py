"""Names the faults a script can find in some of the files written for a batch: part.py BATCH N..."""

import json
import sys

from places import LEAN, PARTS

# isort: split
# What places.py has made importable.
import build
import fugashi
import readings

name, *parts = sys.argv[1:]
chosen = json.loads((LEAN / name / "words.json").read_text(encoding="utf-8"))
d, t = build.Dictionary(), fugashi.Tagger()
cards = {*json.loads((build.CONTENT / "kanji.json").read_text(encoding="utf-8"))} | {
    k for b in build.material.batches("words.json") for k in b["kanji"]
}
for n in parts:
    plan = json.loads((PARTS / f"{name}-{n}.json").read_text(encoding="utf-8"))
    try:
        w = json.loads((LEAN / name / f"written-{n}.json").read_text(encoding="utf-8"))
    except Exception as e:
        print(f"written-{n}.json: {e}")
        continue
    got = [x["word"] for x in w["words"]]
    if got != plan["words"]:
        i = next(
            (i for i, (a, b) in enumerate(zip(got, plan["words"])) if a != b),
            min(len(got), len(plan["words"])),
        )
        print(
            f"written-{n}.json: {len(got)} words, {len(plan['words'])} wanted; they part at {i + 1}: {got[i : i + 1]} / {plan['words'][i : i + 1]}"
        )
        continue
    out = [f"{k}: it has no card" for k in plan["kanji"] if k not in w.get("kanji", {})]
    for k, c in w.get("kanji", {}).items():
        if k not in c["word"]:
            out.append(f"{k}: its word {c['word']} does not hold it")
        if c["reading"] not in d.readings.get(c["word"], set()):
            out.append(f"{k}: {c['word']} is not listed as read {c['reading']}")
    given = {}
    for word, mine in zip(chosen["words"][plan["from"] :], w["words"]):
        if "left_out" in mine:
            print("left out", word["word"], mine["left_out"])
            continue
        try:
            made, f = build.page(word, mine, d, t)
        except Exception as e:
            out.append(f"{word['word']}: {type(e).__name__} {e}")
            continue
        given |= {o: m for o, m in mine["wrong_means"].items() if m}
        if made["word"] != made["reading"]:
            f += [x for x in readings.faults(made, set())]
            if len(made["wrong_readings"]) != 3:
                f.append(f"{len(made['wrong_readings'])} wrong readings")
            if len({made["reading"], *made["wrong_readings"]}) != len(made["wrong_readings"]) + 1:
                f.append("a reading is offered twice")
            if readings.in_the_middle(made):
                f.append(
                    f"the right reading {made['reading']} is the one most like the others ({'、'.join(made['wrong_readings'])}): change one so that it does not stand in the middle"
                )
        out += [f"{word['word']}: {x}" for x in f]
    print(f"written-{n}.json: {len(got)} words, {len(out)} faults")
    print("\n".join(out))
    print(
        "Meanings the page gives for your wrong words: "
        + "; ".join(f"{o} = {m}" for o, m in given.items())
    )
