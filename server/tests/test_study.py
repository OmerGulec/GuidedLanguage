from collections import Counter
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from api.app import create_app
from api.library import GrammarView, PassageView, SourceView, Span, WordView
from api.study import CardStep, DoneStep, MeetingStep, PageStep, Part, Step, clearest
from core.settings import Settings
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database

LONGEST_SESSION = 100
STEP = TypeAdapter[CardStep | PageStep | MeetingStep | DoneStep](Step)
type Shown = CardStep | PageStep | MeetingStep


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    client = app_client(owner_database(tmp_path))
    client.post("/api/session", json=OWNER)
    return client


def next_step(client: TestClient, part: Part) -> CardStep | PageStep | MeetingStep | DoneStep:
    return STEP.validate_python(client.get(f"/api/study/next?part={part}").json()["step"])


def answer(step: Shown, passed: bool = True) -> dict[str, object]:
    """What a learner does with a step: passes or misses a card, reads a page."""
    match step:
        case CardStep(card=card, passage=passage):
            passage_id = None if passage is None else passage.id
            return {
                "kind": "reviewed",
                "card": card,
                "passed": passed,
                "method": "self",
                "passage": passage_id,
            }
        case PageStep(item=item, reason=reason):
            return {"kind": "introduced", "item": item.id, "reason": reason}
        case MeetingStep(item=item, passage=passage):
            passage_id = None if passage is None else passage.id
            return {"kind": "introduced", "item": item.id, "reason": "new", "passage": passage_id}


def session(
    client: TestClient, part: Part, passes: Callable[[CardStep], bool] = lambda _: True
) -> list[Shown]:
    """Every step of a part, answered in the last few minutes, so a missed card's next try
    falls due after now."""
    steps: list[Shown] = []
    start = NOW - timedelta(minutes=5)
    for n in range(LONGEST_SESSION):
        step = next_step(client, part)
        if isinstance(step, DoneStep):
            return steps
        steps.append(step)
        passed = passes(step) if isinstance(step, CardStep) else True
        when = (start + timedelta(seconds=n)).isoformat()
        event = {"id": f"{part}{n}", "at": when, "payload": answer(step, passed)}
        assert client.post("/api/events", json=[event]).json()["refused"] == []
    raise AssertionError(f"no end after {LONGEST_SESSION} steps")


def holds(passage: PassageView, item: str) -> bool:
    return any(item in span.items for span in passage.spans)


def test_new_meets_every_item_first_then_asks_each_once_in_the_order_met(
    client: TestClient,
) -> None:
    left = client.get("/api/study/next?part=new").json()["left"]
    steps = session(client, "new")

    pages = [s for s in steps if not isinstance(s, CardStep)]
    cards = [s for s in steps if isinstance(s, CardStep)]
    assert steps == [*pages, *cards] and len(steps) == left
    assert len(pages) == len({s.item.id for s in pages}) == Settings().new_budget
    assert not any(isinstance(s.item, GrammarView) and s.item.grammar == "system" for s in pages)

    met = [s.item.id for s in pages if s.item.id in {c.item.id for c in cards}]
    assert [c.item.id for c in cards] == met
    for card in cards:
        assert card.passage is None or holds(card.passage, card.item.id)
        if isinstance(card.item, WordView):
            assert card.spelling in (*card.item.spellings, *card.item.readings)
    for page in pages:
        if isinstance(page, PageStep):
            assert page.examples
            assert all(example.marks for example in page.examples)
    assert next_step(client, "reviews").kind == "done"

    # Checks of new items are not reviews.
    after = client.get("/api/today").json()
    left, done = (after["reviews"], after["new"]), (after["reviewed"], after["met"])
    assert (left, done) == ((0, 0), (0, len(pages)))


def test_a_word_is_met_as_the_dictionary_lists_it_or_its_form_is_named(
    client: TestClient,
) -> None:
    meetings = [s for s in session(client, "new") if isinstance(s, MeetingStep)]

    named = 0
    for meeting in meetings:
        assert meeting.passage is not None
        listed = {*meeting.item.spellings, *meeting.item.readings}
        written = {
            meeting.passage.text[span.start : span.end]
            for span in meeting.passage.spans
            if meeting.item.id in span.items
        }
        if meeting.form is None:
            assert written <= listed
        else:
            assert meeting.form in written - listed
            named += 1
    assert named < len(meetings)


def test_a_word_is_met_as_listed_and_said_in_the_translation_where_a_passage_offers_it() -> None:
    suru = WordView(
        id="w:1157170",
        spellings=[],
        readings=["する"],
        usual="する",
        written=[],
        meaning=["to do"],
        senses=[],
    )

    def passage(id: str, text: str, translation: str, start: int, end: int) -> PassageView:
        span = Span(
            start=start,
            end=end,
            status="unknown",
            role="action",
            items=[suru.id],
            spelling=None,
            reading=None,
        )
        return PassageView(
            id=id,
            text=text,
            translation=translation,
            source=SourceView(name="", link="", license=""),
            spans=[span],
            ruby=[],
            items={},
        )

    command = passage("p0", "休息しろ。", "Rest, don't overdo it.", 2, 4)
    dizzy = passage("p1", "くらくらする。", "I'm dizzy.", 4, 6)
    asked = passage("p2", "何をするの。", "What do you do?", 2, 4)
    told = passage("p3", "宿題をしろ。", "Do your homework.", 3, 5)

    assert clearest([command, dizzy, asked, told], suru) == asked
    assert clearest([command, told, dizzy], suru) == dizzy
    assert clearest([command, told], suru) == told
    assert clearest([command], suru) == command
    assert clearest([], suru) is None


def test_a_missed_card_comes_back_after_every_other_and_until_passed(client: TestClient) -> None:
    missed: list[str] = []
    tries: Counter[str] = Counter()

    def first_card_missed_twice(card: CardStep) -> bool:
        missed[:] = missed or [card.card]
        tries[card.card] += 1
        return card.card != missed[0] or tries[card.card] > 2

    steps = session(client, "new", first_card_missed_twice)
    cards = [s.card for s in steps if isinstance(s, CardStep)]

    assert cards.count(missed[0]) == 3
    assert cards[-2:] == [missed[0], missed[0]]
    assert len(cards) == len(set(cards)) + 2


def test_settings_are_checked_and_take_effect_at_once(client: TestClient) -> None:
    assert client.get("/api/settings").json()["zone"] == "UTC"
    assert client.put("/api/settings", json={"zone": "Mars/Olympus"}).status_code == 422
    assert client.put("/api/settings", json={"new_budget": -1}).status_code == 422
    assert client.put("/api/settings", json={"colour": "red"}).status_code == 422
    assert client.put("/api/settings", json={"theme": "dark"}).status_code == 422
    assert next_step(client, "new").kind in ("meeting", "page")

    stored = client.put("/api/settings", json={"zone": "Europe/Istanbul", "new_budget": 0})
    assert stored.status_code == 200
    assert client.get("/api/settings").json()["zone"] == "Europe/Istanbul"
    assert next_step(client, "new").kind == "done"


def test_today_counts_what_is_left_and_what_is_done(client: TestClient, tmp_path: Path) -> None:
    budget, words = Settings().new_budget, Settings().reading_start
    fresh = client.get("/api/today").json()
    assert (fresh["reviews"], fresh["new"], fresh["reading"]) == (0, budget, words)
    assert (fresh["reviewed"], fresh["met"]) == (0, 0)

    for n in range(2):
        step = next_step(client, "new")
        assert not isinstance(step, DoneStep)
        when = (NOW - timedelta(minutes=5) + timedelta(seconds=n)).isoformat()
        client.post("/api/events", json=[{"id": f"e{n}", "at": when, "payload": answer(step)}])

    after = client.get("/api/today").json()
    left, done = (after["reviews"], after["new"]), (after["reviewed"], after["met"])
    assert (left, done) == ((0, budget), (0, 2))

    a_day_later = NOW + timedelta(days=1)
    tomorrow = TestClient(create_app(tmp_path / "users.sqlite", FIXTURE, clock=lambda: a_day_later))
    tomorrow.post("/api/session", json=OWNER)
    assert tomorrow.get("/api/today").json()["met"] == 0
