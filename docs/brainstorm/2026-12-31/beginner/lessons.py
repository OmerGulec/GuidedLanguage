"""When each band of grammar is taught, and whether the question a lesson ends on can be read but
for the point itself: `lessons.py DAYS`."""

import sys

from common import beginner, world
from halves import band
from quick import FastSimulation

from core.cards import Card
from core.days import next_boundary
from core.pack import Column
from core.passages import card_passages
from core.plan import plan, readable_gaps
from core.unknowns import unknowns
from core.values import values


def main():
    w = world()
    pack, ranking = w.pack, w.ranking
    learner = beginner(w, FastSimulation)
    column_of = {column: number for number, column in enumerate(pack.columns)}
    taught = {}
    for day in range(1, int(sys.argv[1]) + 1):
        now = learner._study_time()
        by = next_boundary(now, w.settings)
        readable = ranking.gaps.keys()
        today = plan(
            learner.state, pack, ranking, "reader", learner.learner.situation, w.settings, now, readable
        )
        cards = [offer for offer in today.new if offer not in pack.grammar]
        cards = [offer for offer in cards if Card.parse(offer).items[0] in pack.grammar]
        if cards:
            state, spellings = learner.state, ranking.spellings
            value = values(state, pack, spellings, w.settings, by, "reading").counted
            unknown = unknowns(value, pack)
            chosen = card_passages(cards, state, value, unknown, pack, column_of, w.eligible)
            for offer in cards:
                item, passage = Card.parse(offer).items[0], chosen.get(offer)
                if passage is None:
                    continue
                own = 1 - value[column_of[Column(item, None)]]
                beside = float(unknown[pack.passage_index[passage]] - own)
                met = sum(i not in pack.grammar for i in state.introduced)
                taught.setdefault(band(pack.grammar[item].position), []).append((day, beside, met))
        learner.run(1)

    for level, found in taught.items():
        (first, _, words_then), (last, _, words_last) = found[0], found[-1]
        nothing = 100 * sum(beside < 0.5 for _, beside, _ in found) / len(found)
        print(
            f"{level}: {len(found)} points, days {first} to {last}, with {words_then} to"
            f" {words_last} words met; nothing else unknown in the question {nothing:.0f}%"
        )


main()
