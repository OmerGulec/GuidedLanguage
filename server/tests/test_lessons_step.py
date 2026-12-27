"""The Lessons step of the day, as the app serves it to a learner who brought grammar along."""

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from api.study import CardStep, DoneStep, MeetingStep, PageStep, Part, Step
from core.settings import Settings
from tests.dev import EMAIL, PASSWORD, learner_database
from tests.packs import FIXTURE
from tests.server import NOW, app_client

STEP = TypeAdapter[CardStep | PageStep | MeetingStep | DoneStep](Step)
A_DAY = Settings().lessons_per_day


@pytest.fixture(scope="module")
def newcomer(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return learner_database("importer", FIXTURE, tmp_path_factory.mktemp("learner"), NOW)


@pytest.fixture
def client(newcomer: Path, tmp_path: Path) -> TestClient:
    users = tmp_path / "users.sqlite"
    users.write_bytes(newcomer.read_bytes())
    client = app_client(users)
    client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
    return client


@pytest.fixture
def send(client: TestClient) -> Callable[..., None]:
    sent = 0

    def post(**payload: object) -> None:
        nonlocal sent
        sent += 1
        when = NOW - timedelta(minutes=5) + timedelta(seconds=sent)
        event = {"id": f"sent-{sent}", "at": when.isoformat(), "payload": payload}
        assert client.post("/api/events", json=[event]).json() == {"added": 1, "refused": []}

    return post


def step(client: TestClient, part: Part) -> CardStep | PageStep | MeetingStep | DoneStep:
    return STEP.validate_python(client.get(f"/api/study/next?part={part}").json()["step"])


def left(client: TestClient, part: str) -> int:
    return client.get("/api/today").json()[part]


def page(client: TestClient) -> PageStep:
    shown = step(client, "lessons")
    assert isinstance(shown, PageStep) and shown.reason == "lesson"
    return shown


def test_lessons_teach_the_days_points_and_then_ask_each(
    client: TestClient, send: Callable[..., None]
) -> None:
    assert left(client, "lessons") == A_DAY

    taught: list[str] = []
    for _ in range(A_DAY):
        item = page(client).item.id
        send(kind="introduced", item=item, reason="lesson")
        taught.append(item)

    asked: list[str] = []
    while isinstance(shown := step(client, "lessons"), CardStep):
        assert shown.marked
        asked.append(shown.item.id)
        send(kind="reviewed", card=shown.card, passed=True, method="self")
    assert isinstance(shown, DoneStep)
    assert asked == [item for item in taught if item in asked] and asked

    today = client.get("/api/today").json()
    assert (today["lessons"], today["lessons_read"]) == (0, A_DAY)
    assert (today["reviewed"], today["met"]) == (0, 0)


def test_a_point_said_known_makes_room_for_the_next_and_is_not_asked(
    client: TestClient, send: Callable[..., None]
) -> None:
    known = page(client).item.id
    send(kind="marked", item=known, status="known", reason="lesson")

    assert page(client).item.id != known
    assert left(client, "lessons") == A_DAY


def test_a_missed_question_comes_back_among_the_reviews(
    client: TestClient, send: Callable[..., None]
) -> None:
    for _ in range(A_DAY):
        send(kind="introduced", item=page(client).item.id, reason="lesson")
    before = left(client, "reviews")
    missed = step(client, "lessons")
    assert isinstance(missed, CardStep)
    send(kind="reviewed", card=missed.card, passed=False, method="self")

    assert left(client, "reviews") == before + 1
    after = step(client, "lessons")
    assert not isinstance(after, CardStep) or after.card != missed.card


def test_new_opens_with_lessons_left_and_offers_no_grammar_ahead_of_them(
    client: TestClient, send: Callable[..., None]
) -> None:
    for _ in range(Settings().new_budget):
        met = step(client, "new")
        assert isinstance(met, MeetingStep)
        send(kind="introduced", item=met.item.id, reason="new")
    assert left(client, "lessons") == A_DAY
