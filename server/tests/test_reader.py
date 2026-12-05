from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.library import load_library
from api.reader import Reading
from core.settings import Settings
from store.texts import read_passage
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database

LIBRARY = load_library(FIXTURE, Settings())


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    client = app_client(owner_database(tmp_path))
    client.post("/api/session", json=OWNER)
    return client


def test_the_reader_counts_down_the_days_reading_then_reads_on_never_repeating(
    client: TestClient,
) -> None:
    beyond = 2
    read: list[str] = []
    left: list[int] = []
    for n in range(Settings().reading_per_day + beyond):
        reading = Reading.model_validate(client.get("/api/reader/next").json())
        assert reading.passage is not None and reading.passage.id not in read
        assert reading.passage.translation is not None
        read.append(reading.passage.id)
        left.append(reading.left)

        when = (NOW - timedelta(minutes=5) + timedelta(seconds=n)).isoformat()
        payload = {"kind": "read", "passage": reading.passage.id, "modality": "reading"}
        event = {"id": f"r{n}", "at": when, "payload": payload}
        assert client.post("/api/events", json=[event]).json()["refused"] == []

    assert left == [*range(Settings().reading_per_day, 0, -1), *[0] * beyond]
    assert client.get("/api/today").json()["reading"] == 0


def test_a_passage_names_its_source_and_links_to_it_there(client: TestClient) -> None:
    reading = Reading.model_validate(client.get("/api/reader/next").json())
    assert reading.passage is not None

    stored = read_passage(LIBRARY.db, reading.passage.id)
    assert stored is not None
    assert reading.passage.source.name == "Tatoeba"
    assert reading.passage.source.link == f"https://tatoeba.org/en/sentences/show/{stored.position}"
