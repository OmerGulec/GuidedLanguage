import shutil
from datetime import timedelta
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.library import Viewer, load_library, text_view
from api.reader import Reading, SentenceOffer, TextOffer
from core.settings import Settings
from core.state import EMPTY
from store.texts import read_passage, read_text
from tests.dev import EMAIL, PASSWORD, learner_database
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database

LIBRARY = load_library(FIXTURE, Settings())


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    client = app_client(owner_database(tmp_path))
    client.post("/api/session", json=OWNER)
    return client


def test_the_reader_counts_down_the_days_words_then_reads_on_never_repeating(
    client: TestClient,
) -> None:
    pack = LIBRARY.pack
    expected = Settings().reading_start
    read: list[str] = []
    beyond = 2
    while beyond > 0:
        reading = Reading.model_validate(client.get("/api/reader/next").json())
        assert isinstance(reading.offer, SentenceOffer)
        passage = reading.offer.passage
        assert passage.id not in read and passage.translation is not None
        assert reading.left == max(0, expected)
        beyond -= reading.left == 0
        read.append(passage.id)
        expected -= int(pack.passage_words[pack.passage_index[passage.id]])

        when = (NOW - timedelta(minutes=5) + timedelta(seconds=len(read))).isoformat()
        payload = {"kind": "read", "passage": passage.id, "modality": "reading"}
        event = {"id": f"r{len(read)}", "at": when, "payload": payload}
        assert client.post("/api/events", json=[event]).json()["refused"] == []

    assert client.get("/api/today").json()["reading"] == 0


def test_a_passage_names_its_source_and_links_to_it_there(client: TestClient) -> None:
    reading = Reading.model_validate(client.get("/api/reader/next").json())
    assert isinstance(reading.offer, SentenceOffer)
    source = reading.offer.passage.source

    stored = read_passage(LIBRARY.db(), reading.offer.passage.id)
    assert stored is not None
    assert source.name == "Tatoeba"
    assert source.link == f"https://tatoeba.org/en/sentences/show/{stored.position}"


@pytest.fixture(scope="module")
def texts_open(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The simulator's learner the day after real texts first took over, with texts unread."""
    return learner_database("texts-open", FIXTURE, tmp_path_factory.mktemp("learner"), NOW)


@pytest.fixture
def reader(texts_open: Path, tmp_path: Path) -> TestClient:
    users = tmp_path / texts_open.name
    shutil.copy(texts_open, users)
    client = app_client(users)
    client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
    return client


def offered_text(client: TestClient) -> TextOffer:
    reading = Reading.model_validate(client.get("/api/reader/next").json())
    assert isinstance(reading.offer, TextOffer)
    return reading.offer


def test_a_text_opens_on_the_line_before_its_stretch_with_its_speakers_and_english(
    reader: TestClient,
) -> None:
    offer = offered_text(reader)
    text, stretch = offer.text, offer.stretch

    stored = read_text(LIBRARY.db(), text.id)
    assert stored is not None
    assert [line.passage for line in text.lines] == [line.passage for line in stored.lines]
    assert [line.speaker for line in text.lines] == [line.speaker for line in stored.lines]
    assert 0 <= stretch.first < stretch.last < len(text.lines)
    assert offer.start == max(0, stretch.first - 1)
    assert all(line.translation is not None for line in text.lines)
    assert {
        i for line in text.lines for span in line.spans for i in span.items
    } <= text.items.keys()


def test_a_text_inks_each_word_by_what_it_does_and_draws_what_is_learned_under_it(
    reader: TestClient,
) -> None:
    spans = [span for line in offered_text(reader).text.lines for span in line.spans]
    grammar = LIBRARY.pack.grammar

    taught = [span for span in spans if span.items]
    assert all((span.role == "grammar") == (span.items[0] in grammar) for span in taught)
    assert {span.role for span in spans} >= {"thing", "action", "describing", "grammar"}
    assert {span.status for span in spans} >= {"known", "new"}


def test_every_text_links_to_itself_at_its_source_not_to_where_a_line_was_first_seen() -> None:
    # A line such as よろしくお願いします is one passage, kept with the first chat it was found in.
    viewer = Viewer(EMPTY, np.zeros(len(LIBRARY.pack.columns)), "unknown", Settings())
    for id in LIBRARY.pack.texts:
        stored = read_text(LIBRARY.db(), id)
        view = text_view(LIBRARY, id, viewer)
        assert stored is not None and view is not None

        source = LIBRARY.sources[stored.source]
        assert view.source.name == source.name
        assert view.source.link == source.link.format(position=stored.position)
        assert view.source.license == source.license


def test_a_text_read_or_skipped_is_never_offered_again(reader: TestClient) -> None:
    when = (NOW - timedelta(minutes=5)).isoformat()
    offered: list[str] = []
    for turn in range(6):
        text = offered_text(reader).text
        offered.append(text.id)
        if turn % 3 == 1:
            done = [{"kind": "skipped", "text": text.id, "reason": "another"}]
        else:
            done = [
                {"kind": "read", "passage": line.passage, "modality": "reading", "text": text.id}
                for line in text.lines
            ]
        events = [{"id": f"{turn}-{n}", "at": when, "payload": p} for n, p in enumerate(done)]
        assert reader.post("/api/events", json=events).json()["refused"] == []

    assert len(set(offered)) == len(offered)
