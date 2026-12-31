"""The beginner for years: `years.py NAME DAYS [NEW_A_DAY] [ORDER]`.

At days 14, 30 and 60 and every 91 days, what they know goes to `NAME.json` and the day each item
was first met to `NAME-first.json`. ORDER is `pages-first`, the words with a page before the rest;
`one-lesson`, the same with one lesson a day instead of two from the end of N4 on; or
`everyday-first`, the words of the N5 list, then of the N4 list, then as `pages-first`."""

import json
import sys
import time
from dataclasses import replace
from types import SimpleNamespace

from common import OUT, START, beginner, world
from halves import band
from quick import FastSimulation

from api.coverage import Sample
from core.candidates import _held, known

QUARTER = 91
EARLY = (14, 30, 60)


def ordered(w, variant):
    order, pages = w.ranking, w.pages.by_word
    if not variant:
        return order
    level_of = {}
    if variant == "everyday-first":
        lists = json.loads((OUT / "lists.json").read_text())
        for number, level in enumerate(("N5", "N4")):
            for _, item, _ in lists[level]:
                level_of.setdefault(item, number)

    def place(item):
        if item in order.grammar:
            return 0
        return 4 if item not in pages else 1 + level_of.get(item, 2)

    return replace(order, order=tuple(sorted(order.order, key=place)))


def main():
    name, days = sys.argv[1], int(sys.argv[2])
    new_a_day = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    variant = sys.argv[4] if len(sys.argv) > 4 else ""
    w = world()
    order, settings = ordered(w, variant), replace(w.settings, new_budget=new_a_day)
    learner = beginner(w, FastSimulation, settings, order)
    sample = Sample(SimpleNamespace(pack=w.pack, ranking=order))
    shots, began = [], time.time()

    basics = {item for item, point in order.grammar.items() if band(point.position) == "N5 and N4"}
    basics &= order.teachable
    while len(learner.days) < days:
        if variant == "one-lesson" and basics <= learner.state.introduced.keys():
            learner.settings = replace(settings, grammar_cap=1)
        learner.run(1)
        day = len(learner.days)
        if day % QUARTER and day not in EARLY and day != days:
            continue
        state, last = learner.state, learner.days[-QUARTER:]
        held = _held(state)
        coverage = sample.coverage(state, settings, learner._study_time())
        shots.append(
            {
                "day": day,
                "known": sorted(
                    item
                    for item in {*state.introduced, *state.marks}
                    if known(item, state, order, held)
                ),
                "reviews": [d.reviews for d in last],
                "new": [d.new for d in last],
                "words_read": [learner.words_read.get(d.day) for d in last],
                "coverage": {
                    "everything": coverage.known.everything,
                    "one_missing": coverage.known.one_missing,
                    "words": coverage.words,
                    "kinds": {
                        kind: (lines.everything, lines.one_missing)
                        for kind, lines in coverage.kinds.items()
                    },
                },
            }
        )
        first_met = {item: (at.date() - START).days + 1 for item, at in state.introduced.items()}
        (OUT / f"{name}.json").write_text(json.dumps(shots))
        (OUT / f"{name}-first.json").write_text(json.dumps(first_met))
        print(day, round(time.time() - began), "s", len(first_met), "met", flush=True)


main()
