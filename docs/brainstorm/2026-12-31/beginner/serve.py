"""The app for the beginner on the morning of given days, an account a day on one server, for
`first_days.mjs`: `serve.py PORT DAY...`. They sign in as `dayN@example.com`, password `learner`."""

import sys

import uvicorn
from common import OUT, PACK, beginner, world
from quick import FastSimulation

from api.app import create_app, now
from api.web import BUILD
from store.accounts import create_account
from store.database import open_database
from store.events import append
from tests.dev import ending_yesterday


def main():
    port, days = int(sys.argv[1]), {int(day) for day in sys.argv[2:]}
    w = world()
    learner = beginner(w, FastSimulation)
    path = OUT / f"days-{port}.sqlite"
    for stale in OUT.glob(f"{path.name}*"):
        stale.unlink()
    db, today = open_database(path), now()
    for day in range(1, max(days) + 1):
        if day in days:
            account = create_account(db, f"day{day}@example.com", "learner", today)
            append(db, account, ending_yesterday(learner.events, today, w.settings), today)
        learner.run(1)
    db.close()
    pages = w.pages
    del learner, w
    app = create_app(path, PACK, now, built_web=BUILD, word_pages=pages)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


main()
