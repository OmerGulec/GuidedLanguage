import random
from dataclasses import replace
from datetime import date

import numpy as np
from numpy.typing import NDArray

from core.candidates import Ranking, ranked
from core.cards import Card
from core.pack import Pack
from core.plan import Situation
from core.settings import Settings
from sim.learner import Learner, Simulation

START = date(2026, 1, 1)
IMPORTED_WORDS = 1000
IMPORT_POOL = 2000
# Of the grammar brought along, one point in two has answers from the other app, given over two
# months of the year before last.
ANSWERED_ELSEWHERE = 2
ANSWERED_DAYS_AGO = (690, 687, 678, 650, 630)
# The most common words, answered in another app for months and then left for as long again.
WORDS_LEFT = 60
LEFT_DAYS_AGO = (330, 327, 320, 300, 230)
TWO_MONTHS = 60
THREE_MONTHS = 90
HEAVY_NEW_BUDGET = 15
# Real texts open for the regular learner in the first months, if the pack has any.
TEXTS_OPEN_BY = 365


def gap_for_every_word(pack: Pack) -> dict[str, str]:
    """As if every word had a gap question written, on the shortest passage that has it."""
    sizes = np.bincount(pack.appearance_passages, minlength=len(pack.passages))
    longest_first = np.argsort(-sizes[pack.appearance_passages], kind="stable")
    columns: list[int] = pack.appearance_columns[longest_first].tolist()
    passages: list[int] = pack.appearance_passages[longest_first].tolist()
    items = [column.item for column in pack.columns]
    return {
        items[column]: pack.passages[passage]
        for column, passage in zip(columns, passages, strict=True)
        if items[column] not in pack.grammar
    }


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
    """About a thousand words brought from another app, mostly but not only the frequent ones, and
    the grammar among them: a part marked known, the rest answered there long ago."""
    simulation = Simulation(Learner("importer", seed=2), pack, ranking, eligible, settings, START)
    pool = ranked(ranking.frequency, excluded=frozenset())[:IMPORT_POOL]
    items = random.Random(2).sample(pool, min(IMPORTED_WORDS, len(pool)))
    answered = [item for item in items if item in ranking.grammar][::ANSWERED_ELSEWHERE]
    simulation.import_answers(
        (Card((item,), None, "sentence").id for item in answered), ANSWERED_DAYS_AGO
    )
    simulation.import_known(item for item in items if item not in answered)
    return simulation


def back_after_months(
    pack: Pack, ranking: Ranking, eligible: NDArray[np.bool_], settings: Settings
) -> Simulation:
    """A learner who left another app and came back here, on the day the first words they read again
    are to be typed into their sentences."""
    learner = Learner("back-after-months", seed=8)
    simulation = Simulation(learner, pack, ranking, eligible, settings, START)
    words = [i for i in ranked(ranking.frequency, ranking.grammar.keys()) if i in ranking.teachable]
    simulation.import_answers(
        (Card((item,), ranking.spellings[item], "recognize").id for item in words[:WORDS_LEFT]),
        LEFT_DAYS_AGO,
    )
    simulation.run(TWO_MONTHS)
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
