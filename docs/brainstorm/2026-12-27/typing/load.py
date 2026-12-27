"""What typing adds to the days of a learner of the owner's size: 1,415 words brought from another
app and left for months, most of them fading, then 8 new words a day and at most 200 reviews.

From `server/`, with PYTHONPATH set to it: `uv run python
../docs/brainstorm/2026-12-27/typing/load.py DAYS TYPES`, TYPES being how many of the words they
remember they can type the first time (0.5), or `off` for the app as it was. The words are the
library's, by how common they are; there is no grammar and no reading, so that months take a
minute. The learner forgets as the scheduler expects, which is near what the owner's Renshuu history
says of overdue words (61 to 64 in 100 right); the project's own simulated memory loses them faster,
and its pile never clears at 200 a day, with or without typing."""

import random
import sys
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta

import numpy as np

from api.library import gaps
from api.word_pages import read_word_pages
from core.candidates import Ranking, ranked, ranking
from core.cards import CLOZE, RECOGNIZE, Card
from core.days import study_day
from core.events import Reviewed
from core.memory import recall
from core.pack import Column
from core.settings import Settings
from core.state import derive
from sim.learner import FIRST_ANSWER_PASS, Learner, Simulation
from sim.learners import START
from store.pack import read_eligible, read_pack
from store.paths import PACK
from tests.packs import everywhere, pack_of

WORDS = 1415
POOL = 2600
COURSE = 5000
# Studied for a year in the other app, a third of the words at a time, and left on 5 May.
LEFT_DAYS_AGO = 236
HISTORIES = ((365, 362, 354, 330, 270, 120), (200, 197, 189, 165, 100, 2), (40, 37, 29, 5))


class AsExpected(Simulation):
    """A learner who remembers a word as often as the scheduler expects."""

    def _recall(self, card: str, at: datetime) -> bool:
        held = self.state.cards.get(card)
        chance = FIRST_ANSWER_PASS
        if held is not None:
            chance = recall(held.memory, at, self.settings)
        return self._random.random() < chance

    def _understanding(self, item: str, at: datetime) -> float:
        card = Card((item,), self.ranking.spellings[item], RECOGNIZE).id
        held = self.state.cards.get(card)
        return 0 if held is None else recall(held.memory, at, self.settings)

    def _first_gap(self, card: str, at: datetime) -> bool:
        return self._recall(card, at)


def library() -> Ranking:
    pack = read_pack(PACK)
    return ranking(pack, Settings(), read_eligible(PACK), gaps(read_word_pages(), pack))


def main(order: Ranking, days: int, types: float | None) -> None:
    settings = Settings(new_budget=8, grammar_cap=0)
    if types is None:
        settings = replace(settings, untyped_interval_days=10**5, longest_interval_days=10**5)
    words = [i for i in ranked(order.frequency, order.grammar.keys()) if i in order.teachable]
    words = words[:COURSE]
    # One passage a word, since only the words' order and what may be asked of them matter here.
    pack = pack_of(*((Column(item, order.spellings[item]),) for item in words))
    order = replace(order, grammar={}, order=tuple(words))
    held = random.Random(5).sample(words[:POOL], WORDS)

    learner = Learner("back after months", seed=5, types=types or 0)
    simulation = AsExpected(learner, pack, order, everywhere(pack), settings, START)
    for n, history in enumerate(HISTORIES):
        cards = [Card((i,), order.spellings[i], "recognize").id for i in held[n :: len(HISTORIES)]]
        simulation.import_answers(cards, [LEFT_DAYS_AGO + ago for ago in history])
    # The groups' histories overlap, and the state is made of all of them in order.
    simulation.state = derive(simulation.events, settings, order.gaps)
    due = [c for c in simulation.state.cards.values() if c.due < simulation._study_time()]
    print(
        f"{len(held)} words held, {sum(i in order.gaps for i in held)} with a sentence; {len(due)} due"
    )

    simulation.run(days)
    typed: Counter[int] = Counter()
    right: Counter[int] = Counter()
    for event in simulation.events:
        if isinstance(event.payload, Reviewed) and Card.parse(event.payload.card).rung == CLOZE:
            day = (study_day(event.at, settings) - START).days
            typed[day] += 1
            right[day] += event.payload.passed
    asked = [day.reviews for day in simulation.days]
    print("reviews on each of the first 21 days:", asked[:21])
    print("typed of them:                       ", [typed[n] for n in range(21)])
    print("week  reviews/day  busiest  typed/day  typed right")
    for week in range(0, days // 7):
        span = range(week * 7, week * 7 + 7)
        tried = sum(typed[n] for n in span)
        print(
            f"{week + 1:>4}  {np.mean([asked[n] for n in span]):>11.0f}"
            f"  {max(asked[n] for n in span):>7}  {tried / 7:>9.0f}"
            f"  {sum(right[n] for n in span) / max(1, tried):>10.0%}"
        )


if __name__ == "__main__":
    main(library(), int(sys.argv[1]), None if sys.argv[2] == "off" else float(sys.argv[2]))
