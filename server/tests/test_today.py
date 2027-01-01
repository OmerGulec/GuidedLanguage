"""Today as the web app asks for it (docs/today.md), for simulated learners on the fixture pack."""

from collections.abc import Mapping
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.study import CardStep, DoneStep, Part, picks
from api.today import (
    Amounts,
    CoveredCard,
    DayList,
    Kind,
    Miss,
    OpenCard,
    Show,
    Today,
    missed_by,
)
from api.word_pages import WordPage, WordPages, read_word_pages
from core.cards import Card
from core.settings import Settings
from tests.server import NOW
from tests.test_dictionary_api import client_of, client_on, overview, record, users_of
from tests.test_study import answer, next_step, session

STEPS: tuple[Show, ...] = ("lessons", "reviews", "new")
KINDS: tuple[Kind, ...] = ("words", "grammar")
LONGEST_PART = 300
STARTS_BEFORE: Mapping[Part, int] = {"lessons": 900, "reviews": 600, "new": 300}
# Learners on a day with words to be typed, and on one with a known word in another spelling.
TYPING = ("three-months", 22)
SPELLING = ("back-after-months", 5)
LEARNERS = [("importer", 0), ("third-day", 0), ("third-day", 40), TYPING, SPELLING]


@pytest.fixture(scope="module")
def pages() -> WordPages:
    return read_word_pages()


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("learners")


def today(client: TestClient) -> Today:
    return Today.model_validate(client.get("/api/today").json())


def listed(client: TestClient, show: Show, of: Kind | None = None) -> DayList:
    asked = {"show": show} | ({} if of is None else {"of": of})
    return DayList.model_validate(client.get("/api/today/list", params=asked).json())


def cards(*lists: DayList) -> list[OpenCard | CoveredCard]:
    return [card for found in lists for group in found.groups for card in group.cards]


def item_in(card: OpenCard | CoveredCard) -> str:
    """A card is keyed by its question, or by its item where no one question is meant."""
    return Card.parse(card.key).items[0] if "/" in card.key else card.key


def part(found: DayList, name: str) -> list[OpenCard | CoveredCard]:
    return [card for group in found.groups if group.name == name for card in group.cards]


def size(found: DayList) -> int:
    return len(cards(found)) + found.unnamed + found.respelled


def every_list(client: TestClient) -> list[DayList]:
    stands = [listed(client, s, of) for s in ("held", "back", "learned", "fading") for of in KINDS]
    return [*(listed(client, show) for show in (*STEPS, "missed")), *stands]


def go_through(
    client: TestClient,
    part: Part,
    most: int = LONGEST_PART,
    *,
    passed: bool = True,
    days_on: int = 0,
) -> list[CardStep]:
    """The cards of a part, as many or to its end, one a second and each part in minutes of its own;
    where they are not passed, each is missed once."""
    begins = NOW + timedelta(days=days_on, seconds=-STARTS_BEFORE[part])
    asked: list[CardStep] = []
    for n in range(LONGEST_PART):
        step = next_step(client, part)
        if isinstance(step, DoneStep) or len(asked) == most:
            return asked
        again = isinstance(step, CardStep) and step.card in {one.card for one in asked}
        said = answer(step, passed=passed or again)
        if isinstance(step, CardStep):
            asked.append(step)
            if step.rung == "cloze":
                said |= {"method": "typed", "answer": "よむ"}
        record(client, said, last=begins + timedelta(seconds=n))
    raise AssertionError(f"no end after {LONGEST_PART} steps")


@pytest.mark.parametrize(("name", "days_on"), LEARNERS)
def test_every_number_is_the_length_of_its_list(
    name: str, days_on: int, folder: Path, pages: WordPages
) -> None:
    client = client_of(name, folder, pages, days_on)
    expect_numbers_to_be_lengths(client)
    for n in range(6):
        step = next_step(client, "reviews" if n % 2 else "new")
        if not isinstance(step, DoneStep):
            said = answer(step, passed=n % 4 != 1)
            record(client, said, last=NOW + timedelta(days=days_on, minutes=n - 9))
    expect_numbers_to_be_lengths(client)


def expect_numbers_to_be_lengths(client: TestClient) -> None:
    day = today(client)
    misses = day.missed.model_dump()
    counts = {"lessons": day.lessons, "reviews": day.reviews, "new": day.new}
    for show in STEPS:
        found = listed(client, show)
        assert size(found) - len(part(found, "done")) == counts[show]
    missed = {group.name: len(group.cards) for group in listed(client, "missed").groups}
    assert missed == {part: n for part, n in misses.items() if n}
    assert sum(misses.values()) <= day.answered >= day.reviewed

    standing: tuple[Show, ...] = ("held", "back", "learned", "fading")
    for show in standing:
        counted: Amounts | None = getattr(day.stands, show)
        lengths = {of: size(listed(client, show, of)) for of in KINDS}
        assert lengths == ({"words": 0, "grammar": 0} if counted is None else counted.model_dump())
        assert size(listed(client, show)) == sum(lengths.values())
    for found in every_list(client):
        assert len({card.key for card in cards(found)}) == len(cards(found))

    # Known and fading are the Dictionary's.
    front = overview(client)
    assert (day.stands.held.words, day.stands.fading.words) == (
        front.words.held,
        front.words.fading,
    )
    assert (day.stands.held.grammar, day.stands.fading.grammar) == (
        front.grammar.held,
        front.grammar.fading,
    )


@pytest.mark.parametrize(
    ("name", "days_on", "passed"),
    [
        ("second-day", 0, True),
        ("third-day", 0, True),
        ("third-day", 0, False),
        ("importer", 0, True),
        (*TYPING, True),
        (*SPELLING, True),
    ],
)
def test_new_brings_what_it_listed_in_the_morning(
    name: str, days_on: int, passed: bool, folder: Path, pages: WordPages
) -> None:
    client = client_of(name, folder, pages, days_on)
    morning = {item_in(card) for card in part(listed(client, "new"), "coming")}
    for step in ("lessons", "reviews", "new"):
        go_through(client, step, passed=passed, days_on=days_on)
    found = listed(client, "new")
    assert {item_in(card) for card in part(found, "done")} == morning
    assert part(found, "coming") == [] and morning


def test_a_review_to_come_shows_the_word_alone_in_every_list_until_it_is_answered(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("third-day", folder, pages, days_on=40)
    coming = {Card.parse(card.key) for card in cards(listed(client, "reviews"))}
    items = {item for card in coming for item in card.items}
    assert len(items) > 5
    assert not items & {card.item for card in cards(*every_list(client)) if card.kind == "open"}

    step = next_step(client, "reviews")
    assert isinstance(step, CardStep)
    covered = next(c for c in cards(listed(client, "reviews")) if c.key == step.card)
    assert covered.model_dump().keys() == {"kind", "key", "written", "answers"}
    record(client, answer(step), last=NOW + timedelta(days=40))
    (done,) = part(listed(client, "reviews"), "done")
    assert isinstance(done, OpenCard) and (done.key, done.item) == (step.card, step.item.id)
    assert done.means and done.written == covered.written
    assert done.answers == [*covered.answers, True][-10:]


def test_a_word_whose_question_asks_for_it_is_counted_and_named_nowhere(
    folder: Path, pages: WordPages
) -> None:
    name, days_on = TYPING
    before = client_of(name, folder, pages, days_on)
    found = listed(before, "reviews")
    lists = cards(*every_list(before))
    named = {card.item for card in lists if isinstance(card, OpenCard)}
    named |= {item_in(card) for card in lists if "/" in card.key}
    unnamed = [listed(before, show, "words").unnamed for show in ("held", "fading")]

    done = go_through(before, "reviews", today(before).reviews, days_on=days_on)
    asked = {step.item.id for step in done if step.rung in ("cloze", "gap")}
    assert len(asked) == found.unnamed == sum(unnamed) > 0
    assert named.isdisjoint(asked)


def test_a_word_to_be_asked_in_two_spellings_is_shown_in_the_one_that_comes_first(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("third-day", folder, pages, days_on=40)
    asked = go_through(client_of("third-day", folder, pages, days_on=40), "reviews", 8, days_on=40)
    word = next(
        step.item
        for step in asked
        if step.item.kind == "word" and step.spelling in step.item.spellings
    )
    in_kana = Card((word.id,), None, "recognize").id
    said = {"kind": "reviewed", "card": in_kana, "passed": True, "method": "self"}
    record(client, said, last=NOW + timedelta(days=10))

    found = listed(client, "reviews")
    shown = [card.key for card in cards(found) if Card.parse(card.key).items == (word.id,)]
    left = today(client).reviews
    assert (found.respelled, size(found)) == (1, left)
    first = next(
        step
        for step in go_through(client, "reviews", left - 1, days_on=40)
        if step.item.id == word.id
    )
    assert shown == [first.card]


@pytest.mark.parametrize(("name", "days_on"), [("importer", 200), SPELLING])
def test_nothing_told_in_the_morning_is_asked_later_that_day(
    name: str, days_on: int, folder: Path, pages: WordPages
) -> None:
    """The day's limit lets another word in where a missed one was only marked known, or where a
    word's other spelling now waits; and New asks known words in another spelling."""
    client = client_of(name, folder, pages, days_on)
    first = {item_in(card) for card in cards(listed(client, "reviews"))}
    lists = [listed(client, "held", "words"), listed(client, "fading", "words")]
    told = {card.item for card in cards(*lists) if isinstance(card, OpenCard)}
    assert told

    asked = [
        step.item.id for step in go_through(client, "reviews", 30, passed=False, days_on=days_on)
    ]
    later = {item_in(card) for card in cards(listed(client, "reviews"))}
    assert name != "importer" or later - first
    spelled = [
        s for s in go_through(client, "new", days_on=days_on) if s.card.endswith("/spelling")
    ]
    assert name == "importer" or spelled
    assert told.isdisjoint({*asked, *later, *(step.item.id for step in spelled)})


def test_what_was_missed_goes_by_the_first_answer_of_the_day(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("third-day", folder, pages, days_on=40)
    moment = NOW + timedelta(days=40)
    first = next_step(client, "reviews")
    assert isinstance(first, CardStep)
    record(client, answer(first, passed=False), last=moment - timedelta(minutes=30))
    assert [c.key for c in cards(listed(client, "missed"))] == [first.card]
    (again,) = part(listed(client, "reviews"), "again")
    assert isinstance(again, OpenCard) and again.answers[-1] is False

    record(client, answer(first), last=moment - timedelta(minutes=5))
    second = next_step(client, "reviews")
    assert isinstance(second, CardStep) and second.card != first.card
    record(client, answer(second), last=moment - timedelta(minutes=4))
    record(client, answer(second, passed=False), last=moment - timedelta(minutes=3))
    day = today(client)
    assert (day.answered, day.reviewed, day.missed.reviews) == (2, 2, 1)
    (missed,) = cards(listed(client, "missed"))
    assert (missed.key, missed.answers[-2:]) == (first.card, [False, True])

    # An answer undone was never given.
    undone = {"kind": "retracted", "event": f"{moment - timedelta(minutes=30)}0000"}
    record(client, undone, last=moment - timedelta(minutes=2))
    assert today(client).missed.reviews == 0
    assert today(client_of("third-day", folder, pages, days_on=40)).stands.back is None


def test_a_word_typed_wrong_is_reviewed_and_not_missed(folder: Path, pages: WordPages) -> None:
    name, days_on = TYPING
    client = client_of(name, folder, pages, days_on)
    done = go_through(client, "reviews", today(client).reviews, passed=False, days_on=days_on)
    typed = {step.card for step in done if step.rung == "cloze"}
    assert typed
    assert typed <= {card.key for card in part(listed(client, "reviews"), "done")}
    missed = {card.key for card in cards(listed(client, "missed"))}
    assert missed == {step.card for step in done} - typed


@pytest.mark.parametrize("spelling", [None, "別の字"])
def test_a_word_missed_in_a_text_is_among_the_missed(
    spelling: str | None, folder: Path, pages: WordPages
) -> None:
    """In another spelling than it was learned in, the miss begins a card of its own, which is no
    new item's."""
    client = client_of("third-day", folder, pages)
    known = next(card for card in cards(listed(client, "held", "words")) if card.kind == "open")
    said = {"kind": "missed", "item": known.item, "passage": "p", "surface": "", "context": ""}
    record(client, said if spelling is None else said | {"spelling": spelling})
    (missed,) = cards(listed(client, "missed"))
    assert isinstance(missed, OpenCard) and missed.item == known.item
    assert missed.miss == Miss(how="in a text", picked=[], apart=[])
    assert (missed.written == spelling) == (spelling is not None)
    day = today(client)
    assert (day.reviewed, day.missed.reviews, day.met) == (1, 1, 0)


def test_new_ends_on_as_many_as_it_began_with_when_pages_were_read_the_day_before(
    folder: Path, pages: WordPages
) -> None:
    users = users_of("day-zero", folder)
    client, read = client_on(users, pages), 0
    while not isinstance(step := next_step(client, "new"), CardStep | DoneStep):
        record(client, answer(step), last=NOW - timedelta(seconds=STARTS_BEFORE["new"] - read))
        read += 1

    client = client_on(users, pages, days_on=1)
    morning = today(client)
    assert read > 0 and morning.met == 0
    go_through(client, "new", days_on=1)
    evening = today(client)
    assert (evening.new, evening.met) == (0, morning.new)


def test_what_was_missed_in_new_and_in_lessons_is_told_too(folder: Path, pages: WordPages) -> None:
    client = client_of("importer", folder, pages)
    parts: tuple[Part, ...] = ("lessons", "new")
    asked = {part: go_through(client, part, passed=False) for part in parts}
    first = {part: list(dict.fromkeys(s.card for s in steps)) for part, steps in asked.items()}
    assert all(first.values())

    day, found = today(client), listed(client, "missed")
    assert (day.missed.lessons, day.missed.new) == (len(first["lessons"]), len(first["new"]))
    # The latest first.
    for part in parts:
        shown = next(group for group in found.groups if group.name == part)
        assert [card.key for card in shown.cards] == first[part][::-1]
    assert day.beside == found


def test_a_word_only_marked_known_is_not_new_today_and_its_first_answer_is_a_review(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("third-day", folder, pages)
    marked = [card.item for card in cards(listed(client, "new")) if card.kind == "open"][:6]
    before = today(client).stands.held
    said = [{"kind": "marked", "item": item, "status": "known"} for item in marked]
    record(client, *said, last=NOW - timedelta(minutes=9))
    step = next_step(client, "reviews")
    assert isinstance(step, CardStep)
    record(client, answer(step), last=NOW - timedelta(minutes=8))
    stands = today(client).stands
    assert stands.learned == Amounts(words=0, grammar=0)
    assert stands.held.words + stands.held.grammar >= before.words + before.grammar + len(marked)

    # A mark made today may come up today, and end there.
    word = next(item for item in marked if item in pages.by_word)
    card = {"kind": "reviewed", "card": f"{word}/recognize", "method": "self"}
    reviewed, met = today(client).reviewed, today(client).met
    record(client, card | {"passed": False}, last=NOW - timedelta(minutes=7))
    day = today(client)
    assert (day.reviewed, day.missed.reviews, day.met) == (reviewed + 1, 1, met)


def test_a_line_read_twice_is_read_once(folder: Path, pages: WordPages) -> None:
    client = client_of("third-day", folder, pages)
    passage = client.get("/api/reader/next").json()["offer"]["passage"]["id"]
    read = {"kind": "read", "passage": passage, "modality": "reading"}
    left = today(client).reading
    record(client, read, last=NOW - timedelta(minutes=9))
    once = today(client)
    assert once.words_read == left - once.reading > 0
    record(client, read, last=NOW - timedelta(minutes=8))
    assert today(client).words_read == once.words_read


def test_grammar_known_this_morning_is_not_new_once_its_lesson_was_read(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("importer", folder, pages)
    morning = [listed(client, show, "grammar") for show in ("held", "fading")]
    known = {item_in(card) for card in cards(*morning)}
    asked = {step.item.id for step in go_through(client, "lessons")}
    assert asked & known
    assert known.isdisjoint(map(item_in, cards(listed(client, "learned"))))


def test_grammar_that_came_without_its_lesson_is_told_where_it_is_listed(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("importer", folder, pages)
    for of in KINDS:
        found = [listed(client, show, of) for show in ("held", "fading")]
        assert any(one.came_along for one in found) == (of == "grammar")


def test_the_first_answer_to_a_word_marked_known_is_a_review(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("importer", folder, pages, days_on=200)
    step = next_step(client, "reviews")
    assert isinstance(step, CardStep) and step.item.kind == "word"
    record(client, answer(step, passed=False), last=NOW + timedelta(days=200))
    day = today(client)
    assert (day.reviewed, day.missed.reviews, day.met) == (1, 1, 0)


def test_new_says_when_what_was_missed_has_its_places(folder: Path, pages: WordPages) -> None:
    client = client_of("importer", folder, pages, days_on=200)
    places, missed = today(client).new, 0
    for n in range(2 * places):
        step = next_step(client, "reviews")
        assert not isinstance(step, DoneStep)
        asked = isinstance(step, CardStep)
        said = answer(step, passed=not asked)
        record(client, said, last=NOW + timedelta(days=200, seconds=n - 60))
        missed += asked
        # A word missed has one place, before its page comes up again as after.
        day = today(client)
        assert (day.missed.reviews, day.new) == (missed, places - missed)
        assert day.retaught_instead == (missed == places)
    assert missed == places


def test_what_is_known_since_this_morning_is_told_apart_as_back_or_new(
    folder: Path, pages: WordPages
) -> None:
    morning = today(client_of("third-day", folder, pages, days_on=40)).stands
    assert (morning.back, morning.learned) == (None, None)

    client = client_of("third-day", folder, pages, days_on=40)
    moment = NOW + timedelta(days=40)
    asked = {"new": 0, "reviews": 0}
    parts: tuple[Part, ...] = ("reviews", "new")
    for name in parts:
        for n in range(LONGEST_PART):
            step = next_step(client, name)
            if isinstance(step, DoneStep):
                break
            asked[name] += isinstance(step, CardStep)
            minutes = 60 if name == "reviews" else 30
            record(client, answer(step), last=moment - timedelta(minutes=minutes, seconds=-n))

    evening = today(client).stands
    assert evening.back is not None and evening.learned is not None
    assert evening.back.words > 0 and evening.learned.words > 0
    for of in KINDS:
        held, back, new = (
            getattr(counted, of) for counted in (evening.held, evening.back, evening.learned)
        )
        assert held == getattr(morning.held, of) + back + new
    met = {card.key for card in part(listed(client, "new"), "done")}
    assert {card.key for card in cards(listed(client, "learned"))} <= met


def test_beside_the_day_stands_what_is_new_until_it_is_done_then_what_was_missed(
    folder: Path, pages: WordPages
) -> None:
    client = client_of("third-day", folder, pages)
    first = today(client).beside
    assert first is not None and first == listed(client, "new")
    assert len(part(first, "coming")) == today(client).new > 0

    reviewed = go_through(client, "reviews", 1, passed=False)
    beside = today(client).beside
    assert beside is not None and beside.show == "new"
    session(client, "new")
    after = today(client)
    assert (after.new, after.beside) == (0, listed(client, "missed"))
    assert [card.key for card in cards(listed(client, "missed"))] == [reviewed[0].card]


def test_another_spelling_is_covered_until_it_is_asked(folder: Path, pages: WordPages) -> None:
    """Its question is how the word is read so, which the card would tell."""
    name, days_on = SPELLING
    client = client_of(name, folder, pages, days_on)
    found = [card for card in cards(listed(client, "new")) if isinstance(card, CoveredCard)]
    assert found
    assert {Card.parse(card.key).rung for card in found} == {"spelling"}

    asked = {step.card: step for step in go_through(client, "new", days_on=days_on)}
    done = {card.key: card for card in cards(listed(client, "new"))}
    for card in found:
        after = done[card.key]
        assert isinstance(after, OpenCard)
        assert (card.written, after.written) == (asked[card.key].spelling, card.written)
        assert after.reading == asked[card.key].picks[0].right


@pytest.mark.parametrize("word", ["未だ", "煙草"])
def test_the_pitch_line_is_only_over_the_reading_it_is_of(
    word: str, folder: Path, pages: WordPages
) -> None:
    """未だ is いまだ, where its page has the pitch of まだ."""
    (other,) = [other for other in pages.spellings.values() if other.spelling == word]
    page = pages.by_word[other.id]
    assert page.accent is not None and page.reading != other.reading
    client = client_of("third-day", folder, pages)
    for spelling in (None, word):
        subject = other.id if spelling is None else f"{other.id}@{spelling}"
        said = {"kind": "reviewed", "card": f"{subject}/recognize", "method": "self"}
        record(
            client, said | {"passed": False}, last=NOW - timedelta(minutes=9, seconds=len(subject))
        )
    shown = {card.written: card for card in cards(listed(client, "missed")) if card.kind == "open"}
    assert (shown[word].reading, shown[word].accent) == (other.reading, None)
    assert shown[page.reading].accent == page.accent


def test_the_day_ends_with_what_the_next_one_brings(folder: Path, pages: WordPages) -> None:
    users = users_of("third-day", folder)
    client = client_on(users, pages)
    assert today(client).tomorrow is None
    go_through(client, "reviews", today(client).reviews)
    session(client, "new")
    while (offer := client.get("/api/reader/next").json()["offer"]) and today(client).reading:
        assert offer["kind"] == "sentence"
        read = {"kind": "read", "passage": offer["passage"]["id"], "modality": "reading"}
        record(client, read, last=NOW - timedelta(seconds=30 + today(client).reading))

    day = today(client)
    assert (day.lessons, day.reviews, day.new, day.reading) == (0, 0, 0, 0)
    assert day.words_read >= Settings().reading_start
    assert day.tomorrow is not None
    brings = today(client_on(users, pages, days_on=1))
    assert (brings.lessons, brings.reviews, brings.new) == (
        day.tomorrow.lessons,
        day.tomorrow.reviews,
        day.tomorrow.new,
    )


@pytest.mark.parametrize("name", ["third-day", "texts-open"])
def test_the_line_reading_starts_with_is_the_one_the_library_opens_on(
    name: str, folder: Path, pages: WordPages
) -> None:
    client = client_of(name, folder, pages)
    offer = client.get("/api/reader/next").json()["offer"]
    assert offer["kind"] == ("text" if name == "texts-open" else "sentence")
    opens_on = (
        offer["passage"]
        if offer["kind"] == "sentence"
        else offer["text"]["lines"][offer["stretch"]["first"]]
    )
    assert client.get("/api/reader/start").json() == {"line": opens_on["text"]}


def of_word(pages: WordPages, word: str) -> WordPage:
    return next(page for page in pages.by_word.values() if page.word == word)


def test_a_miss_says_what_was_picked_and_how_the_two_differ(pages: WordPages) -> None:
    invite = of_word(pages, "招待")
    asked = picks(Card((invite.id,), "招待", "recognize"), invite)
    reading, meaning = asked
    mixed = next(other for other in invite.mixed if other.reading == "しょうかい")
    assert missed_by(["しょうかい", meaning.right], asked, invite) == Miss(
        how="picked", picked=["しょうかい"], apart=[mixed.apart]
    )
    assert missed_by([reading.right, meaning.right], asked, invite).how == "guessed"
    assert missed_by([reading.right], asked, invite) == Miss(how="unknown", picked=[], apart=[])
    unlike = next(w.text for w in reading.wrong if w.text not in {m.reading for m in invite.mixed})
    assert missed_by([unlike, meaning.right], asked, invite).apart == []

    amount = of_word(pages, "数")
    gap = picks(Card((amount.id,), None, "gap"), amount)
    (why,) = [choice.why for choice in gap[0].wrong if choice.text == "量"]
    apart = next(other.apart for other in amount.mixed if other.word == "量")
    assert why is not None and why != apart
    # What tells the two words apart anywhere comes before what is said of the one sentence.
    assert missed_by(["量"], gap, amount).apart == [apart]
    alone = amount.model_copy(update={"mixed": []})
    assert missed_by(["量"], gap, alone).apart == [why]
