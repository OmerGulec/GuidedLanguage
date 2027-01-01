"""What the screens are given of a word that is written in more than one way (004)."""

from collections.abc import Sequence
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.library import Library, Viewer, WordView, load_library, passage_view, word_view
from api.study import CardStep, MeetingStep
from api.word_pages import Kanji, Narrower, SeenIn, Spelling, WordPage, WordPages
from core.cards import Card
from core.events import Chosen, Event, Introduced, Missed, Reviewed
from core.settings import Settings
from core.state import EMPTY
from core.values import values
from store.accounts import account_by_email
from store.database import open_database
from store.events import append
from tests.history import TOKYO, at, event
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, app_client, owner_database
from tests.test_study import Shown, next_step, session

# Mostly written in kana in the fixture; mostly 聞く, now and then 聴く.
KNOW, HEAR = "w:1606560", "w:1591110"
IN_KANA, IN_KANJI = Card((KNOW,), None, "recognize"), Card((KNOW,), "分かる", "recognize")
# The study days of answers that make a word well known by the day the app shows, the first.
WELL_KNOWN = (-40, -39, -36, -26, -3)


def page(id: str, word: str, reading: str) -> WordPage:
    return WordPage(
        id=id,
        word=word,
        reading=reading,
        accent=None,
        means="its meaning",
        hook=None,
        passage="",
        wrong_readings=["ちがう"],
        wrong_meanings=["another meaning"],
        mixed=[],
        gap=None,
    )


def other(id: str, spelling: str, reading: str, narrower: Narrower | None = None) -> Spelling:
    return Spelling(
        id=id,
        spelling=spelling,
        reading=reading,
        first=narrower is None,
        wrong_readings=["ちがう"],
        narrower=narrower,
        passage=None,
    )


CLOSELY = Narrower(means="to listen", wrong_meanings=["to talk"], apart="聴く is with care.")
PAGES = WordPages(
    by_word={KNOW: page(KNOW, "わかる", "わかる"), HEAR: page(HEAR, "聞く", "きく")},
    kanji={
        "分": Kanji(
            means="part, to part",
            seen_in=[
                SeenIn(word="分かる", reading="わかる", means="to understand"),
                SeenIn(word="半分", reading="はんぶん", means="half"),
            ],
        )
    },
    spellings={
        KNOW: other(KNOW, "分かる", "わかる"),
        HEAR: other(HEAR, "聴く", "きく", CLOSELY),
    },
)


@pytest.fixture(scope="module")
def library() -> Library:
    return load_library(FIXTURE, Settings(), PAGES)


def entry(library: Library, id: str, unasked: str | None = None) -> WordView:
    view = word_view(library, id, unasked)
    assert view is not None
    return view


def signed_in(folder: Path, history: Sequence[Event]) -> TestClient:
    users = owner_database(folder)
    db = open_database(users)
    account = account_by_email(db, OWNER["email"])
    assert account is not None
    append(db, account, history, NOW)
    client = app_client(users, word_pages=PAGES)
    client.post("/api/session", json=OWNER)
    return client


def steps_of(word: str, steps: Sequence[Shown]) -> list[CardStep | MeetingStep]:
    return [s for s in steps if isinstance(s, CardStep | MeetingStep) and s.item.id == word]


def known_in_kana() -> list[Event]:
    passed = Reviewed(IN_KANA.id, passed=True, method="choice")
    return [
        event(at(-40, 8), Introduced(KNOW, "new")),
        *(event(at(d, 9), passed) for d in WELL_KNOWN),
    ]


def test_an_entry_says_how_texts_write_the_word_and_what_tells_a_spelling_apart(
    library: Library,
) -> None:
    know, hear = entry(library, KNOW), entry(library, HEAR)
    assert (know.usual, know.written[0].spelling) == ("わかる", "わかる")
    assert hear.usual == "聞く"
    told = {w.spelling: (w.means, w.apart) for w in hear.written}
    assert told["聴く"] == (CLOSELY.means, CLOSELY.apart)
    assert told["聞く"] == (None, None)


def test_an_entry_keeps_back_a_spelling_the_learner_is_yet_to_be_asked_in(
    library: Library,
) -> None:
    whole, kept = entry(library, KNOW), entry(library, KNOW, unasked="分かる")
    assert whole.page is not None and kept.page is not None
    # A kanji is explained by another word than the one it is met in here.
    assert [k.seen_in and k.seen_in.word for k in whole.page.kanji] == ["半分"]
    assert "分かる" in [w.spelling for w in whole.written]
    assert "分かる" not in [w.spelling for w in kept.written]
    assert kept.page.kanji == []


def test_a_tap_tells_the_words_spelling_where_a_form_covers_the_same_text(
    library: Library,
) -> None:
    enjoyably, start = "0dae7856e3b4bbd5", 7
    reading = values(EMPTY, library.pack, {}, TOKYO, NOW, "reading")
    view = passage_view(library, enjoyably, Viewer(EMPTY, reading, TOKYO), None)
    assert view is not None
    assert [span.spelling for span in view.spans if span.start == start] == ["楽しい"]


def test_a_new_word_is_met_and_asked_in_the_kanji_it_begins_with(tmp_path: Path) -> None:
    chosen = event(at(0, 9), Chosen(KNOW, "p"))
    met, asked = steps_of(KNOW, session(signed_in(tmp_path, [chosen]), "new"))
    assert isinstance(met, MeetingStep) and met.spelling == "分かる"
    assert isinstance(asked, CardStep) and asked.card == IN_KANJI.id
    assert [pick.asks for pick in asked.picks] == ["reading", "meaning"]


def test_a_well_known_words_other_spelling_is_asked_with_no_page_before_it(
    tmp_path: Path,
) -> None:
    [asked] = steps_of(KNOW, session(signed_in(tmp_path, known_in_kana()), "new"))
    assert isinstance(asked, CardStep)
    assert (asked.rung, asked.spelling) == ("spelling", "分かる")
    assert [pick.asks for pick in asked.picks] == ["reading"]


def test_a_spelling_missed_in_a_text_is_practice_and_takes_no_new_words_place(
    tmp_path: Path,
) -> None:
    missed = event(at(1, 8), Missed(KNOW, "p", "分かる", "", "分かる"))
    client = signed_in(tmp_path, [*known_in_kana(), missed])
    review = next_step(client, "reviews")
    assert isinstance(review, CardStep) and review.spelling == "分かる"
    met = [s for s in session(client, "new") if not isinstance(s, CardStep)]
    assert len(met) == Settings().new_budget


def test_a_word_learned_in_kana_is_listed_in_kana_until_its_kanji_is_learned(
    tmp_path: Path,
) -> None:
    def row(folder: Path, history: Sequence[Event]) -> str:
        folder.mkdir()
        client = signed_in(folder, history)
        return client.get(f"/api/dictionary/items/{KNOW}").json()["row"]["written"]

    assert row(tmp_path / "new", []) == "分かる"
    assert row(tmp_path / "kana", known_in_kana()) == "わかる"
