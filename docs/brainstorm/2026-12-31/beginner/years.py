"""A learner for years: `years.py NAME DAYS [beginner|returning] [now|before]`.

At days 14, 30 and 60 and every 91 days, what they know goes to `NAME.json` and the day each item
was first met to `NAME-first.json`. `before` is the plan as it was before the four changes of
31 December 2026 (common.py, as_before)."""

import json
import sys
import time
from types import SimpleNamespace

from common import OUT, START, as_before, beginner, returning, world
from quick import FastSimulation

from api.coverage import Sample
from core.candidates import _held, known

QUARTER = 91
EARLY = (14, 30, 60)


def main():
    name, days = sys.argv[1], int(sys.argv[2])
    who, rules = [*sys.argv[3:], *("beginner", "now")[len(sys.argv) - 3 :]]
    w = world()
    settings, order = w.settings, as_before(w) if rules == "before" else w.ranking
    learner = {"beginner": beginner, "returning": returning}[who](w, FastSimulation, None, order)
    sample = Sample(SimpleNamespace(pack=w.pack, ranking=order))
    shots, began = [], time.time()

    while len(learner.days) < days:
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
