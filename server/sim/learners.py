import random
from dataclasses import replace
from datetime import date

import numpy as np
from numpy.typing import NDArray

from core.candidates import Ranking, ranked
from core.pack import Pack
from core.plan import Situation
from core.settings import Settings
from sim.learner import Learner, Simulation

START = date(2026, 1, 1)
IMPORTED_WORDS = 1000
IMPORT_POOL = 2000
THREE_MONTHS = 90
HEAVY_NEW_BUDGET = 15
# Real texts open for the regular learner in the first months, if the pack has any.
TEXTS_OPEN_BY = 365


def day_zero(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    return Simulation(Learner("day-zero", seed=1), pack, ranking, eligible, settings, START)


def second_day(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    simulation = Simulation(Learner("second-day", seed=5), pack, ranking, eligible, settings, START)
    simulation.run(1)
    return simulation


def third_day(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    simulation = Simulation(Learner("third-day", seed=6), pack, ranking, eligible, settings, START)
    simulation.run(2)
    return simulation


def importer(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    """About a thousand words brought from another app, mostly but not only the frequent ones."""
    simulation = Simulation(Learner("importer", seed=2), pack, ranking, eligible, settings, START)
    pool = ranked(ranking.frequency, excluded=frozenset())[:IMPORT_POOL]
    simulation.import_known(random.Random(2).sample(pool, min(IMPORTED_WORDS, len(pool))))
    return simulation


def texts_open(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    """The regular learner after the first day Reading offered real texts in place of Tatoeba's
    sentences: on a pack with few texts, the three-month learner has read them all."""
    simulation = Simulation(Learner("texts-open", seed=3), pack, ranking, eligible, settings, START)
    while not simulation.state.texts_read["reading"]:
        if len(simulation.days) == TEXTS_OPEN_BY:
            raise LookupError(f"no real text opened in {TEXTS_OPEN_BY} days")
        simulation.run(1)
    return simulation


def three_months(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    simulation = Simulation(
        Learner("three-months", seed=3), pack, ranking, eligible, settings, START
    )
    simulation.run(THREE_MONTHS)
    return simulation


def heavy_user(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    learner = Learner("heavy-user", seed=4, goal="listener", situation=Situation())
    heavy = replace(settings, new_budget=HEAVY_NEW_BUDGET)
    simulation = Simulation(learner, pack, ranking, eligible, heavy, START)
    simulation.run(THREE_MONTHS)
    return simulation
