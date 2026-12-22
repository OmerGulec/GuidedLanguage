"""Short stretches of translated chats, words nearly all known to the owner, around a line whose
"who" is left out. Read-only on the app's data."""

import re
import sqlite3
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from core.cards import Card
from core.memory import recall
from core.settings import Settings
from core.state import derive
from store.events import history

DATA = Path("../data")
settings, now = Settings(), datetime.now(UTC)
users = sqlite3.connect(f"file:{DATA / 'users.sqlite'}?mode=ro", uri=True)
account = users.execute("SELECT id FROM accounts").fetchone()[0]
state = derive([event for _, event in history(users, account)], settings)
known = {
    item
    for card_id, held in state.cards.items()
    if held.passed and recall(held.memory, now, settings) >= 0.5
    for item in Card.parse(card_id).items
}

pack = sqlite3.connect(f"file:{DATA / 'packs/ja/pack.sqlite'}?mode=ro", uri=True)
grammar = {row[0] for row in pack.execute("SELECT id FROM grammar")}
chats = defaultdict(list)
for text, number, speaker, passage, japanese, english in pack.execute(
    "SELECT l.text, l.number, l.speaker, p.id, p.text, t.english FROM line_translations t"
    " JOIN lines l ON l.text = t.text AND l.number = t.number JOIN passages p ON p.id = l.passage"
    " ORDER BY l.text, l.number"
):
    chats[text].append((number, speaker, passage, japanese, english))
wanted = {line[2] for lines in chats.values() for line in lines}
unknown = defaultdict(list)
for passage, item, spelling in pack.execute(
    "SELECT passage, item, spelling FROM occurrences NOT INDEXED"
):
    if passage in wanted and item not in grammar and item not in known:
        unknown[passage].append(spelling)

bare = re.compile(r"[てで](もら|くれ|あげ)")
named = re.compile("私|僕|俺|自分|彼|誰|@")
shown = 0
for text, lines in chats.items():
    for at in range(2, len(lines) - 2):
        window = lines[at - 2 : at + 3]
        line = lines[at][3]
        if not bare.search(line) or named.search(line) or not 6 <= len(line) <= 26:
            continue
        missing = [unknown[w[2]] for w in window]
        if missing[2] or sum(map(len, missing)) > 4 or max(map(len, missing)) > 2:
            continue
        print(f"\n{text}")
        for (_number, speaker, _, japanese, english), gaps in zip(window, missing, strict=True):
            print(f"  {speaker}: {japanese} | {english} {gaps or ''}")
        shown += 1
print(shown)
