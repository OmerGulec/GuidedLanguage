"""A year with and without a card by ear for each word: `ear.py NAME DAYS beginner|returning reader|listener`."""
import json, sys, time
from collections import Counter
from common import OUT, beginner, returning, world
import sim.learner as slow
from core.cards import Card
from core.events import Reviewed
import common
name, days, who, goal = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]

class Ear(slow.Simulation):
    def __init__(self, learner, *a, **k):
        super().__init__(learner, *a, **k)
        object.__setattr__(self.learner, "goal", goal)
        self.rungs = []; self.words_read = {}
    def _read(self, modality, words, value, unknown, at):
        self.words_read[self.day, modality] = words
        return super()._read(modality, words, value, unknown, at) if modality == "reading" else at
    def _values(self, at, modality):
        return None if modality == "listening" else slow.Simulation._values(self, at, modality)
    def _study_day(self):
        kept, before = slow.unknowns, len(self.events)
        slow.unknowns = lambda value, pack: None if value is None else kept(value, pack)
        super()._study_day(); slow.unknowns = kept
        self.rungs.append(Counter(Card.parse(e.payload.card).rung for e in self.events[before:] if isinstance(e.payload, Reviewed)))

w = world(); began = time.time()
L = {"beginner": beginner, "returning": returning}[who](w, Ear)
out = []
while len(L.days) < days:
    L.run(1)
    n = len(L.days)
    if n % 30 == 0 or n == days:
        last = L.days[-30:]; r = sum(L.rungs[-30:], Counter())
        row = {"day": n, "cards": sum(d.reviews for d in last)/len(last), "new": sum(d.new for d in last)/len(last),
               "met": len(L.state.introduced), "rungs": {k: round(v/len(last),1) for k, v in r.items()},
               "full": sum(d.reviews >= 200 for d in last),
               "read": [sum(L.words_read.get((d.day, m), 0) for d in last)/len(last) for m in ("reading", "listening")]}
        out.append(row); (OUT/f"ear-{name}.json").write_text(json.dumps(out)); print(round(time.time()-began), json.dumps(row), flush=True)
