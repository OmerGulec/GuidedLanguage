"""Short translated Tatoeba sentences whose words the owner has reviewed, with each one's grammar.
Run from server/. Read-only on the app's data; writes data/hmm-candidates.json, which holds what the owner
knows and so stays out of the repository."""

import json
import sqlite3
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from core.cards import Card
from core.memory import recall
from core.settings import Settings
from core.state import derive
from store.events import history

DATA = Path("../data")
began = time.monotonic()

settings = Settings()
now = datetime.now(UTC)
users = sqlite3.connect(f"file:{DATA / 'users.sqlite'}?mode=ro", uri=True)
account = users.execute("SELECT id FROM accounts").fetchone()[0]
state = derive([event for _, event in history(users, account)], settings)

held: dict[str, float] = {}
for card_id, card_state in state.cards.items():
    card = Card.parse(card_id)
    if card.rung in ("recognize", "listen") and card_state.passed:
        for item in card.items:
            held[item] = max(held.get(item, 0.0), recall(card_state.memory, now, settings))
words = {item: value for item, value in held.items() if item.startswith("w:")}
grammar_held = {item: value for item, value in held.items() if not item.startswith("w:")}
print(f"{len(words)} words with a passed card, {time.monotonic() - began:.0f} s")
print("above 0.8, 0.7, 0.5:", *(sum(v >= t for v in words.values()) for t in (0.8, 0.7, 0.5)))
print("marks:", " ".join(state.marks))
print("grammar cards:", {k: round(v, 2) for k, v in grammar_held.items()})

pack = sqlite3.connect(f"file:{DATA / 'packs/ja/pack.sqlite'}?mode=ro", uri=True)
sentences = {
    id: (text, english)
    for id, text, english in pack.execute(
        "SELECT p.id, p.text, t.text FROM translations t JOIN passages p ON p.id = t.passage"
        " WHERE p.source = 'tatoeba' AND length(p.text) BETWEEN 7 AND 24"
    )
}
print(f"{len(sentences)} short translated sentences, {time.monotonic() - began:.0f} s")

grammar = {row[0] for row in pack.execute("SELECT id FROM grammar")}
found: dict[str, list[tuple[str, str, int, int, float]]] = defaultdict(list)
for passage, item, spelling, start, end, probability in pack.execute(
    "SELECT passage, item, spelling, start, end, probability FROM occurrences NOT INDEXED"
):
    if passage in sentences:
        found[passage].append((item, spelling, start, end, probability))
print(f"occurrences read, {time.monotonic() - began:.0f} s")

candidates = []
for passage, rows in found.items():
    word_items = {item for item, *_ in rows if item not in grammar}
    if not word_items or not all(words.get(item, 0.0) >= 0.5 for item in word_items):
        continue
    text, english = sentences[passage]
    candidates.append(
        {
            "id": passage,
            "text": text,
            "english": english,
            "words": sorted(word_items),
            "weakest": min(words[item] for item in word_items),
            "grammar": sorted(
                [item, start, end, probability]
                for item, _, start, end, probability in rows
                if item in grammar
            ),
        }
    )
(DATA / "hmm-candidates.json").write_text(
    json.dumps(candidates, ensure_ascii=False), encoding="utf-8", newline="\n"
)
print(f"{len(candidates)} candidates, {time.monotonic() - began:.0f} s")
