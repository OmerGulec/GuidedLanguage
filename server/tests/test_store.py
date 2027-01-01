import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from core.candidates import candidates, offered_item, ranking
from core.pack import Column, GrammarItem, Line, Occurrence, Passage, Source, Text, Word
from core.settings import Settings
from core.state import EMPTY
from store.pack import (
    read_eligible,
    read_pack,
    write_pack,
)
from store.texts import (
    Name,
    Page,
    Ruby,
    open_texts,
    read_line_translations,
    read_names,
    read_page,
    read_page_ruby,
    read_roles,
    read_ruby,
    read_senses,
    read_text,
    read_translation,
    read_word,
    write_texts,
)
from tests.packs import FIXTURE


def test_read_pack_merges_sound_spellings_and_keeps_kanji_spellings(tmp_path: Path) -> None:
    path = tmp_path / "pack.sqlite"
    source = Source("tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/{position}")
    word = Word("w:1", ("分かる",), ("わかる",), ("to understand",), common=True, role="action")
    passages = [
        Passage("a", "tatoeba", 1, "わかった。ワカッタ。分かった。"),
        Passage("b", "tatoeba", 2, "。"),
    ]
    occurrences = [
        Occurrence("a", "w:1", "わかる", True, 0, 3, 1),
        Occurrence("a", "w:1", "ワカル", True, 4, 7, 1),
        Occurrence("a", "w:1", "分かる", False, 8, 11, 1),
    ]
    write_pack(path, {}, [source], [word], [], passages, occurrences)

    pack = read_pack(path)
    pairs = zip(pack.appearance_passages.tolist(), pack.appearance_columns.tolist(), strict=True)
    present: set[tuple[str, Column]] = {(pack.passages[p], pack.columns[c]) for p, c in pairs}

    assert pack.passages == ("a", "b")
    assert present == {("a", Column("w:1", None)), ("a", Column("w:1", "分かる"))}


def test_the_grammar_graph_survives_and_each_passage_keeps_its_highest_probability(
    tmp_path: Path,
) -> None:
    path = tmp_path / "pack.sqlite"
    source = Source("tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/{position}")
    uses = [
        GrammarItem("wa.topic", "use", ("sentence-shape",), nuance=False),
        GrammarItem("ne", "use", (), nuance=True),
    ]
    occurrences = [
        Occurrence("a", "wa.topic", "は", True, 1, 2, 0.5),
        Occurrence("a", "wa.topic", "は", True, 4, 5, 1.0),
    ]
    write_pack(path, {}, [source], [], uses, [Passage("a", "tatoeba", 1, "猫は犬は")], occurrences)

    pack = read_pack(path)
    assert pack.grammar == {item.id: item for item in uses}
    assert pack.appearance_probabilities.tolist() == [1.0]


def test_a_passages_words_count_each_place_once_whatever_its_uses(tmp_path: Path) -> None:
    path = tmp_path / "pack.sqlite"
    source = Source("tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/{position}")
    uses = [
        GrammarItem("wa.topic", "use", (), nuance=False),
        GrammarItem("wa.contrast", "use", (), nuance=False),
    ]
    word = Word("w:1", ("猫",), ("ねこ",), ("cat",), common=True, role="thing")
    passages = [Passage("a", "tatoeba", 1, "猫は猫は"), Passage("b", "tatoeba", 2, "。")]
    occurrences = [
        Occurrence("a", "w:1", "猫", False, 0, 1, 1),
        Occurrence("a", "wa.topic", "は", True, 1, 2, 0.5),
        Occurrence("a", "wa.contrast", "は", True, 1, 2, 0.5),
        Occurrence("a", "w:1", "猫", False, 2, 3, 1),
        Occurrence("a", "wa.topic", "は", True, 3, 4, 0.5),
        Occurrence("a", "wa.contrast", "は", True, 3, 4, 0.5),
    ]
    write_pack(path, {}, [source], [word], uses, passages, occurrences)

    pack = read_pack(path)
    assert pack.passage_words.tolist() == [4, 0]
    assert pack.passage_index == {"a": 0, "b": 1}


def test_texts_for_the_learner_come_back_as_written(tmp_path: Path) -> None:
    path = tmp_path / "pack.sqlite"
    source = Source("tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/{position}")
    word = Word("w:1", ("飲む",), ("のむ",), ("to drink",), common=True, role="action")
    page = Page("teiru", "form", "ている", "ている", "V-ている", "te", "key", "body", ("a",))
    lines = (Line("a", "AA"), Line("b", "AB"), Line("a", "AA"))
    chat = Text("rpc-1", "tatoeba", 7, lines, date(2022, 8, 6), "mixed")
    undated = Text("mpc-A1", "tatoeba", 8, (Line("b", "こまつな"),), None, None)
    passages = [Passage("a", "tatoeba", 1, "飲む。"), Passage("b", "tatoeba", 1, "うん")]
    drinking = Occurrence("a", "w:1", "飲む", False, 0, 2, 1)
    write_pack(path, {}, [source], [word], [], passages, [drinking], [chat, undated])
    drink = Ruby(0, 1, "の", Column("w:1", "飲む"))
    name = Ruby(0, 2, "たなか", None)
    write_texts(
        path,
        {"a": "I drink."},
        {"w:1": [["to drink", "to swallow"], ["to smoke"]]},
        [page],
        {"a": [drink]},
        {"田中さん": [name]},
        {("rpc-1", 0): "Drink.", ("rpc-1", 2): "I'm drinking."},
        {"b": [Name(0, 2, "うん")]},
    )

    db = open_texts(path)
    assert read_word(db, "w:1") == word
    assert read_roles(db, "a") == {"w:1": "action"}
    assert read_roles(db, "b") == {}
    assert read_translation(db, "a") == "I drink."
    assert read_translation(db, "b") is None
    assert read_senses(db, "w:1") == (("to drink", "to swallow"), ("to smoke",))
    assert read_page(db, "teiru") == page
    assert read_page(db, "teiru.ongoing") is None
    assert read_ruby(db, "a") == [drink]
    assert read_page_ruby(db, "田中さん") == [name]
    assert read_page_ruby(db, "田中") == []
    assert read_names(db, "b") == [Name(0, 2, "うん")]
    assert read_names(db, "a") == []
    assert read_text(db, "rpc-1") == chat
    assert read_text(db, "mpc-A1") == undated
    assert read_text(db, "rpc-2") is None
    assert read_line_translations(db, "rpc-1") == ["Drink.", None, "I'm drinking."]


def test_a_text_may_be_offered_once_every_line_has_english_and_its_source_allows_it(
    tmp_path: Path,
) -> None:
    path = tmp_path / "pack.sqlite"
    shown = Source("s", "S", "CC BY 4.0", "full", "https://example.org")
    hidden = Source("h", "H", "none", "analysis", "https://example.org")
    lines = (Line("a", "A"), Line("a", "B"))
    texts = [Text(f"s-{n}", "s", n, lines, None, None) for n in range(2)]
    texts.append(Text("h-1", "h", 1, lines, None, None))
    write_pack(path, {}, [shown, hidden], [], [], [Passage("a", "s", 1, "うん")], [], texts)
    english = {("s-0", 0): "Yes.", ("s-1", 0): "Yes.", ("s-1", 1): "Yes."}
    english |= {("h-1", 0): "Yes.", ("h-1", 1): "Yes."}
    write_texts(path, {}, {}, [], {}, {}, english, {})

    pack = read_pack(path)

    assert dict(zip(pack.texts, pack.text_offered.tolist(), strict=True)) == {
        "h-1": False,
        "s-0": False,
        "s-1": True,
    }


def test_a_word_is_said_where_the_english_uses_one_of_its_meanings_in_any_ending(
    tmp_path: Path,
) -> None:
    path = tmp_path / "pack.sqlite"
    source = Source("tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/{position}")
    sea = Word("w:1", ("海",), ("うみ",), ("sea", "ocean"), common=True, role="thing")
    study = Word("w:2", ("勉強",), ("べんきょう",), ("study",), common=True, role="action")
    english = {
        "swam": "We swam in the seas.",
        "pus": "Pus came out of the wound.",
        "studies": "She studies every day.",
    }
    passages = [Passage(id, "tatoeba", n, "うみ。") for n, id in enumerate([*english, "bare"])]
    occurrences = [Occurrence(p.id, "w:1", "うみ", True, 0, 2, 1) for p in passages]
    occurrences.append(Occurrence("studies", "w:2", "勉強", False, 0, 2, 1))
    write_pack(path, {}, [source], [sea, study], [], passages, occurrences)
    write_texts(path, english, {}, [], {}, {}, {}, {})

    pack = read_pack(path)
    passages_of: list[int] = pack.appearance_passages.tolist()
    columns_of: list[int] = pack.appearance_columns.tolist()
    told: list[bool] = pack.appearance_said.tolist()
    said = {
        (pack.passages[p], pack.columns[c].item)
        for p, c, yes in zip(passages_of, columns_of, told, strict=True)
        if yes
    }

    assert said == {("swam", "w:1"), ("studies", "w:2"), ("bare", "w:1")}


def test_the_words_the_dictionary_lacks_are_named_and_never_offered() -> None:
    pack, eligible = read_pack(FIXTURE), read_eligible(FIXTURE)
    with closing(sqlite3.connect(FIXTURE)) as db:
        glosses = dict(db.execute("SELECT id, glosses FROM words").fetchall())
    shown = {column.item for column in pack.columns}

    ranked = ranking(pack, Settings(), eligible)
    offered = {offered_item(offer, ranked) for offer in candidates(EMPTY, ranked, "reader")}
    assert pack.unlisted and pack.unlisted <= shown
    assert all(glosses[word] == "[]" for word in pack.unlisted)
    assert not pack.unlisted & offered
