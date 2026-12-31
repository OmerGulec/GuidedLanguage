"""What the beginner has at each half year of a run of `years.py`: `halves.py NAME`."""

import json
import sys
from statistics import mean

from common import OUT, world

CARD_SECONDS, WORD_PAGE_SECONDS, LESSON_SECONDS = 9, 21, 480
SHOWN = (30, 91)
HALF_YEAR = 182
# Where the authored order goes over from N5 and N4 to N3, and from N3 to N2 and N1.
N3_FROM, N2_FROM = 201, 272


def band(position):
    return "N5 and N4" if position < N3_FROM else "N3" if position < N2_FROM else "N2 and N1"


def main():
    name = sys.argv[1]
    w = world()
    grammar, pages = w.ranking.grammar, w.pages.by_word
    shots = json.loads((OUT / f"{name}.json").read_text())
    first_met = json.loads((OUT / f"{name}-first.json").read_text())
    lists = json.loads((OUT / "lists.json").read_text())
    taught = {"N5 and N4": [], "N3": [], "N2 and N1": []}
    for item, point in grammar.items():
        if point.kind != "system":
            taught[band(point.position)].append(item)

    since = 0
    for shot in shots:
        day = shot["day"]
        if day % HALF_YEAR and day not in SHOWN and shot is not shots[-1]:
            continue
        known, days = set(shot["known"]), len(shot["reviews"])
        met = [item for item, on in first_met.items() if on <= day]
        lately = [item for item, on in first_met.items() if day - days < on <= day]
        new = [i for i, on in first_met.items() if since < on <= day and i not in grammar]
        # Every new word, lesson and gap question is answered once on the day it comes.
        cards = [asked + new for asked, new in zip(shot["reviews"], shot["new"], strict=True)]
        seconds = (
            sum(cards) * CARD_SECONDS
            + sum(i not in grammar for i in lately) * WORD_PAGE_SECONDS
            + sum(i in grammar for i in lately) * LESSON_SECONDS
        )
        print(f"day {day}: {sum(i not in grammar for i in met)} words met")
        for level, rows in lists.items():
            listed = [item for _, item, kind in rows if kind != "grammar"]
            print(f"  {level} words known: {100 * mean(i in known for i in listed):.0f}%")
        for level, items in taught.items():
            print(f"  {level} grammar known: {sum(i in known for i in items)} of {len(items)}")
        print(f"  new words without a page: {sum(i not in pages for i in new)} of {len(new)}")
        print(f"  cards a day: {mean(cards):.0f}, most {max(cards)}")
        full = sum(asked >= w.settings.review_cap for asked in shot["reviews"])
        print(f"  days whose reviews are full: {full}")
        print(f"  minutes a day before reading: {seconds / days / 60:.0f}")
        print(f"  words read a day: {mean(read[1] for read in shot['words_read'] if read):.0f}")
        lines = shot["coverage"]
        everything, one_missing = lines["everything"], lines["one_missing"]
        print(f"  of 100 lines, all known {everything:.0f}, one missing {one_missing:.0f}")
        print("  all known by kind:", {kind: round(v[0]) for kind, v in lines["kinds"].items()})
        if day % HALF_YEAR == 0:
            since = day


if __name__ == "__main__":
    main()
