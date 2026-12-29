import json
from datetime import UTC, date, datetime
from pathlib import Path

from core.cards import LADDERS, Card, LadderKind
from core.events import Event, Introduced, Reviewed
from core.pack import Word
from core.settings import Settings
from core.state import derive
from integrations.renshuu import (
    GRAMMAR_MAP,
    ORIGIN,
    RenshuuGrammar,
    RenshuuWord,
    add_history,
    mend,
    read_grammar_map,
    replay,
    replay_dump,
    replay_grammar,
)
from pipeline.lessons import read_lessons
from store.accounts import create_account
from store.database import open_database
from store.events import append, history
from store.paths import GRAMMAR

AU = Word("w:1198180", ("会う", "逢う"), ("あう",), ("to meet",), common=True, role="action")
STUDY = Word("w:1403020", ("勉強",), ("べんきょう",), ("study",), common=True, role="thing")
KNOWN = {w.id: w for w in (AU, STUDY)}
# を as the direct object, which the grammar map sends to its sentence card.
OBJECT_POINT = 421
NOW = datetime(2026, 12, 13, 9, tzinfo=UTC)


def word_term(
    vectors: dict[str, list[tuple[str, str]]],
    entry: str | None = "1198180",
    spelling: str = "会う",
    reading: str = "あう",
) -> dict[str, object]:
    """A word as Renshuu's API lists it."""
    history = {
        name: {"name": name, "study_history": [{"date": d, "correct": c} for d, c in answers]}
        for name, answers in vectors.items()
    }
    return {
        "edict_ent": entry,
        "kanji_full": spelling,
        "hiragana_full": reading,
        "user_data": {"introduced_date": "2025/01/01", "study_vectors": history},
    }


def renshuu_word(
    vectors: dict[str, list[tuple[str, str]]],
    entry: str | None = "1198180",
    spelling: str = "会う",
    reading: str = "あう",
) -> RenshuuWord:
    term = word_term(vectors, entry, spelling, reading)
    return RenshuuWord.model_validate_json(json.dumps(term))


def reviews(*words: RenshuuWord) -> list[tuple[str, bool, datetime]]:
    return [
        (e.payload.card, e.payload.passed, e.at)
        for e in replay(words, KNOWN).events
        if isinstance(e.payload, Reviewed)
    ]


def test_a_day_with_any_wrong_answer_is_one_failed_review() -> None:
    word = renshuu_word(
        {"Kanji > Kana": [("2025/01/02", "yes")], "Kanji > Meaning": [("2025/01/02", "no")]}
    )
    recognize = Card((AU.id,), "会う", "recognize").id
    assert reviews(word) == [(recognize, False, datetime(2025, 1, 2, 12, tzinfo=UTC))]


def test_each_vector_feeds_its_card_and_writing_is_left_out() -> None:
    day = [("2025/01/02", "yes")]
    names = ("Kana > Meaning", "Listening", "Meaning > Kana", "Kana > Kanji", "Writing")
    cards = {card for card, _, _ in reviews(renshuu_word(dict.fromkeys(names, day)))}
    assert cards == {Card((AU.id,), None, rung).id for rung in ("recognize", "listen", "cloze")}


def test_importing_again_adds_nothing() -> None:
    word = renshuu_word({"Kanji > Kana": [("2025/01/02", "yes"), ("2025/01/05", "yes")]})
    first, second = replay([word], KNOWN).events, replay([word], KNOWN).events
    assert [e.id for e in first] == [e.id for e in second]
    assert derive(first + second, Settings()) == derive(first, Settings())


def test_the_spelling_renshuu_showed_is_kept_if_the_dictionary_has_it() -> None:
    day = {"Kanji > Kana": [("2025/01/02", "yes")]}
    shown, unlisted = renshuu_word(day, spelling="逢う"), renshuu_word(day, spelling="遇う")
    assert reviews(shown)[0][0] == Card((AU.id,), "逢う", "recognize").id
    assert reviews(unlisted)[0][0] == Card((AU.id,), "会う", "recognize").id


def test_a_word_renshuu_shows_in_kana_is_asked_in_kana() -> None:
    day = {"Kanji > Meaning": [("2025/01/02", "yes")]}
    in_kana, unwritten = renshuu_word(day, spelling="あう"), renshuu_word(day, spelling="")
    kana_card = Card((AU.id,), None, "recognize").id
    assert reviews(in_kana)[0][0] == reviews(unwritten)[0][0] == kana_card


def test_suru_verbs_without_an_entry_go_to_their_noun_and_unknown_entries_are_reported() -> None:
    day = {"Kanji > Kana": [("2025/01/02", "yes")]}
    suru = renshuu_word(day, entry=None, spelling="勉強する", reading="べんきょうする")
    missing = renshuu_word(day, entry="9999999", spelling="猫", reading="ねこ")
    imported = replay([suru, missing], KNOWN)
    introduced = [e.payload.item for e in imported.events if isinstance(e.payload, Introduced)]
    assert introduced == [STUDY.id]
    assert imported.unmatched == ["猫"]


def test_the_replayed_history_ends_on_the_last_answer() -> None:
    answers = [("2025/01/02", "yes"), ("2025/01/03", "yes"), ("2025/03/01", "yes")]
    state = derive(replay([renshuu_word({"Kanji > Kana": answers})], KNOWN).events, Settings())
    card = state.cards[Card((AU.id,), "会う", "recognize").id]
    assert card.graduated
    assert card.memory.last_review == datetime(2025, 3, 1, 12, tzinfo=UTC)


def point_term(term: int, answers: list[tuple[str, str]], introduced: str) -> dict[str, object]:
    """A grammar point as Renshuu's API lists it."""
    history = [{"date": d, "correct": c} for d, c in answers]
    vectors = {"Main": {"name": "Main", "study_history": history}}
    progress = {"introduced_date": introduced, "study_vectors": vectors}
    return {"id": term, "title_japanese": f"point {term}", "user_data": progress}


def renshuu_point(term: int, answers: list[tuple[str, str]], introduced: str) -> RenshuuGrammar:
    return RenshuuGrammar.model_validate_json(json.dumps(point_term(term, answers, introduced)))


def test_grammar_points_that_share_a_card_make_one_review_a_day_and_systems_are_introduced() -> (
    None
):
    exercised = {1: ("ka.question/sentence",), 2: ("ka.question/sentence", "adjective-classes")}
    points = [
        renshuu_point(1, [("2025/01/02", "yes")], "2025/01/01"),
        renshuu_point(2, [("2025/01/02", "no"), ("2025/01/03", "yes")], "2024/12/30"),
        renshuu_point(3, [("2025/01/02", "yes")], "2025/01/01"),
    ]
    imported = replay_grammar(points, exercised)
    reviews = [
        (e.payload.card, e.payload.passed)
        for e in imported.events
        if isinstance(e.payload, Reviewed)
    ]
    introduced = {
        e.payload.item: e.at.date() for e in imported.events if isinstance(e.payload, Introduced)
    }
    assert reviews == [("ka.question/sentence", False), ("ka.question/sentence", True)]
    assert introduced == {
        "ka.question": date(2024, 12, 30),
        "adjective-classes": date(2024, 12, 30),
    }
    assert imported.unmatched == ["point 3"]


def test_the_grammar_map_names_items_and_rungs_of_their_ladders() -> None:
    lessons = read_lessons(GRAMMAR)
    ladders: dict[str, LadderKind] = {"use": "grammar", "formation": "formation"}
    for targets in read_grammar_map(GRAMMAR_MAP).values():
        for target in targets:
            card = Card.parse(target) if "/" in target else None
            lesson = lessons[card.items[0] if card else target]
            if card is None:
                assert lesson.header.kind == "system", target
            else:
                rungs = [rung.name for rung in LADDERS[ladders[lesson.header.kind]]]
                assert card.rung in rungs, target


def test_the_saved_words_and_grammar_go_into_the_account_named_once(tmp_path: Path) -> None:
    dump = tmp_path / "renshuu"
    dump.mkdir()
    word = word_term({"Kanji > Kana": [("2025/01/02", "yes")]})
    point = point_term(OBJECT_POINT, [("2025/01/02", "yes")], "2025/01/01")
    for name, term in (("vocab-1.json", word), ("grammar-1.json", point)):
        page = {"contents": {"total_pg": 1, "terms": [term]}}
        (dump / name).write_text(json.dumps(page, ensure_ascii=False), encoding="utf-8")
    db = open_database(tmp_path / "users.sqlite")
    other = create_account(db, "other@example.com", "password", NOW)
    owner = create_account(db, "owner@example.com", "password", NOW)
    assert owner is not None and other is not None

    events = replay_dump(dump, KNOWN.values())
    first = add_history(db, "owner@example.com", events, NOW)
    again = add_history(db, "owner@example.com", events, NOW)

    assert (first, again) == (len(events), 0)
    assert add_history(db, "nobody@example.com", events, NOW) is None
    added = [event.payload for _, event in history(db, owner)]
    cards = {payload.card for payload in added if isinstance(payload, Reviewed)}
    assert cards == {Card((AU.id,), "会う", "recognize").id, "o.object/sentence"}
    assert history(db, other) == []


def test_mending_moves_answers_to_kana_and_loses_no_event_and_no_miss(tmp_path: Path) -> None:
    in_kana, in_kanji = (Card((AU.id,), s, "recognize").id for s in (None, "会う"))

    def imported(card: str, day: int, passed: bool) -> Event:
        at = datetime(2025, 1, day, 12, tzinfo=UTC)
        id = f"{ORIGIN}/{card}/2025/01/{day:02}"
        return Event(id, at, ORIGIN, Reviewed(card, passed, "import"))

    # Renshuu's page no longer holds the first day; on the last both ways were asked.
    days = [("2025/01/09", "yes"), ("2025/01/20", "no")]
    vectors = {"Kanji > Meaning": days, "Kana > Meaning": [("2025/01/20", "yes")]}
    page = {"terms": [word_term(vectors, spelling="あう")], "total_pg": 1}
    dump = tmp_path / "renshuu"
    dump.mkdir()
    (dump / "vocab-1.json").write_text(json.dumps({"contents": page}), encoding="utf-8")
    held = [
        imported(in_kanji, 2, False),
        imported(in_kanji, 9, True),
        imported(in_kanji, 20, False),
    ]
    held.append(imported(in_kana, 20, True))
    answered_here = Event("here", NOW, "phone", Reviewed(in_kanji, True, "self"))

    users = tmp_path / "users.sqlite"
    db = open_database(users)
    account = create_account(db, "owner@example.com", "password", NOW)
    assert account is not None
    append(db, account, [*held, answered_here], NOW)

    mend(users, "owner@example.com", dump, KNOWN.values(), NOW)
    after = [event for _, event in history(db, account)]
    assert {event.id for event in (*held, answered_here)} < {event.id for event in after}
    cards = derive(after, Settings()).cards
    truth = [imported(in_kana, day, passed) for day, passed in ((2, False), (9, True), (20, False))]
    assert cards[in_kana] == derive(truth, Settings()).cards[in_kana]
    assert cards[in_kanji] == derive([answered_here], Settings()).cards[in_kanji]

    [copy] = tmp_path.glob("users-before-mending-*.sqlite")
    assert len(history(open_database(copy), account)) == len(held) + 1
    mend(users, "owner@example.com", dump, KNOWN.values(), NOW.replace(hour=10))
    assert [event for _, event in history(db, account)] == after
