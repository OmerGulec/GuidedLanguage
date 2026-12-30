"""The Dictionary as the web app asks for it, for simulated learners on the fixture pack."""

from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import mkdtemp
from typing import get_args

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from api.app import create_app
from api.dictionary import (
    LONGEST_TYPED,
    MOST_FOUND,
    Found,
    GrammarItem,
    GrammarList,
    Item,
    OftenMissed,
    Overview,
    Show,
    WordItem,
    WordList,
)
from api.entries import GrammarRow, WordRow, sections
from api.standing import Back, Coming
from api.word_pages import NO_WORD_PAGES, WordPages, read_word_pages
from langs.ja.content import Section
from tests.dev import EMAIL, PASSWORD, learner_database
from tests.packs import FIXTURE
from tests.server import NOW
from tests.test_study import session

EAT, HELP, WANT, COME_BACK = "w:1358280", "w:1328190", "w:1547330", "w:1512150"
CHANGE = "w:1510650"
ITEM = TypeAdapter[WordItem | GrammarItem](Item)
OFTEN = TypeAdapter(list[OftenMissed])
SHOWS: tuple[Show, ...] = get_args(Show.__value__)


@pytest.fixture(scope="module")
def pages() -> WordPages:
    return read_word_pages()


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("learners")


def client_of(name: str, folder: Path, pages: WordPages, days_on: int = 0) -> TestClient:
    """The learner on the morning after their history ends, or so many days later."""
    return client_on(users_of(name, folder), pages, days_on)


def users_of(name: str, folder: Path) -> Path:
    """A copy of the learner's database for one test: an earlier client may still hold its own
    open, and Windows won't replace it."""
    history = folder / f"{name}.sqlite"
    if not history.exists():
        learner_database(name, FIXTURE, folder, NOW)
    users = Path(mkdtemp(dir=folder)) / "users.sqlite"
    users.write_bytes(history.read_bytes())
    return users


def client_on(users: Path, pages: WordPages, days_on: int = 0) -> TestClient:
    now = NOW + timedelta(days=days_on)
    app = create_app(users, FIXTURE, clock=lambda: now, questions=None, word_pages=pages)
    client = TestClient(app)
    client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
    return client


@pytest.fixture
def importer(folder: Path, pages: WordPages) -> TestClient:
    return client_of("importer", folder, pages)


@pytest.fixture
def beginner(folder: Path, pages: WordPages) -> TestClient:
    return client_of("third-day", folder, pages)


def overview(client: TestClient) -> Overview:
    return Overview.model_validate(client.get("/api/dictionary").json())


def words(client: TestClient, show: Show = "all") -> WordList:
    return WordList.model_validate(client.get(f"/api/dictionary/words?show={show}").json())


def grammar(client: TestClient, show: Show = "all") -> GrammarList:
    return GrammarList.model_validate(client.get(f"/api/dictionary/grammar?show={show}").json())


def search(client: TestClient, typed: str) -> Found:
    return Found.model_validate(
        client.get("/api/dictionary/search", params={"typed": typed}).json()
    )


def item(client: TestClient, id: str) -> WordItem | GrammarItem:
    return ITEM.validate_python(client.get(f"/api/dictionary/items/{id}").json())


def ids(rows: Iterable[WordRow | GrammarRow]) -> list[str]:
    return [row.id for row in rows]


def record(client: TestClient, *payloads: Mapping[str, object], last: datetime = NOW) -> None:
    """Things the learner did, one a second."""
    events = [
        {
            "id": f"{last}{n:04}",
            "at": (last - timedelta(seconds=len(payloads) - n)).isoformat(),
            "payload": payload,
        }
        for n, payload in enumerate(payloads)
    ]
    assert client.post("/api/events", json=events).json() == {"added": len(events), "refused": []}


def marked(items: Iterable[str], reason: str = "hand") -> list[dict[str, object]]:
    return [{"kind": "marked", "item": i, "status": "known", "reason": reason} for i in items]


def plans(client: TestClient) -> list[object]:
    parts = [client.get(f"/api/study/next?part={p}").json() for p in ("lessons", "reviews", "new")]
    return [client.get("/api/today").json(), *parts, client.get("/api/reader/next").json()]


@pytest.mark.parametrize("name", ["importer", "third-day"])
def test_every_number_of_the_front_is_the_length_of_its_list(
    name: str, folder: Path, pages: WordPages
) -> None:
    client = client_of(name, folder, pages)
    counts = overview(client)
    word_rows = {s: [r for p in words(client, s).parts for r in p.rows] for s in SHOWS}
    points = {s: [r for p in grammar(client, s).sections for r in p.rows] for s in SHOWS}

    for listed, counted in ((word_rows, counts.words), (points, counts.grammar)):
        lengths = {show: len(rows) for show, rows in listed.items()}
        assert counted.model_dump() == {show: lengths[show] for show in type(counted).model_fields}
        assert lengths["learned"] == counted.held + counted.fading + counted.missed > 0
        assert len({row.id for row in listed["all"]}) == lengths["all"]

    # A background page is in the list of everything, and in no count.
    background = [row for row in points["all"] if row.standing is None]
    assert len(points["all"]) - len(background) == len(points["learned"]) + counts.grammar.coming
    assert {row.id for row in background} >= {"sentence-shape", "verb-classes"}
    assert len(word_rows["all"]) == len(word_rows["learned"]) + counts.words.coming


def test_words_met_past_the_course_have_a_part_of_their_own(importer: TestClient) -> None:
    *_, last = words(importer, "learned").parts
    assert (last.first, last.last) == (5001, None)
    assert all(row.standing != "coming" for row in last.rows)
    assert [part.last for part in words(importer, "coming").parts] == [500, 1000, 2000, 5000]


def test_words_to_come_start_with_those_new_holds_and_once_met_the_next_days(
    beginner: TestClient,
) -> None:
    today = words(beginner, "coming").next
    asked = [
        {"kind": "reviewed", "card": f"{id}/recognize", "passed": True, "method": "self"}
        for id in today[:2]
    ]
    record(beginner, *asked, last=NOW - timedelta(minutes=10))
    assert words(beginner, "coming").next == today[2:]

    met = {step.item.id for step in session(beginner, "new")}
    assert set(today[2:]) <= met
    assert beginner.get("/api/today").json()["new"] == 0
    tomorrow = words(beginner, "coming")
    assert tomorrow.next and met.isdisjoint(tomorrow.next)
    assert tomorrow.parts[0].rows[0].id == tomorrow.next[0]


def test_a_chosen_word_comes_first_in_its_part(beginner: TestClient) -> None:
    part = words(beginner, "coming").parts[1]
    found = (item(beginner, id) for id in reversed(ids(part.rows)))
    chosen = next(f for f in found if isinstance(f, WordItem) and f.unmet == "learnable")
    assert chosen.row.id != part.rows[0].id

    line = chosen.examples[0].passage.id
    choice = {"kind": "chosen", "item": chosen.row.id, "passage": line}
    record(beginner, choice, last=NOW - timedelta(days=1))
    after = words(beginner, "coming")
    assert chosen.row.id in after.next
    assert after.parts[1].rows[0].id == chosen.row.id


def test_fading_words_start_with_those_most_likely_forgotten(
    folder: Path, pages: WordPages
) -> None:
    held = client_of("third-day", folder, pages)
    cards = {
        id: item(held, id).stands.forgotten_by for id in ids(words(held, "held").parts[0].rows)
    }

    later = client_of("third-day", folder, pages, days_on=60)
    likeliest = next(id for id in ids(words(later, "fading").parts[0].rows) if cards.get(id))
    again = {"kind": "reviewed", "card": cards[likeliest][0], "passed": True, "method": "self"}
    record(later, again)
    assert ids(words(later, "fading").parts[0].rows)[-1] == likeliest


def test_learned_grammar_that_came_without_a_lesson_is_told_wherever_it_is_listed(
    importer: TestClient, beginner: TestClient
) -> None:
    lists = {show: grammar(importer, show) for show in SHOWS}
    listed = {show: {row.id for s in lists[show].sections for row in s.rows} for show in SHOWS}
    waiting = {
        id for id in listed["all"] if item(importer, id).stands.next == Coming(when="lesson")
    }
    came_along = waiting & listed["learned"]
    assert overview(importer).came_along == len(came_along) > 0
    for show in SHOWS:
        assert lists[show].came_along != came_along.isdisjoint(listed[show])
    # What such a lesson builds on, never met, waits for a lesson too and did not come along.
    assert waiting & listed["coming"]
    assert (overview(beginner).came_along, grammar(beginner).came_along) == (0, False)


def test_the_lessons_next_are_those_lessons_holds_and_without_any_those_of_new(
    importer: TestClient, beginner: TestClient
) -> None:
    brought = grammar(importer)
    lesson = importer.get("/api/study/next?part=lessons").json()["step"]
    assert (len(brought.next), brought.next[0]) == (3, lesson["item"]["id"])
    assert item(importer, brought.next[0]).stands.next == Coming(when="lesson")
    assert brought.sections[0].title == "Sentences about things"
    assert brought.sections[0].current

    taught = grammar(beginner)
    assert beginner.get("/api/study/next?part=lessons").json()["left"] == 0
    assert item(beginner, taught.next[0]).stands.next == Coming(when="new")
    here = [section for section in taught.sections if section.current]
    assert set(taught.next) <= {id for section in here for id in ids(section.rows)}


def test_with_no_lesson_left_the_section_of_the_last_one_is_where_the_learner_is(
    beginner: TestClient,
) -> None:
    every = [section.rows for section in grammar(beginner).sections]
    asked = [row.id for rows in every for row in rows if row.standing is not None]
    in_verbs = ids(every[2])[-1]
    record(beginner, *marked([*(id for id in asked if id != in_verbs), in_verbs], "lesson"))

    done = grammar(beginner)
    assert done.next == []
    assert [section.title for section in done.sections if section.current] == ["Verbs"]


def test_an_older_pack_keeps_its_grammar_under_the_titles_there_are_now() -> None:
    now = [Section("Things", ("da", "wa")), Section("Verbs", ("o",)), Section("Later", ("ya",))]
    assert sections(["da", "gone", "wa", "o"], now) == [
        Section("Things", ("da", "gone", "wa")),
        Section("Verbs", ("o",)),
    ]


def test_looking_changes_nothing_of_the_days_work(importer: TestClient) -> None:
    before = plans(importer)
    for show in SHOWS:
        words(importer, show)
        grammar(importer, show)
    importer.get("/api/dictionary/often-missed")
    search(importer, "手伝ってもらった")
    for id in (EAT, HELP, "te-morau", "sentence-shape", *grammar(importer).next):
        item(importer, id)
    assert plans(importer) == before


def test_the_course_is_its_most_common_words_and_all_that_have_a_page(
    folder: Path, pages: WordPages, monkeypatch: pytest.MonkeyPatch
) -> None:
    def listed(client: TestClient) -> set[str]:
        return {row.id for part in words(client).parts for row in part.rows}

    without_pages = client_of("third-day", folder, NO_WORD_PAGES)
    all_words = listed(without_pages)
    monkeypatch.setattr("api.entries.COURSE_WORDS", 100)
    counts = overview(without_pages).words
    learned = counts.held + counts.fading + counts.missed
    assert 100 - learned <= counts.coming < 100

    with_page = all_words & pages.by_word.keys()
    common = listed(without_pages)
    assert listed(client_of("third-day", folder, pages)) == common | with_page > common


def test_a_form_is_found_by_what_it_is_made_of(importer: TestClient) -> None:
    found = search(importer, "手伝ってもらった")
    assert (found.whole, ids(found.made_of)) == ([], [HELP, "te-morau", "ta"])
    assert ids(search(importer, " かえった ").made_of) == [COME_BACK, "ta"]

    # 下 and 舌 are read so, and する in the past is written so.
    heard = search(importer, "した")
    assert [row.written for row in heard.whole] == ["下", "舌"]
    assert [row.written for row in heard.made_of] == ["する", "た"]
    assert "明日" in [row.written for row in heard.within]


def test_english_finds_what_means_it_before_what_is_read_so_or_mentions_it(
    importer: TestClient,
) -> None:
    found = search(importer, "to want")
    assert ids(found.whole)[0] == WANT
    assert "tai" in ids(found.within)
    assert ids(search(importer, "Taberu").whole) == [EAT]

    assert "あれ" in [row.written for row in search(importer, "are").whole]


def test_english_finds_a_word_by_its_page_and_by_the_dictionary(importer: TestClient) -> None:
    # 変える: its page says "to change something, alter, convert", the dictionary "to change".
    for typed in ("change something", "change", "transform"):
        assert CHANGE in ids(search(importer, typed).whole)


def test_what_is_left_out_of_a_long_answer_is_counted(importer: TestClient) -> None:
    found = search(importer, "い")
    shown = [row for row in (*found.whole, *found.within) if isinstance(row, WordRow)]
    assert len(shown) == MOST_FOUND
    assert found.more > 0
    nothing = search(importer, "zzz")
    assert nothing.may_be == []
    assert (nothing.whole, nothing.made_of, nothing.within, nothing.more) == ([], [], [], 0)
    assert search(importer, "  ") == nothing


def test_a_forgotten_word_comes_back_in_todays_reviews(importer: TestClient) -> None:
    held = next(
        found
        for part in words(importer, "held").parts
        for row in part.rows
        if isinstance((found := item(importer, row.id)).stands.next, Back)
    )
    reviews = importer.get("/api/today").json()["reviews"]
    said = [
        {"kind": "reviewed", "card": card, "passed": False, "method": "self"}
        for card in held.stands.forgotten_by
    ]
    assert said
    record(importer, *said)

    found = item(importer, held.row.id)
    assert isinstance(found, WordItem)
    assert (found.row.standing, found.stands.forgotten_by) == ("missed", [])
    # It was known by a mark alone, which this ends; that does not make it a word not met.
    assert found.unmet is None
    assert importer.get("/api/today").json()["reviews"] == reviews + 1


def test_a_word_not_met_offers_what_the_reader_does(beginner: TestClient) -> None:
    rows = [row for part in words(beginner, "coming").parts for row in part.rows]
    offered = {
        found.row.id: found.unmet
        for row in rows[:40]
        if isinstance(found := item(beginner, row.id), WordItem)
    }
    learnable = next(id for id, unmet in offered.items() if unmet == "learnable")

    shown = item(beginner, learnable).examples[0].passage.id
    record(beginner, {"kind": "chosen", "item": learnable, "passage": shown})
    chosen = item(beginner, learnable)
    assert isinstance(chosen, WordItem) and chosen.unmet == "chosen"

    met = item(beginner, words(beginner, "learned").parts[0].rows[0].id)
    assert isinstance(met, WordItem) and met.unmet is None


def often_missed(client: TestClient) -> list[OftenMissed]:
    return OFTEN.validate_json(client.get("/api/dictionary/often-missed").content)


def test_what_is_missed_most_is_told_by_its_last_answers(beginner: TestClient) -> None:
    rows = [row for part in words(beginner, "learned").parts for row in part.rows]
    never_missed = [row.id for row in rows if item(beginner, row.id).stands.missed == 0]
    most, first, last, twice = never_missed[:4]

    def miss(id: str, times: int, hours_ago: int) -> None:
        answer = {"kind": "reviewed", "card": f"{id}/recognize", "passed": False, "method": "self"}
        record(beginner, *[answer] * times, last=NOW - timedelta(hours=hours_ago))

    for id, times, hours_ago in ((most, 4, 4), (first, 3, 3), (last, 3, 2), (twice, 2, 1)):
        miss(id, times, hours_ago)
    often = [(one.row.id, one.missed) for one in often_missed(beginner)]
    assert [one for one in often if one[0] in never_missed] == [(most, 4), (last, 3), (first, 3)]
    assert overview(beginner).often == len(often)


def test_the_list_of_what_is_missed_most_ends_somewhere(importer: TestClient) -> None:
    rows = [row for part in words(importer).parts for row in part.rows][:60]
    failed = [
        {"kind": "reviewed", "card": f"{row.id}/recognize", "passed": False, "method": "self"}
        for row in rows
    ]
    record(importer, *failed * 3)
    assert len(often_missed(importer)) == overview(importer).often == 50


def test_a_lesson_shows_what_it_builds_on_and_the_uses_of_its_form_that_were_met(
    beginner: TestClient,
) -> None:
    topic = item(beginner, "wa.topic")
    assert isinstance(topic, GrammarItem)
    assert (ids(topic.other_uses), topic.other_uses_coming) == ([], 1)
    assert "sentence-shape" in ids(topic.builds_on)
    assert "wa.contrast" in ids(topic.leads_to)
    record(beginner, *marked(["wa.contrast"]))
    after = item(beginner, "wa.topic")
    assert isinstance(after, GrammarItem)
    assert (ids(after.other_uses), after.other_uses_coming) == (["wa.contrast"], 0)
    contrast = item(beginner, "wa.contrast")
    assert isinstance(contrast, GrammarItem) and "wa.topic" in ids(contrast.builds_on)


def test_a_word_chosen_past_the_course_is_listed(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    beginner = client_of("third-day", folder, NO_WORD_PAGES)
    before = ids(row for part in words(beginner, "coming").parts for row in part.rows)
    found = (item(beginner, id) for id in reversed(before))
    chosen = next(f for f in found if isinstance(f, WordItem) and f.unmet == "learnable")

    monkeypatch.setattr("api.entries.COURSE_WORDS", 1)
    assert chosen.row.id not in ids(r for p in words(beginner, "coming").parts for r in p.rows)
    line = chosen.examples[0].passage.id
    record(beginner, {"kind": "chosen", "item": chosen.row.id, "passage": line})
    assert chosen.row.id in ids(r for p in words(beginner, "coming").parts for r in p.rows)


def test_a_word_that_is_only_in_a_text_has_no_page_and_too_long_a_text_no_answer(
    importer: TestClient,
) -> None:
    answer = importer.get("/api/dictionary/items/u:CM/CM")
    assert (answer.status_code, answer.json()) == (200, None)

    def status(typed: str) -> int:
        return importer.get("/api/dictionary/search", params={"typed": typed}).status_code

    assert (status("食" * LONGEST_TYPED), status("食" * (LONGEST_TYPED + 1))) == (200, 422)


def test_an_unknown_or_ignored_item_has_no_page(importer: TestClient) -> None:
    assert importer.get("/api/dictionary/items/nothing").json() is None
    record(importer, {"kind": "marked", "item": EAT, "status": "ignored"})
    assert importer.get(f"/api/dictionary/items/{EAT}").json() is None
    assert EAT not in ids(search(importer, "食べる").whole)
