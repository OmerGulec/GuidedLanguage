"""Names the faults of whole batches, the wrong meanings that the dictionary gives for the word itself, and the words whose right reading is the one most like the wrong ones: mid.py BATCH..."""

import collections
import sys

from places import LEAN

# isort: split
# What places.py has made importable.
import build
import fugashi
import readings

from api.word_pages import parts
from langs.ja.dictionary import read_jmdict
from pipeline.build import JMDICT_URL, fetch

real = collections.defaultdict(set)
own = {}
for e in read_jmdict(fetch(JMDICT_URL)):
    own[f"w:{e.id}"] = {part for sense in e.senses for gloss in sense for part in parts(gloss)}
    for s in e.spellings:
        real[s].update(e.readings)
d, t = build.Dictionary(), fugashi.Tagger()
n = mid = 0
for name in sys.argv[1:]:
    b = build.load(LEAN / name, d, t)
    print(name, *b.faults, sep="\n  ")
    for m, p in zip(b.written["words"], b.pages):
        if "left_out" in m:
            continue
        for wrong in p["wrong_meanings"]:
            if own.get(p["id"], set()) & {*parts(wrong)}:
                print("  ", p["word"], p["means"], "| the dictionary has it too:", wrong)
        if p["word"] == p["reading"]:
            continue
        n += 1
        f = readings.faults(p, real[p["word"]])
        if readings.in_the_middle(p):
            mid += 1
            f.append("middle")
        if f:
            print("  ", p["word"], p["reading"], p["wrong_readings"], f)
print(n, "ask a reading; right one in the middle in", mid)
