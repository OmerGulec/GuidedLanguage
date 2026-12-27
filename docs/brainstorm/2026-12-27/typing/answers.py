"""The server's own answers for the typing screens: a learner who read a few words right for months
and is to type them today. From `server/`, with PYTHONPATH set to it: `uv run python
../docs/brainstorm/2026-12-27/typing/answers.py FOLDER`."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient

from api.app import create_app
from api.word_pages import read_word_pages
from core.cards import Card
from store.accounts import create_account
from store.database import open_database
from store.paths import PACK

NOW = datetime(2026, 12, 27, 9, tzinfo=UTC)
SIGN_IN = {"email": "learner@example.com", "password": "learner"}
READ_DAYS_AGO = (130, 129, 126, 118, 100, 61)
# Each word with what is typed for it, a picture each.
SCREENS = {
    "1-question": ("割る", []),
    "2-not-that-one": ("割る", ["wareta"]),
    "3-another-one": ("用意", ["junbi"]),
    "4-right": ("用意", ["youi"]),
    "5-another-form": ("割る", ["warimashita"]),
    "6-missed": ("割る", ["われた", "こわした"]),
}

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
users = out / "users.sqlite"
users.unlink(missing_ok=True)
create_account(open_database(users), SIGN_IN["email"], SIGN_IN["password"], NOW)
pages = read_word_pages()
client = TestClient(create_app(users, PACK, lambda: NOW, word_pages=pages))
client.post("/api/session", json=SIGN_IN)

by_spelling = {page.word: page for page in pages.by_word.values() if page.gap is not None}
words = ["割る", "用意", *[w for w in by_spelling if w not in ("割る", "用意")][:18]]
events = [
    {
        "id": f"{word}{ago}",
        "at": (NOW - timedelta(days=ago)).isoformat(),
        "payload": {
            "kind": "reviewed",
            "card": Card((by_spelling[word].id,), word, "recognize").id,
            "passed": True,
            "method": "choice",
        },
    }
    for word in words
    for ago in READ_DAYS_AGO
]
print(client.post("/api/events", json=events).json())

steps = {}
for n in range(len(words)):
    found = client.get("/api/study/next?part=reviews").json()
    step = found["step"]
    if step["kind"] != "card":
        break
    steps.setdefault(step["spelling"], found)
    typed = {
        "id": f"typed{n}",
        "at": NOW.isoformat(),
        "payload": {"kind": "reviewed", "card": step["card"], "passed": True, "method": "typed"},
    }
    client.post("/api/events", json=[typed])
print({word: (found["step"]["rung"], found["left"]) for word, found in steps.items()})

screens = []
for name, (word, tries) in SCREENS.items():
    card = steps[word]["step"]["card"]
    judged = [
        client.post("/api/study/typed", json={"card": card, "typed": typed}).json()
        for typed in tries
    ]
    print(name, judged)
    screens.append(
        {
            "name": name,
            "next": steps[word],
            "answered": len(words) - steps[word]["left"],
            "tries": tries,
            "judged": judged[-1] if judged else None,
        }
    )
(out / "screens.json").write_text(json.dumps(screens, ensure_ascii=False))
