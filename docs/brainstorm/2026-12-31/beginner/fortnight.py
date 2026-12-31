"""The first days one by one: `fortnight.py DAYS`. What is taught, how many cards, and the time.

New is planned once the reviews are answered, as in the app: a review passed can let a lesson
through. `years.py` plans both at once, as the app's own simulator does, which only shifts lessons
by a day or two.

A card takes 9 seconds and a new word's page 21 more. A lesson is read at 200 English words and 150
Japanese characters a minute, a beginner's pace and a guess."""

import re
import sys
from dataclasses import replace

from common import beginner, world
from quick import FastSimulation

import sim.learner
from store.paths import ROOT

LESSONS = ROOT / "content" / "ja" / "grammar"
UNSEEN = re.compile(r"^## (?:Notes|Further reading)", flags=re.M)
CARD, WORD_PAGE = 9 / 60, 21 / 60


def lesson_minutes(item):
    text = (LESSONS / f"{item}.md").read_text(encoding="utf8").split("+++", 2)[2]
    text = UNSEEN.split(text)[0]
    english = len(re.findall(r"[A-Za-z']+", text))
    japanese = len(re.findall(r"[぀-ヿ一-鿿]", text))
    return english / 200 + japanese / 150


class ReviewsFirst(FastSimulation):
    def _study_day(self):
        plan, reviewed = sim.learner.plan, False

        def new_after_reviews(*arguments):
            nonlocal reviewed
            today = plan(*arguments)
            if not reviewed:
                reviewed, today = True, replace(today, new=())
            return today

        sim.learner.plan = new_after_reviews
        try:
            super()._study_day()
        finally:
            sim.learner.plan = plan


def main():
    w = world()
    ranking, pages = w.ranking, w.pages.by_word

    def written(item):
        first = ranking.first_spellings.get(item, ranking.spellings.get(item))
        return first or (pages[item].reading if item in pages else item)

    learner = beginner(w, ReviewsFirst)
    for day in range(1, int(sys.argv[1]) + 1):
        before = {*learner.state.introduced, *learner.state.marks}
        learner.run(1)
        new = [item for item in learner.state.introduced if item not in before]
        lessons = [item for item in new if item in ranking.grammar]
        words = [item for item in new if item not in ranking.grammar]
        record = learner.days[-1]
        lesson_time = sum(map(lesson_minutes, lessons))
        cards = record.reviews + record.new
        total = cards * CARD + len(words) * WORD_PAGE + lesson_time
        _, read, *_ = learner.words_read.get(record.day, (0, 0))
        print(
            f"{day}: {cards} cards, lessons {lesson_time:.0f} min, all {total:.0f} min,"
            f" then {read} words read | {'、'.join(lessons)} | {'、'.join(map(written, words))}"
        )


if __name__ == "__main__":
    main()
