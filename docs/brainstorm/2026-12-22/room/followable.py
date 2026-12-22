"""How many real chats the owner could follow for ten lines, by words alone: grammar and names are
not counted against a line. Read-only on the app's data."""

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
settings, now = Settings(), datetime.now(UTC)
users = sqlite3.connect(f"file:{DATA / 'users.sqlite'}?mode=ro", uri=True)
account = users.execute("SELECT id FROM accounts").fetchone()[0]
state = derive([event for _, event in history(users, account)], settings)
held: dict[str, float] = {}
for card_id, card_state in state.cards.items():
    card = Card.parse(card_id)
    if card_state.passed:
        for item in card.items:
            held[item] = max(held.get(item, 0.0), recall(card_state.memory, now, settings))
known = {item for item, value in held.items() if value >= 0.5}

pack = sqlite3.connect(f"file:{DATA / 'packs/ja/pack.sqlite'}?mode=ro", uri=True)
grammar = {row[0] for row in pack.execute("SELECT id FROM grammar")}
lines: dict[str, list[str]] = defaultdict(list)
for text, passage in pack.execute("SELECT text, passage FROM lines ORDER BY text, number"):
    lines[text].append(passage)
in_chat = {passage for passages in lines.values() for passage in passages}
english = {row[0] for row in pack.execute("SELECT DISTINCT text FROM line_translations")}
words: dict[str, int] = defaultdict(int)
unknown: dict[str, int] = defaultdict(int)
for passage, item in pack.execute("SELECT passage, item FROM occurrences NOT INDEXED"):
    if passage in in_chat and item not in grammar:
        words[passage] += 1
        unknown[passage] += item not in known
print(f"{len(known)} words known, {len(lines)} chats, {time.monotonic() - began:.0f} s")


def followable(passages: list[str], length: int, share: float, worst: int) -> bool:
    """Some run of `length` lines has at least `share` of its words known, no line more than
    `worst` unknown."""
    for first in range(len(passages) - length + 1):
        run = passages[first : first + length]
        total, missing = sum(words[p] for p in run), sum(unknown[p] for p in run)
        if total and max(unknown[p] for p in run) <= worst and 1 - missing / total >= share:
            return True
    return False


for length in (5, 10, 20):
    for share, worst in ((0.95, 1), (0.90, 2), (0.80, 3)):
        found = {t for t, passages in lines.items() if followable(passages, length, share, worst)}
        print(
            f"{length} lines, {share:.0%} of words, at most {worst} unknown a line:"
            f" {len(found)} chats, {len(found & english)} with English"
        )
print(f"{time.monotonic() - began:.0f} s")
