import re
from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.library import WordView, word_page_view
from api.study import CardStep, DoneStep, MeetingStep, PageStep, picks
from api.word_pages import (
    Gap,
    Kanji,
    MixedUp,
    Narrower,
    OtherWord,
    SeenIn,
    Spelling,
    WordPage,
    WordPages,
    as_choices,
)
from api.word_pages import read_word_pages as read
from core.cards import Card
from core.settings import Settings
from store.pack import read_pack
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database
from tests.test_study import answer, next_step, session

KANJI = re.compile(r"[一-鿿]")
MORA = re.compile(r".[ゃゅょぁぃぅぇぉ]?")


def written(**changes: object) -> Mapping[str, object]:
    return {
        "id": "w:1205900",
        "word": "確認",
        "reading": "かくにん",
        "accent": 0,
        "means": "checking, making sure",
        "hook": "Ka-ku-nin: the check you do before leaving home.",
        "passage": "p0",
        "wrong_readings": ["かくじん"],
        "wrong_meanings": ["permission"],
        "mixed": [],
        "gap": None,
        **changes,
    }


def test_no_choice_may_be_offered_twice_or_be_right_where_it_is_wrong() -> None:
    WordPage.model_validate(written())
    gap = {"passage": "p1", "start": 0, "end": 2, "answer": "確認"}
    faults: list[Mapping[str, object]] = [
        {"wrong_readings": ["かくにん"]},
        {"wrong_meanings": ["permission", "permission"]},
        {"wrong_meanings": ["checking"]},
        {"means": "checking", "wrong_meanings": ["checking, making sure"]},
        # Without what stands in parentheses, each of these is one of the above or nothing.
        {"wrong_meanings": ["checking (of a ticket), making sure"]},
        {"wrong_meanings": ["permission", "(formal) permission"]},
        {"means": "(polite)"},
        {"wrong_meanings": ["(not) permission"]},
        {"wrong_meanings": ["permission (to go in"]},
        {"gap": {**gap, "others": [{"form": "確認", "why": None}]}},
        {"gap": {**gap, "others": []}},
    ]
    for fault in faults:
        with pytest.raises(ValidationError):
            WordPage.model_validate(written(**fault))

    alike = Narrower(means="checking (twice)", wrong_meanings=["checking (once)"], apart="Twice.")
    with pytest.raises(ValidationError):
        another(alike)


def test_a_kanji_is_shown_in_another_word_than_the_one_being_learned() -> None:
    def seen(word: str) -> SeenIn:
        return SeenIn(word=word, reading="よみ", means="a meaning")

    cards = {
        "確": Kanji(means="sure", seen_in=[seen("確認"), seen("確か")]),
        "認": Kanji(means="recognise", seen_in=[seen("確認")]),
    }
    view = word_page_view(WordPage.model_validate(written()), WordPages({}, cards, {}))
    assert [(k.kanji, k.seen_in and k.seen_in.word) for k in view.kanji] == [
        ("確", "確か"),
        ("認", None),
    ]


def test_every_page_written_can_be_shown_whole() -> None:
    pages = read()
    assert pages.by_word
    for page in pages.by_word.values():
        assert set(KANJI.findall(page.word)) <= pages.kanji.keys()
        assert page.accent is None or page.accent <= len(MORA.findall(page.reading))
        # A word with a reading to ask is asked it.
        assert page.word == page.reading or page.wrong_readings
        assert page.wrong_meanings
    for other in pages.spellings.values():
        assert set(KANJI.findall(other.spelling)) <= pages.kanji.keys()


def test_a_word_in_kanji_is_picked_by_reading_and_meaning_and_one_in_kana_by_meaning() -> None:
    page = WordPage.model_validate(written())

    def asks(spelling: str | None) -> list[str]:
        return [pick.asks for pick in picks(Card((page.id,), spelling, "recognize"), page)]

    assert asks("確認") == ["reading", "meaning"]
    assert asks(None) == ["meaning"]
    # The page says nothing of how another spelling is read, so the learner marks that card.
    assert asks("確忍") == []


def test_the_choices_of_a_meaning_leave_out_what_it_says_in_parentheses() -> None:
    page = WordPage.model_validate(
        written(
            means="checking (a fact)",
            wrong_meanings=["(written) permission", "to make (something) longer"],
        )
    )
    narrower = Narrower(
        means="checking twice (a ticket)", wrong_meanings=["paying (a fare)"], apart="Twice."
    )

    def choices(card: Card, other: Spelling | None = None) -> list[str]:
        meaning = picks(card, page, other)[-1]
        return [meaning.right, *(wrong.text for wrong in meaning.wrong)]

    asked = choices(Card((page.id,), "確認", "recognize"))
    assert asked == ["checking", "permission", "to make longer"]
    asked = choices(Card((page.id,), "確忍", "spelling"), another(narrower))
    assert asked == ["checking twice", "paying"]


@pytest.mark.parametrize(
    ("right", "wrong", "offered"),
    [
        # Each is cut from its end, at a comma or a semicolon.
        (
            "to fear; to be afraid of",
            ["to forget, to forget about", "to laugh, to smile"],
            ["to fear", "to forget", "to laugh"],
        ),
        # Of two ways as even, the fuller.
        ("fast; quick", ["slow, tardy"], ["fast, quick", "slow, tardy"]),
        # What tells two apart stays, though the third is shorter.
        (
            "hot, to the touch",
            ["hot, of the weather", "cold"],
            ["hot, to the touch", "hot, of the weather", "cold"],
        ),
    ],
)
def test_the_choices_of_a_meaning_are_about_as_long_as_each_other(
    right: str, wrong: list[str], offered: list[str]
) -> None:
    assert [*as_choices(right, wrong)] == offered


# Of four choices a guess finds one in four.
MOST_OFTEN = 0.35


@pytest.mark.parametrize("rung", ["recognize", "gap"])
def test_the_longest_choice_is_seldom_the_right_one(rung: str) -> None:
    longest = right = 0
    for page in read().by_word.values():
        if rung == "gap" and page.gap is None:
            continue
        pick = picks(Card((page.id,), None, rung), page)[-1]
        others = [len(wrong.text) for wrong in pick.wrong]
        lengths = [len(pick.right), *others]
        if len(others) == 3 and lengths.count(max(lengths)) == 1:
            longest += 1
            right += len(pick.right) > max(others)
    assert longest and right / longest < MOST_OFTEN


def another(narrower: Narrower | None = None) -> Spelling:
    return Spelling(
        id="w:1205900",
        spelling="確忍",
        reading="かくにん",
        first=False,
        wrong_readings=["かくしん"],
        narrower=narrower,
        passage=None,
    )


def test_another_spelling_is_asked_for_its_reading_and_for_a_meaning_of_its_own() -> None:
    narrower = Narrower(means="checking twice", wrong_meanings=["checking once"], apart="Twice.")
    page = WordPage.model_validate(written())

    def right(rung: str, other: Spelling, page: WordPage | None = page) -> list[str]:
        return [pick.right for pick in picks(Card((other.id,), "確忍", rung), page, other)]

    assert right("spelling", another()) == ["かくにん"]
    assert right("spelling", another(narrower)) == ["かくにん", "checking twice"]
    # A word that begins with it is asked its meaning too, where a page says what that is.
    assert right("recognize", another()) == ["かくにん", "checking"]
    assert right("recognize", another(), page=None) == []


@pytest.fixture
def users(tmp_path: Path) -> Path:
    return owner_database(tmp_path)


@pytest.fixture
def pages(users: Path) -> WordPages:
    """A page for the first word in kanji a new learner meets, on the sentence they meet it in."""
    word = first_word_in_kanji(signed_in(app_client(users)))
    assert word.passage is not None
    span = next(s for s in word.passage.spans if word.item.id in s.items)
    gap = Gap(
        passage=word.passage.id,
        start=span.start,
        end=span.end,
        answer=word.passage.text[span.start : span.end],
        others=[OtherWord(form="猫", why="A cat does not fit."), OtherWord(form="犬", why=None)],
    )
    kanji = {
        character: Kanji(
            means="a meaning",
            seen_in=[
                SeenIn(word=word.spelling, reading="よみ", means="the word itself"),
                SeenIn(word="別", reading="べつ", means="another word"),
            ],
        )
        for character in KANJI.findall(word.spelling)
    }
    page = WordPage(
        id=word.item.id,
        word=word.spelling,
        reading=word.item.readings[0],
        accent=1,
        means="what the page says it means (in a text)",
        hook="A line to remember it by.",
        passage=word.passage.id,
        wrong_readings=["ちがう"],
        wrong_meanings=["something else"],
        mixed=[MixedUp(word="犬", reading="いぬ", means="dog", apart="A dog is not this.")],
        gap=gap,
    )
    return WordPages({page.id: page}, kanji, {})


def signed_in(client: TestClient) -> TestClient:
    client.post("/api/session", json=OWNER)
    return client


def first_word_in_kanji(client: TestClient) -> MeetingStep:
    """What a new learner's day shows after what comes before it is met."""
    for n in range(Settings().new_budget):
        step = next_step(client, "new")
        if isinstance(step, MeetingStep) and KANJI.search(step.spelling):
            return step
        assert isinstance(step, PageStep | MeetingStep)
        post(client, f"before-{n}", NOW - timedelta(minutes=9), answer(step))
    raise AssertionError("the first day has no word in kanji")


def post(client: TestClient, id: str, when: datetime, payload: Mapping[str, object]) -> None:
    sent = client.post("/api/events", json=[{"id": id, "at": when.isoformat(), "payload": payload}])
    assert sent.json()["refused"] == []


def test_a_word_with_a_page_is_met_from_it_and_picked(users: Path, pages: WordPages) -> None:
    (page,) = pages.by_word.values()
    steps = session(signed_in(app_client(users, word_pages=pages)), "new")

    met = next(s for s in steps if isinstance(s, MeetingStep) and s.item.id == page.id)
    assert met.item.meaning == [page.means]
    assert met.item.page is not None
    assert (met.item.page.hook, met.item.page.mixed) == (page.hook, page.mixed)
    assert met.passage is not None and met.passage.id == page.passage

    cards = [s for s in steps if isinstance(s, CardStep)]
    for card in cards:
        assert bool(card.picks) == (card.item.id == page.id)
    # The whole meaning is there for the answer, though the choice leaves some of it out.
    asked = next(card for card in cards if card.item.id == page.id)
    assert isinstance(asked.item, WordView) and asked.item.meaning == [page.means]
    assert asked.picks[-1].right == "what the page says it means"
    # Its gap question waits for another day.
    assert {card.rung for card in cards} <= {"recognize", "sentence"}


def practise(users: Path, pages: WordPages, day: int) -> list[CardStep]:
    """The reviews of a day after the first, all passed, each a second after the last."""
    now = NOW + timedelta(days=day)
    client = signed_in(app_client(users, word_pages=pages, now=now))
    found: list[CardStep] = []
    while isinstance(step := next_step(client, "reviews"), CardStep):
        when = now - timedelta(minutes=5) + timedelta(seconds=len(found))
        post(client, f"day{day}-{len(found)}", when, answer(step))
        found.append(step)

    # Every one of them is counted as practice, a gap question's first time too.
    assert client.get("/api/today").json()["reviewed"] == len(found)
    return found


def test_the_gap_question_is_a_review_days_after_the_word_was_read(
    users: Path, pages: WordPages
) -> None:
    (page,) = pages.by_word.values()
    session(signed_in(app_client(users, word_pages=pages)), "new")
    asked = {
        day: [step.rung for step in practise(users, pages, day) if step.item.id == page.id]
        for day in range(1, 12)
    }

    first_read = next(day for day, rungs in asked.items() if rungs == ["recognize"])
    first_gap = next(day for day, rungs in asked.items() if rungs == ["gap"])
    assert first_gap >= first_read + Settings().spacing_days
    assert all(len(rungs) <= 1 for rungs in asked.values())


def test_the_gap_question_waits_until_a_day_begins_on_which_its_sentence_can_be_read(
    users: Path, pages: WordPages
) -> None:
    (page,) = pages.by_word.values()
    assert page.gap is not None
    pack = read_pack(FIXTURE)
    columns = [i for i, column in enumerate(pack.columns) if column.item == page.id]
    holding = pack.appearance_passages[np.isin(pack.appearance_columns, columns)]
    longest = int(holding[np.argmax(pack.passage_words[holding])])
    gap = page.gap.model_copy(update={"passage": pack.passages[longest]})
    hard = replace(pages, by_word={page.id: page.model_copy(update={"gap": gap})})

    def asked(*days: int) -> set[str]:
        steps = [step for day in days for step in practise(users, hard, day)]
        return {step.rung for step in steps if step.item.id == page.id}

    session(signed_in(app_client(users, word_pages=hard)), "new")
    assert asked(*range(1, 12)) == {"recognize"}

    evening = NOW + timedelta(days=12)
    client = signed_in(app_client(users, word_pages=hard, now=evening))
    inside: list[int] = pack.appearance_columns[pack.appearance_passages == longest].tolist()
    for item in sorted({pack.columns[column].item for column in inside} - {page.id}):
        known = {"kind": "marked", "item": item, "status": "known", "reason": "hand"}
        post(client, f"known-{item}", evening - timedelta(minutes=9), known)
    assert "gap" not in asked(12)
    assert "gap" in asked(*range(13, 18))


def test_the_gap_question_shows_its_own_sentence_and_says_why_a_wrong_word_is_wrong(
    users: Path, pages: WordPages
) -> None:
    (page,) = pages.by_word.values()
    assert page.gap is not None
    client = signed_in(app_client(users, word_pages=pages))
    session(client, "new")
    assert client.put("/api/settings", json={"readings": "kanji"}).status_code == 200
    reviews = (step for day in range(1, 12) for step in practise(users, pages, day))
    step = next(step for step in reviews if step.rung == "gap")

    assert step.passage is not None and step.passage.id == page.gap.passage
    # Its answer shows the word as it is written, not only as it is read.
    assert step.spelling == page.word != page.reading
    assert step.gap is not None
    at = step.gap
    assert step.passage.text[at.start : at.end] == page.gap.answer
    # No reading over the gap, which would give the word away, though every kanji has its own.
    assert step.passage.ruby
    assert not any(at.start <= ruby.start < at.end for ruby in step.passage.ruby)
    (pick,) = step.picks
    assert (pick.asks, pick.right) == ("word", page.gap.answer)
    assert [(w.text, w.why) for w in pick.wrong] == [("猫", "A cat does not fit."), ("犬", None)]
    assert step.back_in > 0


@pytest.fixture
def typist(users: Path, pages: WordPages) -> TestClient:
    """On the day the page's word is to be typed: it was read right for months, never typed."""
    (page,) = pages.by_word.values()
    client = signed_in(app_client(users, word_pages=pages))
    card = Card((page.id,), page.word, "recognize").id
    for days_ago in (103, 102, 98, 88, 61):
        passed = {"kind": "reviewed", "card": card, "passed": True, "method": "choice"}
        post(client, f"{days_ago} days ago", NOW - timedelta(days=days_ago), passed)
    return client


def test_a_word_to_be_typed_shows_its_sentence_without_it_and_nothing_to_pick(
    typist: TestClient, pages: WordPages
) -> None:
    (page,) = pages.by_word.values()
    step = next_step(typist, "reviews")

    assert isinstance(step, CardStep) and page.gap is not None
    assert (step.rung, step.item.id, step.picks) == ("cloze", page.id, [])
    assert step.passage is not None and step.passage.id == page.gap.passage
    assert step.gap is not None
    assert step.passage.text[step.gap.start : step.gap.end] == page.gap.answer
    assert not any(step.gap.start <= r.start < step.gap.end for r in step.passage.ruby)
    assert step.back_in == Settings().spacing_days

    passed = {**answer(step), "method": "typed", "answer": "ねこ\nいぬ"}
    post(typist, "typed", NOW, passed)
    assert isinstance(next_step(typist, "reviews"), DoneStep)
    assert typist.get("/api/today").json()["reviewed"] == 1


def test_what_is_typed_is_the_word_or_another_and_why(typist: TestClient, pages: WordPages) -> None:
    (page,) = pages.by_word.values()

    def said(typed: str) -> object:
        return typist.post("/api/study/typed", json={"word": page.id, "typed": typed}).json()

    assert said(page.reading) == {"kind": "right", "as_asked": True}
    starts = MORA.findall(page.reading)[0]
    assert said("猫") == {"kind": "another", "why": "A cat does not fit.", "starts": starts}
    assert said("犬") == {"kind": "another", "why": None, "starts": starts}


def test_a_word_without_a_sentence_cannot_be_typed(typist: TestClient) -> None:
    sent = {"word": "w:1", "typed": "ねこ"}
    assert typist.post("/api/study/typed", json=sent).status_code == 404
