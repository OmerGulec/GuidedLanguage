"""An app on the fixture pack with one account, for tests of the API."""

from datetime import datetime
from pathlib import Path

from fastapi.testclient import TestClient

from api.app import create_app
from api.word_pages import NO_WORD_PAGES, WordPages
from store.accounts import create_account
from store.database import open_database
from tests.history import at
from tests.packs import FIXTURE

NOW = at(1, 9)
OWNER = {"email": "owner@example.com", "password": "kana and kanji"}


def owner_database(folder: Path) -> Path:
    path = folder / "users.sqlite"
    create_account(open_database(path), OWNER["email"], OWNER["password"], NOW)
    return path


def app_client(
    users: Path,
    questions: Path | None = None,
    word_pages: WordPages = NO_WORD_PAGES,
    now: datetime = NOW,
) -> TestClient:
    """A client of the app at a fixed instant, not yet signed in, asking the questions written in
    the folder given and none otherwise, and showing the word pages given."""
    app = create_app(users, FIXTURE, clock=lambda: now, questions=questions, word_pages=word_pages)
    return TestClient(app)
