"""Making an account on the first screen (docs/start.md)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.accounts import keep
from store.accounts import account_by_email, account_of, sign_in
from store.database import open_database
from store.events import history
from tests.server import NOW, OWNER, app_client, owner_database

NEW = {"email": "aylin@example.com", "password": "ねこ and テレビ", "zone": "Europe/Istanbul"}
# One in the morning of 4 January in Istanbul, 22:00 of the 3rd in UTC. Four hours later the study
# day has turned there, at 4, and in UTC it has not.
AT_NIGHT = datetime(2027, 1, 3, 22, tzinfo=UTC)
IN_THE_MORNING = datetime(2027, 1, 4, 2, tzinfo=UTC)
SCREENS = (
    "/api/today",
    "/api/study/next?part=new",
    "/api/study/next?part=reviews",
    "/api/reader/next",
    "/api/dictionary",
    "/api/dictionary/words",
    "/api/progress",
    "/api/answers",
    "/api/answers/copy",
    "/api/settings",
    "/api/word-lists",
)


@pytest.fixture
def users(tmp_path: Path) -> Path:
    return owner_database(tmp_path)


def sign_up(client: TestClient, **changed: str) -> str:
    return client.post("/api/account", json={**NEW, **changed}).json()["outcome"]


def test_an_account_is_signed_in_to_at_once_and_keeps_the_days_of_its_device(users: Path) -> None:
    client = app_client(users, now=AT_NIGHT)
    assert client.get("/api/today").status_code == 401
    assert sign_up(client) == "made"
    assert client.get("/api/today").json()["day"] == "2027-01-03"
    assert client.get("/api/settings").json()["zone"] == "Europe/Istanbul"

    later = app_client(users, now=IN_THE_MORNING)
    assert later.post("/api/session", json=NEW | {"password": "neko"}).status_code == 401
    entered = {"email": NEW["email"], "password": NEW["password"]}
    assert later.post("/api/session", json=entered).status_code == 204
    assert later.get("/api/today").json()["day"] == "2027-01-04"
    later.post("/api/session", json=OWNER)
    assert later.get("/api/today").json()["day"] == "2027-01-03"


def test_an_email_with_an_account_is_told_so_and_that_account_is_left_alone(users: Path) -> None:
    client = app_client(users)
    assert sign_up(client, email=" Owner@Example.com ") == "taken"
    assert client.cookies.get("session") is None
    assert client.get("/api/today").status_code == 401
    assert client.post("/api/session", json=OWNER).status_code == 204
    assert client.get("/api/settings").json()["zone"] == "UTC"


def test_no_script_reads_the_session_and_no_other_site_sends_it(users: Path) -> None:
    client = app_client(users)
    made = client.post("/api/account", json=NEW)
    entered = client.post("/api/session", json=OWNER)
    for answer in (made, entered):
        kept = answer.headers["set-cookie"].lower()
        assert "httponly" in kept and "samesite=lax" in kept


def test_a_device_in_a_zone_we_lack_gets_an_account_all_the_same(users: Path) -> None:
    client = app_client(users)
    assert sign_up(client, zone="Etc/Unknown") == "made"
    assert client.get("/api/settings").json()["zone"] == "UTC"


@pytest.mark.parametrize("wrong", [{"email": "aylin"}, {"email": "a b@c"}, {"password": ""}])
def test_no_account_is_made_without_an_email_or_a_password(
    wrong: dict[str, str], users: Path
) -> None:
    client = app_client(users)
    assert client.post("/api/account", json=NEW | wrong).status_code == 422
    db = open_database(users)
    assert db.execute("SELECT COUNT(*) FROM accounts").fetchone() == (1,)


def test_a_new_account_sees_and_changes_nothing_of_the_one_before(users: Path) -> None:
    """Whoever can open the app can make an account, so this is all that keeps them apart."""
    owner = app_client(users)
    owner.post("/api/session", json=OWNER)
    owner.put("/api/settings", json=owner.get("/api/settings").json() | {"new_budget": 3})
    events = [
        {"kind": "introduced", "item": "w:1467640", "reason": "new"},
        {"kind": "reviewed", "card": "w:1467640@猫/recognize", "passed": True, "method": "self"},
        {"kind": "marked", "item": "w:1237410", "status": "known"},
        {"kind": "chosen", "item": "w:1371260", "sentence": "水がない。"},
    ]
    at = NOW.isoformat()
    sent = [{"id": f"o{n}", "at": at, "payload": payload} for n, payload in enumerate(events)]
    assert owner.post("/api/events", json=sent).json()["added"] == len(events)
    before = {screen: owner.get(screen).json() for screen in SCREENS}

    untouched = app_client(owner_database_beside(users))
    sign_up(untouched)
    stranger = app_client(users)
    sign_up(stranger)
    for screen in SCREENS:
        assert stranger.get(screen).json() == untouched.get(screen).json(), screen

    # Nor does anything they send reach the other's answers, under the same ids or by an undo.
    undone = [{"id": "x", "at": at, "payload": {"kind": "retracted", "event": "o1"}}]
    stranger.post("/api/events", json=[*sent[:1], *undone])
    stranger.put("/api/settings", json=stranger.get("/api/settings").json() | {"new_budget": 1})
    after = {screen: app_as_owner(users).get(screen).json() for screen in SCREENS}
    # The time of the last copy is the one thing the first look changed.
    before["/api/answers"]["last_copy"] = after["/api/answers"]["last_copy"]
    assert after == before


def owner_database_beside(users: Path) -> Path:
    folder = users.parent / "beside"
    folder.mkdir()
    return owner_database(folder)


def app_as_owner(users: Path) -> TestClient:
    client = app_client(users)
    client.post("/api/session", json=OWNER)
    return client


def test_the_command_makes_an_account_or_gives_one_a_new_password(users: Path) -> None:
    db = open_database(users)
    account = account_by_email(db, OWNER["email"])
    assert account is not None
    client = app_as_owner(users)
    read = {"kind": "read", "passage": "p1", "modality": "reading"}
    client.post("/api/events", json=[{"id": "e1", "at": NOW.isoformat(), "payload": read}])

    somebody = app_client(users)
    sign_up(somebody)
    assert keep(db, "OWNER@example.com", "a new one", NOW) == "changed"
    # Nobody else is signed out, or in by that password.
    assert somebody.get("/api/settings").status_code == 200
    assert sign_in(db, NEW["email"], "a new one", NOW) is None
    assert account_by_email(db, OWNER["email"]) == account
    assert len(history(db, account)) == 1
    # Whoever got in with the old password is out.
    assert client.get("/api/settings").status_code == 401
    assert sign_in(db, OWNER["email"], OWNER["password"], NOW) is None
    token = sign_in(db, OWNER["email"], "a new one", NOW)
    assert token is not None and account_of(db, token, NOW) == account

    assert keep(db, "third@example.com", "てれび", NOW) == "made"
    assert sign_in(db, "third@example.com", "てれび", NOW) is not None
    assert account_of(db, token, NOW) == account
