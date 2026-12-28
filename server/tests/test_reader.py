import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.library import Viewer, WordView, load_library, text_view
from api.reader import Reading, SentenceOffer, TextOffer
from api.study import MeetingStep, Next
from core.events import Exercised, Read
from core.settings import Settings
from core.state import EMPTY, MOST_WAITING
from core.values import Values
from store.database import open_database
from store.events import history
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


def signed_in(learner: Path, folder: Path, questions: Path | None = None) -> TestClient:
    """A client signed in as a copy of the learner, so that what it does changes only the copy."""
    folder.mkdir(exist_ok=True)
    users = folder / learner.name
    shutil.copy(learner, users)
    client = app_client(users, questions)
    client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
    return client


@pytest.fixture
def reader(texts_open: Path, tmp_path: Path) -> TestClient:
    return signed_in(texts_open, tmp_path)


def offered_text(client: TestClient) -> TextOffer:
    reading = Reading.model_validate(client.get("/api/reader/next").json())
    assert isinstance(reading.offer, TextOffer)
    return reading.offer


def new_text(client: TestClient, texts_open: Path) -> TextOffer:
    """The first text offered that the learner has read nothing of."""
    account = 1
    read = (e.payload for _, e in history(open_database(texts_open), account))
    begun = {payload.text for payload in read if isinstance(payload, Read)}
    while (offer := offered_text(client)).text.id in begun:
        tell(client, {"kind": "skipped", "text": offer.text.id, "reason": "another"})
    return offer


def test_a_text_comes_whole_with_its_stretch_speakers_english_and_register(
    reader: TestClient,
) -> None:
    sent = reader.get("/api/reader/next").json()["offer"]
    offer = TextOffer.model_validate(sent)
    text, stretch = offer.text, offer.stretch

    stored = read_text(LIBRARY.db(), text.id)
    assert stored is not None
    assert sent["text"]["register"] == stored.register and stored.register is not None
    assert text.written == stored.written
    assert [line.passage for line in text.lines] == [line.passage for line in stored.lines]
    assert [line.speaker for line in text.lines] == [line.speaker for line in stored.lines]
    assert 0 <= stretch.first < stretch.last < len(text.lines)
    assert all(line.translation is not None for line in text.lines)
    assert {
        i for line in text.lines for span in line.spans for i in span.items
    } <= text.items.keys()


def test_a_text_carries_the_questions_written_for_it_and_an_answer_is_kept_as_an_exercise(
    texts_open: Path, tmp_path: Path
) -> None:
    offered = new_text(signed_in(texts_open, tmp_path / "unasked"), texts_open)
    assert offered.questions is None
    first = offered.stretch.first
    line = offered.text.lines[first]
    misread = next(item for span in line.spans for item in span.items)
    question = {
        "prompt": "Who is tired?",
        "options": ["A", "B", "Both"],
        "answer": 1,
        "lines": [first],
        "misreadings": {
            "0": {"items": [misread], "note": "B says it of B."},
            "2": {"items": [misread], "note": "Only B says it."},
        },
    }
    folder = tmp_path / "questions"
    folder.mkdir()
    written = [{"text": offered.text.id, "setup": "Two people talk.", "questions": [question]}]
    (folder / "trial.json").write_text(json.dumps(written), encoding="utf-8")

    asked = signed_in(texts_open, tmp_path / "asked", folder)
    offer = new_text(asked, texts_open)
    assert offer.text.id == offered.text.id
    assert offer.questions is not None and offer.questions.questions[0].answer == 1

    answer = {
        "kind": "exercised",
        "exercise": "question",
        "passage": line.passage,
        "passed": False,
        "items": [misread],
        "answer": "Who is tired? A",
    }
    event = {"id": str(uuid4()), "at": NOW.isoformat(), "payload": answer}
    assert asked.post("/api/events", json=[event]).json() == {"added": 1, "refused": []}
    account = 1
    _, kept = history(open_database(tmp_path / "asked" / texts_open.name), account)[-1]
    assert kept.payload == Exercised(line.passage, "question", False, (misread,), "Who is tired? A")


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
    nothing = np.zeros(len(LIBRARY.pack.columns))
    viewer = Viewer(EMPTY, Values(nothing, nothing), Settings())
    for id in LIBRARY.pack.texts:
        stored = read_text(LIBRARY.db(), id)
        view = text_view(LIBRARY, id, viewer)
        assert stored is not None and view is not None

        source = LIBRARY.sources[stored.source]
        assert view.source.name == source.name
        assert view.source.link == source.link.format(position=stored.position)
        assert view.source.license == source.license


def test_a_text_that_comes_back_does_not_ask_its_questions_again(
    texts_open: Path, tmp_path: Path
) -> None:
    offered = new_text(signed_in(texts_open, tmp_path / "unasked"), texts_open)
    question = {
        "prompt": "Who is tired?",
        "options": ["A", "B"],
        "answer": 1,
        "lines": [offered.stretch.first],
        "misreadings": {"0": {"items": ["w:1"], "note": "B says it of B."}},
    }
    written = [{"text": offered.text.id, "setup": "Two people talk.", "questions": [question]}]
    folder = tmp_path / "questions"
    folder.mkdir()
    (folder / "trial.json").write_text(json.dumps(written), encoding="utf-8")
    asked = signed_in(texts_open, tmp_path / "asked", folder)
    assert new_text(asked, texts_open).questions is not None

    lines = offered.text.lines
    stretch = {line.passage for line in lines[offered.stretch.first : offered.stretch.last + 1]}
    outside = next(line.passage for line in lines if line.passage not in stretch)
    tell(
        asked,
        {"kind": "read", "passage": outside, "modality": "reading", "text": offered.text.id},
        NOW - timedelta(days=1),
    )
    while (back := offered_text(asked)).text.id != offered.text.id:
        tell(asked, {"kind": "skipped", "text": back.text.id, "reason": "another"})

    assert back.stretch == offered.stretch
    assert back.questions is None


def test_a_text_read_or_skipped_is_not_offered_again_that_day(reader: TestClient) -> None:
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


def tell(client: TestClient, payload: dict[str, object], when: datetime = NOW) -> None:
    event = {
        "id": uuid4().hex,
        "at": when.isoformat(),
        "payload": payload,
    }
    assert client.post("/api/events", json=[event]).json()["refused"] == []


def reading(client: TestClient) -> Reading:
    return Reading.model_validate(client.get("/api/reader/next").json())


def holding(word: str) -> set[str]:
    """The sentences of the pack that hold a word, in any spelling."""
    pack = LIBRARY.pack
    columns = [i for i, column in enumerate(pack.columns) if column.item == word]
    found: list[int] = pack.appearance_passages[np.isin(pack.appearance_columns, columns)].tolist()
    return {pack.passages[i] for i in found}


def learnable(offer: Reading) -> tuple[str, str]:
    """A word the reader offers to teach that the pack holds in more than one sentence, and the line
    of the text it is in."""
    assert isinstance(offer.offer, TextOffer)
    word = next(
        item
        for item, offered in offer.unmet.items()
        if offered == "learnable" and len(holding(item)) > 1
    )
    line = next(
        line.passage
        for line in offer.offer.text.lines
        if any(word in span.items for span in line.spans)
    )
    return word, line


def meeting(client: TestClient, word: str, passage: str) -> MeetingStep:
    """Chooses a word from a sentence the day before, and meets it."""
    tell(client, {"kind": "chosen", "item": word, "passage": passage}, NOW - timedelta(days=1))
    step = Next.model_validate(client.get("/api/study/next?part=new").json()).step
    assert isinstance(step, MeetingStep) and step.item.id == word
    return step


def test_a_word_chosen_in_the_reader_is_met_first_the_next_day_and_is_then_met(
    reader: TestClient,
) -> None:
    before = reading(reader)
    word, line = learnable(before)

    step = meeting(reader, word, line)
    after = reading(reader)
    assert after.offer == before.offer and after.unmet[word] == "chosen"
    assert line in [p.id for p in (step.passage, step.chosen_in) if p is not None]

    tell(reader, {"kind": "introduced", "item": word, "reason": "new"})
    assert word not in reading(reader).unmet


def test_the_sentence_a_word_was_chosen_in_is_shown_beside_the_one_it_is_met_in(
    texts_open: Path, tmp_path: Path
) -> None:
    first = signed_in(texts_open, tmp_path / "first")
    word, line = learnable(reading(first))
    met_in = meeting(first, word, line).passage
    assert met_in is not None

    # The same learner, having chosen it from another sentence, meets it in the same one.
    elsewhere = sorted(holding(word) - {met_in.id})[0]
    second = meeting(signed_in(texts_open, tmp_path / "second"), word, elsewhere)
    assert second.passage is not None and second.passage.id == met_in.id
    assert second.chosen_in is not None and second.chosen_in.id == elsewhere


def test_learn_this_is_offered_only_for_a_word_with_a_meaning_and_a_sentence_to_teach_it(
    reader: TestClient,
) -> None:
    offer = reading(reader)
    assert isinstance(offer.offer, TextOffer)
    items = offer.offer.text.items

    def offered(kind: str) -> list[WordView]:
        return [
            view
            for item, unmet in offer.unmet.items()
            if unmet == kind and isinstance(view := items[item], WordView)
        ]

    assert offered("learnable") and all(word.meaning for word in offered("learnable"))
    assert any(word.meaning for word in offered("unteachable"))
    assert all(
        offer.unmet[item] == "grammar" for item in offer.unmet if item in LIBRARY.pack.grammar
    )


def test_a_word_marked_known_in_the_reader_is_met(reader: TestClient) -> None:
    before = reading(reader)
    assert isinstance(before.offer, TextOffer)
    items = before.offer.text.items
    word = next(item for item in before.unmet if isinstance(items[item], WordView))

    tell(reader, {"kind": "marked", "item": word, "status": "known"})
    after = reading(reader)
    assert isinstance(after.offer, TextOffer)
    spans = [span for line in after.offer.text.lines for span in line.spans if word in span.items]
    assert spans and word not in after.unmet
    assert all(span.status == "known" for span in spans)


def test_with_twenty_chosen_words_waiting_no_more_can_be_chosen(reader: TestClient) -> None:
    before = reading(reader)
    learnable = {item for item, offered in before.unmet.items() if offered == "learnable"}
    rarest = [item for item in reversed(LIBRARY.ranking.order) if item not in LIBRARY.pack.grammar]
    yesterday = NOW - timedelta(days=1)
    for word in rarest[:MOST_WAITING]:
        tell(reader, {"kind": "chosen", "item": word, "passage": "p"}, yesterday)

    after = reading(reader)
    assert learnable and {i for i, o in after.unmet.items() if o == "full"} == learnable


def test_a_word_the_dictionary_lacks_is_never_offered_learn_this(reader: TestClient) -> None:
    seen: dict[str, str] = {}
    for _ in LIBRARY.pack.texts:
        offered = reading(reader)
        if not isinstance(offered.offer, TextOffer):
            break
        unmet = offered.unmet
        seen |= {item: unmet[item] for item in unmet if item in LIBRARY.pack.unlisted}
        tell(reader, {"kind": "skipped", "text": offered.offer.text.id, "reason": "another"})

    latin = {column.item for column in LIBRARY.pack.latin}
    assert seen.keys() - latin
    assert all(seen[i] == ("latin" if i in latin else "unteachable") for i in seen)
