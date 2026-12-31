"""The quick simulator against the app's own, event by event: `same.py DAYS`."""

import sys
import time

from common import beginner, world
from quick import FastSimulation

from sim.learner import Simulation

w, days = world(), int(sys.argv[1])
learners = [beginner(w, Simulation), beginner(w, FastSimulation)]
for learner in learners:
    began = time.time()
    learner.run(days)
    print(type(learner).__mro__[1].__name__, f"{time.time() - began:.0f} s", len(learner.events))
own, quick = learners
assert own.events == quick.events and own.state == quick.state
print("the same for", days, "days")
