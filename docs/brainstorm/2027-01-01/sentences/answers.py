"""The sentence under an answer, chosen as before and as now, for a random sample of the cards of
somebody who brings 1,400 words, after DAYS days: `answers.py DAYS COUNT`, from `server/` as the
scripts of 2026-12-31/beginner are run. Writes `data/beginner/answers.json`, the two choices of
each card shuffled so that a reader can't tell which is which, and the key beside them."""

import json
import random
import sqlite3
import sys
from dataclasses import replace

import numpy as np
from common import OUT, returning, world
from quick import FastSimulation

from core.cards import Card
from core.days import next_boundary
from core.passages import card_passages
from core.unknowns import unknowns
from core.values import values
from store.paths import PACK


def main():
    days, count = int(sys.argv[1]), int(sys.argv[2])
    w = world()
    pack = w.pack
    before = replace(pack, appearance_said=np.ones_like(pack.appearance_said))
    learner = returning(w, FastSimulation)
    learner.run(days)

    by = next_boundary(learner._study_time(), w.settings)
    value = values(learner.state, pack, w.ranking.spellings, w.settings, by, "reading").counted
    unknown = unknowns(value, pack)
    index = {column: number for number, column in enumerate(pack.columns)}
    held = sorted(
        {Card.parse(card).items[0] for card in learner.state.cards}
        - set(pack.grammar)
    )
    chance = random.Random(7)
    words = chance.sample(held, count)
    cards = []
    for n, item in enumerate(words):
        # Half in the spelling they are taught in, half in kana, as cards brought from elsewhere are.
        spelling = w.ranking.spellings.get(item) if n % 2 == 0 else None
        cards.append(Card((item,), spelling, "recognize").id)

    now = card_passages(cards, learner.state, value, unknown, pack, index, w.eligible)
    then = card_passages(cards, learner.state, value, unknown, before, index, w.eligible)

    db = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)

    def sentence(passage):
        text = db.execute("select text from passages where id = ?", (passage,)).fetchone()[0]
        row = db.execute("select text from translations where passage = ?", (passage,)).fetchone()
        return {"passage": passage, "text": text, "english": row[0] if row else None}

    shown, key = [], []
    for card in cards:
        item = Card.parse(card).items[0]
        spellings, readings, glosses = db.execute(
            "select spellings, readings, glosses from words where id = ?", (item,)
        ).fetchone()
        choices = [("then", then[card]), ("now", now[card])]
        chance.shuffle(choices)
        shown.append(
            {
                "card": len(shown) + 1,
                "word": (json.loads(spellings) or json.loads(readings))[0],
                "reading": json.loads(readings)[0],
                "means": "; ".join(json.loads(glosses)[:3]),
                "asked_in": Card.parse(card).spelling or "kana",
                "sentences": [None if p is None else sentence(p) for _, p in choices],
            }
        )
        key.append({"card": len(key) + 1, "order": [name for name, _ in choices]})

    (OUT / "answers.json").write_text(json.dumps(shown, ensure_ascii=False, indent=1))
    (OUT / "answers-key.json").write_text(json.dumps(key, indent=1))
    changed = sum(then[c] != now[c] for c in cards)
    print(f"{len(cards)} cards, {changed} show another sentence now")


main()
