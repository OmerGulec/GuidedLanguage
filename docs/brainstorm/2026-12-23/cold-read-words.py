"""The owner's estimated recall today of every word in the six sentences of the cold read, and each one's grammar.
Run from server/. Read-only on the app's data."""

import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

from core.cards import Card
from core.memory import recall
from core.settings import Settings
from core.state import derive
from store.events import history

SENTENCES = (
    "このやり方、誰に教えてもらったの？",
    "これは彼が住んでいる家だ。",
    "医者に来てもらった。",
    "この瞬間を楽しみたい。",
    "ルーシーに私の犬の面倒を見てもらった。",
    "彼は私の名前を呼んだ。",
)
DATA = Path("../data")

sys.stdout.reconfigure(encoding="utf-8")
settings = Settings()
now = datetime.now(UTC)
users = sqlite3.connect(f"file:{DATA / 'users.sqlite'}?mode=ro", uri=True)
account = users.execute("SELECT id FROM accounts").fetchone()[0]
state = derive([event for _, event in history(users, account)], settings)

held: dict[str, dict[str, float]] = {}
for card_id, card_state in state.cards.items():
    card = Card.parse(card_id)
    for item in card.items:
        value = recall(card_state.memory, now, settings) if card_state.passed else 0.0
        rungs = held.setdefault(item, {})
        rungs[card.rung] = max(rungs.get(card.rung, 0.0), value)

pack = sqlite3.connect(f"file:{DATA / 'packs/ja/pack.sqlite'}?mode=ro", uri=True)
grammar = {row[0] for row in pack.execute("SELECT id FROM grammar")}
for sentence in SENTENCES:
    found = pack.execute("SELECT id FROM passages WHERE text = ?", (sentence,)).fetchone()
    print(f"\n{sentence}  {found}")
    if not found:
        continue
    rows = pack.execute(
        "SELECT item, start, end, probability FROM occurrences WHERE passage = ? ORDER BY start",
        found,
    )
    for item, start, end, probability in rows:
        kind = "grammar" if item in grammar else "word"
        rungs = {rung: round(value, 2) for rung, value in held.get(item, {}).items()}
        mark = "marked" if item in state.marks else ""
        print(f"  {kind:8}{sentence[start:end]}\t{item}\t{probability:.2f}\t{rungs or 'never met'} {mark}")
