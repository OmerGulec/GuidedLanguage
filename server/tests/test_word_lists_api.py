"""A list of known words pasted, marked, asked about and taken back (docs/start.md)."""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from api.study import CardStep, DoneStep, MeetingStep, PageStep
from api.today import DayList, Today
from api.word_lists import ListRead, PastedBefore
from api.word_pages import NO_WORD_PAGES, WordPages, read_word_pages
from core.cards import Card
from core.settings import Settings
from store.accounts import create_account
from store.database import open_database
from store.events import history
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database
from tests.test_study import answer, next_step

BRIDGE, EDGE, CAT = "w:1237410", "w:1581610", "w:1467640"
WORDS = ["ねこ", "はし", "みず", "いぬ", "ほん", "えき", "くるま", "がっこう", "トム"]
MARKED = len(WORDS) - 1
SOMEBODY = {"email": "somebody@example.com", "password": "hiragana"}
# Every mark of a list is checked within this many days (014).
CHECKED_WITHIN = int(Settings().doubtful_review_days)


class Learner:
    """One account, whose clock can be moved on."""

    def __init__(
        self, users: Path, who: dict[str, str] = OWNER, pages: WordPages = NO_WORD_PAGES
    ) -> None:
        self.now: datetime = NOW
        app = create_app(users, FIXTURE, lambda: self.now, questions=None, word_pages=pages)
        self.client = TestClient(app)
        assert self.client.post("/api/session", json=who).status_code == 204
        self._said = 0

    def reads(self, text: str) -> ListRead:
        found = self.client.post("/api/word-lists/read", json={"text": text}).json()
        return ListRead.model_validate(found)

    def say(self, **payload: object) -> None:
        self.send(payload)

    def send(self, payload: dict[str, object], id: str | None = None) -> None:
        self._said += 1
        # What is said of one word after another replays in that order.
        at = self.now - timedelta(minutes=30) + timedelta(seconds=self._said)
        event = {"id": id or f"said-{self._said}", "at": at.isoformat(), "payload": payload}
        assert self.client.post("/api/events", json=[event]).json() == {"added": 1, "refused": []}

    def mark(self, found: ListRead, *more: str) -> list[str]:
        """Marks the word each line is taken for, and any more, as Start learning does."""
        first = [line.words[0] for line in found.lines]
        words = [*(word.row.id for word in first if not word.yours), *more]
        for word in words:
            self.send({"kind": "marked", "item": word, "status": "known"}, f"{found.id}/{word}")
        return words

    def lists(self) -> list[PastedBefore]:
        found = self.client.get("/api/word-lists").json()
        return [PastedBefore.model_validate(one) for one in found]

    def today(self) -> Today:
        return Today.model_validate(self.client.get("/api/today").json())

    def known(self) -> set[str]:
        shown = {"show": "held", "of": "words"}
        found = self.client.get("/api/today/list", params=shown).json()
        return {card.key for group in DayList.model_validate(found).groups for card in group.cards}


@pytest.fixture
def users(tmp_path: Path) -> Path:
    return owner_database(tmp_path)


def test_a_list_is_shown_first_and_its_words_count_as_known_once_marked(users: Path) -> None:
    learner = Learner(users)
    found = learner.reads("\n".join(WORDS))

    by_line = {line.typed: [word.row.id for word in line.words] for line in found.lines}
    assert by_line["ねこ"] == [CAT]
    assert by_line["はし"] == [BRIDGE, EDGE]
    assert found.missing == ["トム"]
    assert (learner.known(), learner.lists()) == (set(), [])

    marked = learner.mark(found, EDGE)
    assert len(marked) == MARKED + 1
    today = learner.today()
    assert today.stands.held.words == len(marked)
    (pasted,) = learner.lists()
    assert (pasted.words, pasted.unasked, pasted.day) == (len(marked), len(marked), today.day)


def test_a_list_pasted_twice_marks_nothing_again(users: Path) -> None:
    learner = Learner(users)
    learner.mark(learner.reads("\n".join(WORDS)))
    again = learner.reads("\n".join([*WORDS, "うみ"]))

    offered = {line.typed: line.words for line in again.lines}
    assert not any(word.yours for word in offered.pop("うみ"))
    # The bridge is known, and whether はし also meant the edge can still be said.
    bridge, edge = offered.pop("はし")
    assert (bridge.yours, edge.yours) == (True, False)
    assert all(word.yours for words in offered.values() for word in words)
    learner.now += timedelta(hours=1)
    assert len(learner.mark(again)) == 1
    assert [one.words for one in learner.lists()] == [1, MARKED]


def test_a_word_met_here_or_said_to_be_known_is_the_learners_already(users: Path) -> None:
    learner = Learner(users)
    learner.say(kind="introduced", item=CAT, reason="new")
    learner.say(kind="marked", item=BRIDGE, status="known")
    dog = learner.reads("いぬ").lines[0].words[0].row.id
    learner.say(kind="marked", item=dog, status="ignored")
    lines = {line.typed: line.words[0] for line in learner.reads("ねこ\nはし\nいぬ\nほん").lines}
    yours = [lines[typed].yours for typed in ("ねこ", "はし", "いぬ", "ほん")]
    assert yours == [True, True, True, False]


def test_every_word_of_a_list_is_asked_in_time_as_from_the_list_and_only_at_first(
    users: Path,
) -> None:
    learner = Learner(users)
    marked = learner.mark(learner.reads("\n".join(WORDS)))
    # A word said to be known by itself is checked too, but came from no list.
    learner.say(kind="marked", item=EDGE, status="known")

    asked: dict[str, bool] = {}
    again: list[bool] = []
    for _ in range(CHECKED_WITHIN + 1):
        while not isinstance(step := next_step(learner.client, "reviews"), DoneStep):
            if not isinstance(step, CardStep):
                learner.say(kind="introduced", item=step.item.id, reason="reteach")
                continue
            if step.item.id in asked:
                again.append(step.from_list)
            # The very first is missed, and so taught and asked again.
            passed = asked != {}
            asked.setdefault(step.item.id, step.from_list)
            learner.say(kind="reviewed", card=step.card, passed=passed, method="self")
        learner.now += timedelta(days=1)
    assert asked == {**dict.fromkeys(marked, True), EDGE: False}
    assert again and not any(again)


def test_a_word_is_shown_as_it_is_asked_and_not_as_new_would_begin_it(users: Path) -> None:
    learner = Learner(users, pages=read_word_pages())
    typed = ["それ", "これ", "ひと", "わかる", "よる", "食べる", "きれい", "ある"]
    found = learner.reads("\n".join(typed))
    shown = {line.typed: line.words[0].row for line in found.lines}
    assert (shown["それ"].written, shown["ひと"].written) == ("それ", "人")

    learner.mark(found)
    learner.now += timedelta(days=CHECKED_WITHIN)
    asked: dict[str, str | None] = {}
    while isinstance(step := next_step(learner.client, "reviews"), CardStep):
        asked[step.item.id] = step.spelling
        learner.say(kind="reviewed", card=step.card, passed=True, method="self")
    assert asked == {row.id: row.written for row in shown.values()}


def test_a_missed_word_of_a_list_is_taught_and_the_rest_can_be_taken_back(users: Path) -> None:
    learner = Learner(users)
    learner.mark(learner.reads("\n".join(WORDS)))
    learner.say(kind="marked", item=EDGE, status="known")

    learner.now += timedelta(days=CHECKED_WITHIN)
    missed = next_step(learner.client, "reviews")
    assert isinstance(missed, CardStep) and missed.from_list
    learner.say(kind="reviewed", card=missed.card, passed=False, method="self")
    page = next_step(learner.client, "reviews")
    assert isinstance(page, PageStep) and page.item.id == missed.item.id
    learner.say(kind="introduced", item=page.item.id, reason="reteach")
    right = missed
    while right.item.id in (missed.item.id, EDGE):
        right = next_step(learner.client, "reviews")
        assert isinstance(right, CardStep)
        learner.say(kind="reviewed", card=right.card, passed=True, method="self")

    (pasted,) = learner.lists()
    assert (pasted.words, pasted.unasked) == (MARKED, MARKED - 2)
    assert learner.client.delete(f"/api/word-lists/{pasted.id}").status_code == 204

    # What was asked, right or wrong, or marked by hand stays; the rest is new again and can be
    # pasted anew.
    asked = {missed.item.id, right.item.id}
    assert [(one.words, one.unasked) for one in learner.lists()] == [(2, 0)]
    again = learner.reads("\n".join(WORDS))
    assert {line.words[0].row.id for line in again.lines if line.words[0].yours} == asked
    assert learner.reads("はし").lines[0].words[1].yours
    assert len(learner.mark(again)) == MARKED - 2
    latest = learner.lists()[0]
    assert (latest.words, latest.unasked) == (MARKED - 2, MARKED - 2)


def test_one_list_is_taken_back_without_the_others_and_names_its_words_no_more(
    users: Path,
) -> None:
    learner = Learner(users)
    learner.mark(learner.reads("ねこ\nみず"))
    learner.now += timedelta(hours=1)
    learner.mark(learner.reads("いぬ\nほん\nえき"))
    second, first = learner.lists()
    assert (first.words, second.words) == (2, 3)
    assert learner.client.delete(f"/api/word-lists/{first.id}").status_code == 204
    assert learner.lists() == [second]

    # Said to be known by itself since, a word of the first is asked as from no list.
    learner.say(kind="marked", item=CAT, status="known")
    learner.now += timedelta(days=CHECKED_WITHIN)
    asked: dict[str, bool] = {}
    while isinstance(step := next_step(learner.client, "reviews"), CardStep):
        asked[step.item.id] = step.from_list
        learner.say(kind="reviewed", card=step.card, passed=True, method="self")
    assert asked.pop(CAT) is False
    assert list(asked.values()) == [True] * second.words


def test_nobody_reads_marks_or_takes_back_the_list_of_another(users: Path) -> None:
    owner = Learner(users)
    owner.mark(owner.reads("\n".join(WORDS)))
    (pasted,) = owner.lists()
    create_account(open_database(users), SOMEBODY["email"], SOMEBODY["password"], NOW)
    somebody = Learner(users, SOMEBODY)

    assert somebody.lists() == []
    assert not any(line.words[0].yours for line in somebody.reads("ねこ\nはし").lines)
    assert somebody.client.delete(f"/api/word-lists/{pasted.id}").status_code == 404
    somebody.say(kind="retracted", event=f"{pasted.id}/{CAT}")
    assert Learner(users).lists() == [pasted]

    signed_out = app_client(users)
    assert signed_out.get("/api/word-lists").status_code == 401
    assert signed_out.post("/api/word-lists/read", json={"text": "ねこ"}).status_code == 401
    assert signed_out.delete(f"/api/word-lists/{pasted.id}").status_code == 401


def test_reading_a_list_keeps_nothing_of_it(users: Path) -> None:
    learner = Learner(users)
    learner.reads("\n".join(WORDS))
    assert history(open_database(users), 1) == []
    english = learner.client.post("/api/word-lists/read", json={"text": "dog\ncat"}).json()
    assert english == {"kind": "no japanese"}


def test_what_was_known_already_takes_no_place_in_new_and_no_lesson_comes_back(
    users: Path,
) -> None:
    """I knew this on the pages of New: a word by hand in the spelling shown, a grammar point as in
    Lessons."""
    learner = Learner(users)
    knew: dict[str, str | None] = {}

    def mark(step: PageStep | MeetingStep) -> None:
        """Another page comes in its place, and as much of the day is left as before."""
        before = learner.today()
        if isinstance(step, MeetingStep):
            spelling = step.spelling if step.spelling in step.item.spellings else None
            learner.say(kind="marked", item=step.item.id, status="known", spelling=spelling)
        else:
            spelling = None
            learner.say(kind="marked", item=step.item.id, status="known", reason="lesson")
        knew[step.item.id] = spelling
        after = learner.today()
        assert (after.new, after.met, after.lessons) == (before.new, before.met, 0)
        coming = next_step(learner.client, "new")
        assert isinstance(coming, PageStep | MeetingStep) and coming.item.id not in knew

    for _ in range(2):
        lesson = next_step(learner.client, "new")
        assert isinstance(lesson, PageStep)
        mark(lesson)
    while isinstance(step := next_step(learner.client, "new"), PageStep):
        learner.send(answer(step))
    for _ in range(2):
        word = next_step(learner.client, "new")
        assert isinstance(word, MeetingStep)
        mark(word)

    # Each is checked in time, a word as it was shown, and none has a page before that.
    asked: dict[str, str | None] = {}
    for _ in range(CHECKED_WITHIN + 1):
        assert learner.today().lessons == 0
        while isinstance(step := next_step(learner.client, "reviews"), CardStep):
            asked.setdefault(step.item.id, Card.parse(step.card).spelling)
            learner.say(kind="reviewed", card=step.card, passed=True, method="self")
        assert isinstance(step, DoneStep)
        learner.now += timedelta(days=1)
    assert knew == {item: asked[item] for item in knew}


def test_the_lists_of_an_account_without_any_cost_no_look_at_its_history(users: Path) -> None:
    """Every question asks whether its word came from a list; most learners have none."""
    db: sqlite3.Connection = open_database(users)
    plan = db.execute(
        "EXPLAIN QUERY PLAN SELECT id FROM events WHERE account = 1"
        " AND id >= 'word-list/' AND id < 'word-list0' AND kind = 'Marked'"
    ).fetchall()
    assert any("USING INDEX" in str(row) for row in plan)
