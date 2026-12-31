"""Whether the beginner can read the sentence each new word is met in, and the one its gap question
asks, on the morning it comes: `meets.py DAYS`."""

import sys

import numpy as np
from common import beginner, world
from quick import FastSimulation

from core.cards import GAP, RECOGNIZE, Card
from core.days import next_boundary
from core.pack import Column
from core.passages import examples
from core.plan import plan, readable_gaps
from core.unknowns import unknowns
from core.values import values

SPANS = ((1, 7), (8, 14), (15, 30), (31, 60))


def main():
    days = int(sys.argv[1])
    w = world()
    pack, pages, spellings = w.pack, w.pages.by_word, w.ranking.spellings
    learner = beginner(w, FastSimulation)
    column_of = {column: number for number, column in enumerate(pack.columns)}
    by_passage = np.argsort(pack.appearance_passages, kind="stable")
    starts = np.searchsorted(
        pack.appearance_passages[by_passage], np.arange(len(pack.passages) + 1)
    )

    def unknown_beside(passage, item, value):
        number = pack.passage_index[passage]
        missing = 0.0
        for row in by_passage[starts[number] : starts[number + 1]].tolist():
            column = pack.appearance_columns[row]
            if pack.columns[column].item != item:
                missing += float(pack.appearance_probabilities[row]) * (1 - value[column])
        return missing

    found = []
    for day in range(1, days + 1):
        now = learner._study_time()
        by = next_boundary(now, w.settings)
        value = values(learner.state, pack, spellings, w.settings, by, "reading").counted
        unknown = unknowns(value, pack)
        readable = readable_gaps(unknown, pack, w.ranking.gaps)
        today = plan(
            learner.state, pack, w.ranking, "reader", learner.learner.situation, w.settings, now, readable
        )
        for card in (Card.parse(offer) for offer in today.new if offer not in pack.grammar):
            item = card.items[0]
            page = pages.get(item)
            if page is None:
                continue
            if card.rung == GAP and page.gap is not None:
                found.append((day, "gap question", unknown_beside(page.gap.passage, item, value)))
            first = card.rung == RECOGNIZE and item not in learner.state.introduced
            other = w.pages.spellings.get(item)
            as_written = other is not None and other.spelling == card.spelling and other.passage
            passage = as_written or page.passage
            if not first or passage not in pack.passage_index:
                continue
            found.append((day, "sentence met in", unknown_beside(passage, item, value)))
            columns = [
                column_of[column]
                for column in (Column(item, card.spelling), Column(item, None))
                if column in column_of
            ]
            for best in examples(columns, 1, value, unknown, pack, w.eligible):
                found.append((day, "the library's easiest", unknown_beside(best, item, value)))
        learner.run(1)

    for kind in ("sentence met in", "the library's easiest", "gap question"):
        for start, end in SPANS:
            beside = [n for day, of, n in found if of == kind and start <= day <= end]
            if beside:
                nothing = 100 * sum(n < 0.5 for n in beside) / len(beside)
                one = 100 * sum(n < 1.5 for n in beside) / len(beside)
                print(
                    f"{kind}, days {start} to {end}: {len(beside)} words, nothing else unknown"
                    f" {nothing:.0f}%, at most one thing {one:.0f}%"
                )


main()
