from collections.abc import Mapping
from dataclasses import replace
from datetime import timedelta
from typing import Literal

import pytest

from core.cards import Card
from core.events import Event, Marked, Modality, Reviewed
from core.pack import Column, Pack, in_latin_letters
from core.settings import Readings, Settings
from core.state import Mark, derive, starting
from core.unknowns import unknowns
from core.values import values
from tests.history import TOKYO, at, event
from tests.packs import pack_of

WAKARU, KOTO, IRU = "w:1606560", "w:1313580", "w:1577980"
IN_KANA, IN_KANJI = Column(WAKARU, None), Column(WAKARU, "分かる")
RARELY = Column(WAKARU, "解る")
NONE_PRINTED = replace(TOKYO, readings="off")
RECOGNIZE_IN_KANA = Card((WAKARU,), None, "recognize")
RECOGNIZE_IN_KANJI = Card((WAKARU,), "分かる", "recognize")
READ_IN_KANJI = Card((WAKARU,), "分かる", "spelling")
LISTEN = Card((WAKARU,), None, "listen")
TAUGHT: Mapping[str, str | None] = {WAKARU: None}


def passed(card: Card, day: int = 1) -> Event:
    return event(at(day, 9), Reviewed(card.id, passed=True, method="self"))


def marked(item: str, status: Literal["known", "ignored"]) -> Event:
    return event(at(1, 9), Marked(item, status, "hand"))


def unknown_counts(
    events: list[Event],
    pack: Pack,
    modality: Modality,
    settings: Settings = TOKYO,
    spellings: Mapping[str, str | None] = TAUGHT,
) -> list[float]:
    state = derive(events, settings)
    held = values(state, pack, spellings, settings, at(2, 9), modality)
    return unknowns(held.counted, pack).tolist()


def test_a_kana_card_does_not_teach_the_kanji_spelling_but_the_reverse_holds() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,))

    def unaided(card: Card) -> list[float]:
        return unknown_counts([passed(card)], pack, "reading", NONE_PRINTED)

    assert unaided(RECOGNIZE_IN_KANA) == [0.0, 1.0]
    assert unaided(RECOGNIZE_IN_KANJI) == [0.0, 0.0]


def test_a_known_word_counts_in_every_spelling_whose_reading_is_printed() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,), (RARELY,))

    def counts(events: list[Event], readings: Readings) -> list[float]:
        return unknown_counts(events, pack, "reading", replace(TOKYO, readings=readings))

    known = [passed(RECOGNIZE_IN_KANA)]
    assert counts(known, "unknown") == counts(known, "kanji") == [0.0, 0.0, 0.0]
    assert counts(known, "off") == [0.0, 1.0, 1.0]
    assert counts([passed(RECOGNIZE_IN_KANJI)], "off") == [0.0, 0.0, 1.0]
    # Nobody who doesn't know the word is helped by its reading.
    assert counts([], "kanji") == [1.0, 1.0, 1.0]


def test_a_spelling_read_without_help_counts_by_its_own_card_while_that_fades() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,))
    long_ago = [passed(READ_IN_KANJI), *(passed(RECOGNIZE_IN_KANA, day) for day in (50, 51, 60))]

    def held(readings: Readings) -> tuple[float, float]:
        settings = replace(TOKYO, readings=readings)
        state = derive(long_ago, settings)
        found = values(state, pack, TAUGHT, settings, at(61, 9), "reading")
        return float(found.counted[1]), float(found.unaided[1])

    counted, unaided = held("unknown")
    assert 0.0 < counted == unaided < TOKYO.retention
    assert held("kanji") == (1.0, unaided)


def test_reading_a_word_in_one_more_spelling_does_not_hold_up_the_word() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,))
    failed = event(at(1, 10), Reviewed(RECOGNIZE_IN_KANA.id, passed=False, method="self"))
    history = [passed(RECOGNIZE_IN_KANA), passed(READ_IN_KANJI), failed]
    assert unknown_counts(history, pack, "reading") == [1.0, 0.0]


def test_a_mark_is_about_the_spelling_the_word_is_taught_in() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,), (RARELY,))
    marks = [marked(WAKARU, "known")]
    in_kanji = {WAKARU: "分かる"}

    assert unknown_counts(marks, pack, "reading", NONE_PRINTED) == [0.0, 1.0, 1.0]
    assert unknown_counts(marks, pack, "reading", NONE_PRINTED, in_kanji) == [0.0, 0.0, 1.0]
    assert unknown_counts(marks, pack, "reading", TOKYO, in_kanji) == [0.0, 0.0, 0.0]


def test_words_in_latin_letters_count_as_known() -> None:
    youtube, tee_shirt = Column("u:YouTube", "YouTube"), Column("w:1000160", "ティーシャツ")
    pack = replace(pack_of((youtube, tee_shirt)), latin=frozenset({youtube}))
    assert unknown_counts([], pack, "reading") == unknown_counts([], pack, "listening") == [1.0]


def wide(letters: str) -> str:
    """As JMdict writes Latin letters."""
    return "".join(chr(ord(letter) - ord("!") + ord("\uff01")) for letter in letters)


@pytest.mark.parametrize(
    ("spelling", "latin"),
    [("YouTube", True), (wide("PC"), True), (wide("A4"), True), (f"{wide('T')}シャツ", False)],
)
def test_a_word_in_latin_letters_has_no_other_letters(spelling: str, latin: bool) -> None:
    assert in_latin_letters(spelling) == latin


def test_listening_counts_only_listening_cards_which_also_link_sound_and_meaning() -> None:
    pack = pack_of((IN_KANA,), (IN_KANJI,))
    assert unknown_counts([passed(RECOGNIZE_IN_KANJI)], pack, "listening") == [1.0, 1.0]
    assert unknown_counts([passed(LISTEN)], pack, "listening") == [0.0, 0.0]
    assert unknown_counts([passed(LISTEN)], pack, "reading", NONE_PRINTED) == [0.0, 1.0]


def test_marked_known_covers_reading_and_ignored_covers_everything() -> None:
    pack = pack_of((IN_KANA, Column(KOTO, None), Column(IRU, None)))
    marks = [marked(WAKARU, "known"), marked(KOTO, "ignored")]
    assert unknown_counts(marks, pack, "reading") == [1.0]
    assert unknown_counts(marks, pack, "listening") == [2.0]


def test_card_ids_round_trip_even_when_an_item_id_contains_a_slash() -> None:
    for card in (
        RECOGNIZE_IN_KANJI,
        Card(("u:猫/ねこ",), None, "listen"),
        Card(("w:1", "w:2"), None, "contrast"),
    ):
        assert Card.parse(card.id) == card
    assert RECOGNIZE_IN_KANJI.id == "w:1606560@分かる/recognize"


def test_a_marked_items_first_rung_continues_from_its_starting_memory() -> None:
    history = [marked(WAKARU, "known"), passed(RECOGNIZE_IN_KANA, day=10), passed(LISTEN, day=10)]
    cards = derive(history, TOKYO).cards

    first = cards[RECOGNIZE_IN_KANA.id]
    assert first.graduated and first.memory.stability > TOKYO.marked_stability_days

    later = cards[LISTEN.id]
    assert not later.graduated and later.memory.stability < TOKYO.marked_stability_days


def test_starting_memories_fall_due_spread_over_the_set_period() -> None:
    mark = Mark("known", at(1, 9), "import")
    shortest = timedelta(days=TOKYO.marked_stability_days)
    longest = shortest + timedelta(days=TOKYO.marked_spread_days)

    dues = [starting(f"w:{n}", mark, TOKYO).memory.due - mark.at for n in range(200)]

    assert all(shortest <= due < longest for due in dues)
    assert len(set(dues)) > 150
    assert dues == [starting(f"w:{n}", mark, TOKYO).memory.due - mark.at for n in range(200)]


def test_grammar_is_understood_by_ear_and_eye_through_its_sentence_card_and_nuance_always() -> None:
    topic, ne = "wa.topic", "ne"
    pack = pack_of((Column(topic, None), Column(ne, None)), grammar={topic, ne}, nuance={ne})
    for modality in ("reading", "listening"):
        assert unknown_counts([], pack, modality) == [1.0]
        assert unknown_counts([passed(Card((topic,), None, "recognize"))], pack, modality) == [1.0]
        assert unknown_counts([passed(Card((topic,), None, "sentence"))], pack, modality) == [0.0]
        assert unknown_counts([marked(topic, "known")], pack, modality) == [0.0]
