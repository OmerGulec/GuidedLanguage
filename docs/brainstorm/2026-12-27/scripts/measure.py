"""How long a finished day takes on the app as built, for the review's stand-in learner.
From server/: PYTHONPATH=.:<this folder> uv run python <this folder>/measure.py PACK DAYS SEED...
Run it on two versions of the code to compare them. Each seed runs in a process of its own; the
pack takes about 3 GB."""

import gc
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import compare  # the stand-in; it also swaps parts of core for the plan it tried, put back below
import core.plan
import core.reading
import core.state
import numpy as np
from core.candidates import lessons_waiting
from core.days import study_day
from core.events import Introduced, Read, Reviewed
from core.unknowns import unknowns
from core.values import values
from sim.learner import Simulation

core.plan._reviews = compare._reviews
core.state.due_cards = core.reading.due_cards = compare._due

# Seconds, as in the review: a lesson is about 770 English words and 520 Japanese characters.
CARD, WORD, LESSON = 9, 30, 270
WORDS_A_MINUTE = 10


def day_of(sim, events):
    """What a study day's events took, in minutes."""
    grammar = sim.pack.grammar
    done, read = Counter(), set()
    for event in events:
        match event.payload:
            case Reviewed():
                done["cards"] += 1
            case Introduced(item=item, reason=reason) if item in grammar:
                done["lessons" if reason == "lesson" else "other grammar"] += 1
            case Introduced():
                done["words"] += 1
            case Read(passage=passage):
                read.add(passage)
            case _:
                pass
    reading = sim._words(read)
    minutes = {
        "cards": done["cards"] * CARD / 60,
        "lessons": (done["lessons"] + done["other grammar"]) * LESSON / 60,
        "words": done["words"] * WORD / 60,
        "reading": reading / WORDS_A_MINUTE,
    }
    return {**done, "read": reading, "minutes": sum(minutes.values()), "of": minutes}


def run(loaded, days, seed):
    began = time.time()
    sim = compare.owner(*loaded, seed)
    compare.WAIT.clear()
    sim.__class__ = Simulation
    before = lessons_waiting(sim.state, sim.ranking)
    start = len(sim.events)
    log, cleared, weeks = [], None, {}
    for n in range(1, days + 1):
        first = len(sim.events)
        sim.run(1)
        log.append(day_of(sim, sim.events[first:]))
        at = sim.events[-1].at
        plan = core.plan.plan(sim.state, sim.pack, sim.ranking, "reader", sim.learner.situation, sim.settings, at)
        if cleared is None and len(plan.reviews) + len(plan.later) <= 10 and log[-1]["cards"] < sim.settings.review_cap:
            cleared = n
        if n in (7, 28, 84):
            week = log[-7:]
            unknown = unknowns(values(sim.state, sim.pack, sim.settings, at, "reading"), sim.pack)
            mean = lambda f: round(sum(map(f, week)) / 7, 1)
            weeks[n] = {
                "minutes": mean(lambda d: d["minutes"]),
                **{k: mean(lambda d, k=k: d["of"][k]) for k in ("cards", "lessons", "words", "reading")},
                "words read": mean(lambda d: d["read"]),
                "sentences known %": round(100 * float(np.mean(unknown < 0.5)), 1),
            }
    taught = [e for e in sim.events[start:] if isinstance(e.payload, Introduced) and e.payload.reason == "lesson"]
    last = max((study_day(e.at, sim.settings) for e in taught), default=None)
    print(json.dumps({
        "seed": seed, "cleared": cleared, "lessons waiting": len(before), "taught by day": last and (last - study_day(sim.events[start].at, sim.settings)).days + 1,
        "weeks": weeks, "seconds": round(time.time() - began)}), flush=True)


if __name__ == "__main__":
    loaded = compare.load(Path(sys.argv[1]))
    gc.collect(); gc.freeze()
    for seed in sys.argv[3:]:
        if os.fork() == 0:
            try:
                run(loaded, int(sys.argv[2]), int(seed))
            finally:
                os._exit(0)
    for _ in sys.argv[3:]:
        os.wait()
