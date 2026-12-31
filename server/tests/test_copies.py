"""A saved copy of a learner's answers, put back into an account."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.copies import Copy
from api.restore import NoAccount, Restored, restore
from api.settings import LearnerSettings
from store.accounts import create_account
from store.database import open_database
from tests.dev import EMAIL, PASSWORD
from tests.server import NOW, OWNER, app_client
from tests.test_dictionary_api import users_of

SCREENS = (
    "/api/today",
    "/api/progress",
    "/api/dictionary",
    "/api/dictionary/words",
    "/api/dictionary/grammar",
    "/api/study/next?part=reviews",
    "/api/study/next?part=new",
    "/api/settings",
)
CHOSEN = LearnerSettings(new_budget=7, day_start_hour=5)


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("learners")


@pytest.fixture
def owner(folder: Path) -> Path:
    """Two months of answers here and some brought along, the first half from before a word had to
    be typed ahead of a long interval; the last one undone, and settings chosen."""
    users = users_of("back-after-months", folder)
    db = open_database(users)
    db.execute("UPDATE events SET version = 1 WHERE sequence * 2 < (SELECT COUNT(*) FROM events)")
    (last,) = db.execute(
        "SELECT id FROM events WHERE kind = 'Reviewed' ORDER BY sequence DESC LIMIT 1"
    ).fetchone()
    client = signed_in(users)
    payload = {"kind": "retracted", "event": last}
    undo = {"id": "undo", "at": NOW.isoformat(), "payload": payload}
    assert client.post("/api/events", json=[undo]).json() == {"added": 1, "refused": []}
    client.put("/api/settings", json=CHOSEN.model_dump())
    return users


def signed_in(users: Path, email: str = EMAIL, password: str = PASSWORD) -> TestClient:
    client = app_client(users)
    client.post("/api/session", json={"email": email, "password": password})
    return client


def test_an_empty_account_shows_the_same_once_a_copy_is_put_back(
    owner: Path, tmp_path: Path
) -> None:
    client = signed_in(owner)
    saved = client.get("/api/answers/copy")
    assert EMAIL not in saved.text and "argon2" not in saved.text
    copy = Copy.model_validate_json(saved.content)

    users = tmp_path / "elsewhere.sqlite"
    db = open_database(users)
    create_account(db, OWNER["email"], OWNER["password"], NOW)
    assert restore(db, OWNER["email"], copy) == Restored(len(copy.events), 0, settings=True)
    elsewhere = signed_in(users, **OWNER)
    for screen in SCREENS:
        assert elsewhere.get(screen).json() == client.get(screen).json(), screen
    assert Copy.model_validate_json(elsewhere.get("/api/answers/copy").content) == copy

    assert restore(db, OWNER["email"], copy) == Restored(0, len(copy.events), settings=False)
    assert restore(db, "nobody@example.com", copy) == NoAccount()


def test_an_account_made_on_the_first_screen_takes_the_settings_of_a_copy(
    owner: Path, tmp_path: Path
) -> None:
    copy = Copy.model_validate_json(signed_in(owner).get("/api/answers/copy").content)
    users = tmp_path / "elsewhere.sqlite"
    elsewhere = app_client(users)
    made = {**OWNER, "zone": "Europe/Istanbul"}
    assert elsewhere.post("/api/account", json=made).json() == {"outcome": "made"}

    db = open_database(users)
    assert restore(db, OWNER["email"], copy) == Restored(len(copy.events), 0, settings=True)
    assert elsewhere.get("/api/settings").json() == CHOSEN.model_dump()


def test_a_copy_leaves_what_the_account_has(owner: Path) -> None:
    client = signed_in(owner)
    copy = Copy.model_validate_json(client.get("/api/answers/copy").content)
    changed = CHOSEN.model_copy(update={"new_budget": 2})
    client.put("/api/settings", json=changed.model_dump())
    # Asked before the copy is put back, so the server holds a state without its events.
    db = open_database(owner)
    db.execute("DELETE FROM events WHERE sequence % 3 = 0")
    before = signed_in(owner)
    was = before.get("/api/progress").json()

    missing = len(copy.events) // 3
    assert restore(db, EMAIL, copy) == Restored(missing, len(copy.events) - missing, settings=False)
    assert before.get("/api/settings").json()["new_budget"] == 2
    now = before.get("/api/progress").json()
    assert now != was and now == client.get("/api/progress").json()


def test_answers_are_counted_without_those_undone_and_the_last_copy_is_told_of(owner: Path) -> None:
    client = signed_in(owner)
    answers = client.get("/api/answers").json()
    copy = client.get("/api/answers/copy").json()
    reviewed = [event for event in copy["events"] if event["kind"] == "Reviewed"]
    brought_along = [e for e in reviewed if e["payload"]["method"] == "import"]
    assert 0 < answers["brought_along"] == len(brought_along) < len(reviewed)
    assert answers["total"] == len(reviewed) - 1
    assert client.get("/api/answers").json()["last_copy"] == NOW.isoformat()


@pytest.mark.parametrize(
    "event",
    [
        {
            "kind": "Reviewed",
            "version": 99,
            "payload": {"card": "a", "passed": True, "method": "self"},
        },
        {"kind": "Danced", "version": 2, "payload": {}},
        {"kind": "Reviewed", "version": 2, "payload": {"card": "a"}},
        {"kind": "Unchosen", "version": 2, "payload": {"item": "a"}, "at": "2026-11-01T09:00"},
    ],
)
def test_a_file_with_an_event_the_app_cannot_read_is_no_copy(event: dict[str, object]) -> None:
    stored = {"id": "1", "at": NOW.isoformat(), "arrived": NOW.isoformat(), "origin": "ours"}
    file = {"app": "GuidedLanguage", "saved": NOW.isoformat(), "settings": None}
    with pytest.raises(ValueError, match="no event this version"):
        Copy.model_validate({**file, "events": [{**stored, **event}]})
