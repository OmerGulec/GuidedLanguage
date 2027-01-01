"""Sentences a beginner can read, for the pages of the first words New brings them:
`easier.py COUNT`, from `server/` as the scripts of 2026-12-31/beginner are run.

Simulates that beginner until COUNT words with a page have been met, and writes to
`data/beginner/easier.json`, for each, the sentence it is met in (its page's, or that of the
other spelling it begins with) and up to CHOICES others that hold it in that spelling, each with what in it the beginner doesn't know that morning.
A sentence offered follows the rules the pages were chosen by (2026-12-26/lean/material.py):
translated, short, standing by itself, the word in it once and its meaning in the English."""

import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict

import numpy as np
from common import OUT, START, beginner, world
from quick import FastSimulation

from core.events import Introduced
from core.days import next_boundary
from core.pack import Column
from core.values import values
from store.paths import PACK

CHOICES = 6
SHORTEST, LONGEST = 8, 26
SENTENCES = "tatoeba"
OUT_OF_PLACE = re.compile(r"[@＠（）()「」『』…♪☆★～〜＜＞<>]|笑")
STOP = set(
    "to be a an the of in on at for with and or it is as by from up out so do get one one's "
    "someone something not very who which that this way thing".split()
)
# Unknown at this value or below; the measure of docs/beginner.md counts the rest by halves.
UNKNOWN = 0.5
ALIKE = 0.5


def main():
    count = int(sys.argv[1])
    w = world()
    pack, pages = w.pack, w.pages.by_word
    db = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
    texts = {
        passage: (source, text, english)
        for passage, source, text, english in db.execute(
            "select p.id, p.source, p.text, t.text from passages p"
            " join translations t on t.passage = p.id"
        )
    }
    names = {
        id: (json.loads(spellings) or json.loads(readings))[0]
        for id, spellings, readings in db.execute("select id, spellings, readings from words")
    }
    repeated = {
        (passage, item)
        for passage, item in db.execute(
            "select passage, item from occurrences where item like 'w:%'"
            " group by passage, item having count(distinct start) > 1"
        )
    }

    column_of = {column: number for number, column in enumerate(pack.columns)}
    by_passage = np.argsort(pack.appearance_passages, kind="stable")
    starts = np.searchsorted(
        pack.appearance_passages[by_passage], np.arange(len(pack.passages) + 1)
    )
    by_column = defaultdict(list)
    for row in range(len(pack.appearance_columns)):
        by_column[int(pack.appearance_columns[row])].append(int(pack.appearance_passages[row]))

    def missing(passage, item, value):
        """What else in the passage is unknown: its sum, and the items below UNKNOWN."""
        number = pack.passage_index[passage]
        total, named = 0.0, []
        for row in by_passage[starts[number] : starts[number + 1]].tolist():
            column = int(pack.appearance_columns[row])
            other = pack.columns[column].item
            if other == item:
                continue
            gap = float(pack.appearance_probabilities[row]) * (1 - value[column])
            total += gap
            if value[column] <= UNKNOWN and pack.appearance_probabilities[row] >= 1:
                named.append(names.get(other, other))
        return total, named

    def suits(passage, item, meaning):
        if passage not in texts or (passage, item) in repeated:
            return False
        source, text, english = texts[passage]
        if not SHORTEST <= len(text) <= LONGEST:
            return False
        if source != SENTENCES and OUT_OF_PLACE.search(text):
            return False
        # A meaning of empty words alone, as その's "that", can't be looked for.
        return not meaning or bool(meaning & set(re.findall(r"[a-z']+", english.lower())))

    def entry(passage, item, value):
        source, text, english = texts.get(passage, ("", "", ""))
        total, named = missing(passage, item, value)
        return {
            "passage": passage,
            "source": source,
            "text": text,
            "english": english,
            "unknown": round(total, 2),
            "unknown_words": named,
        }

    learner = beginner(w, FastSimulation)
    found, met = [], set()
    while len(found) < count:
        by = next_boundary(learner._study_time(), w.settings)
        value = values(learner.state, pack, w.ranking.spellings, w.settings, by, "reading").counted
        day = (learner.day - START).days + 1
        before = len(learner.events)
        learner.run(1)
        for event in learner.events[before:]:
            payload = event.payload
            if not isinstance(payload, Introduced) or payload.reason not in ("new", "reteach"):
                continue
            item, page = payload.item, pages.get(payload.item)
            if page is None or item in met:
                continue
            met.add(item)
            other = w.pages.spellings.get(item)
            in_other = other is not None and other.first
            written = other.spelling if in_other else None if page.word == page.reading else page.word
            shown = other.passage if in_other and other.passage else page.passage
            meaning = set(re.findall(r"[a-z']+", page.means.lower())) - STOP
            column = column_of.get(Column(item, written))
            places = [] if column is None else by_column[column]
            offered = [
                pack.passages[p]
                for p in places
                if w.eligible[p] and suits(pack.passages[p], item, meaning)
            ]
            ranked = sorted(
                (entry(p, item, value) for p in offered),
                key=lambda e: (e["unknown"], e["source"] != SENTENCES, len(e["text"])),
            )
            kept, said = [], []
            for choice in ranked:
                others = set(choice["unknown_words"]) | {choice["text"]}
                if len(kept) == CHOICES:
                    break
                if all(len(others & earlier) / len(others | earlier) < ALIKE for earlier in said):
                    kept.append(choice)
                    said.append(others)
            found.append(
                {
                    "item": item,
                    "word": page.word,
                    "reading": page.reading,
                    "means": page.means,
                    "order": len(found) + 1,
                    "day": day,
                    "spelling": other.spelling if in_other else None,
                    "page": entry(shown, item, value),
                    "choices": kept,
                }
            )

    (OUT / "easier.json").write_text(json.dumps(found[:count], ensure_ascii=False, indent=1))
    tally = Counter(
        ("none" if f["page"]["unknown"] < 0.5 else "one" if f["page"]["unknown"] < 1.5 else "more")
        for f in found[:count]
    )
    print(dict(tally))


main()
