from pathlib import Path

import pytest

from pipeline import translating
from pipeline.chats import MULTI_PARTY, REAL_PERSONA
from pipeline.novels import NOVELS
from pipeline.scripts import Script, Utterance
from pipeline.translating import (
    Correction,
    batches,
    corrected,
    kept_text,
    problems,
    read_corrections,
    read_english,
)

FAMILY = Script(
    "mpc-B1",
    MULTI_PARTY,
    1,
    (
        Utterance("えのき", "@てばさき 寒いね"),
        Utterance("てばさき", "えのきさんは"),
        Utterance("えのき", "寒い"),
    ),
    None,
    "えのき and てばさき are family.",
    frozenset({"えのき", "てばさき"}),
)
SCENE = Script(
    "vn-09-1",
    NOVELS,
    1,
    (
        Utterance("ルミネ", "アーベンお兄さま！"),
        Utterance("", "ルミネは走った。"),
        Utterance("アーベン", "ルミネか。王都へ行こう。ルミネも来い"),
    ),
    None,
    "A scene.",
    frozenset({"ルミネ", "アーベン"}),
    fiction=True,
)
GOOD = (
    "## mpc-B1\n"
    "0\tえのき\t@てばさき Cold, isn't it?\n"
    "1\tてばさき\tHow about you, えのきさん?\n"
    "2\tえのき\tI'm cold.\n"
)


def found(english: str) -> list[str]:
    return problems([FAMILY], read_english(english))


def test_english_that_follows_its_chat_has_no_problems() -> None:
    assert found(GOOD) == []


def test_a_line_left_out_is_seen_even_when_another_is_split_to_make_up_the_count() -> None:
    slipped = "## mpc-B1\n0\tえのき\t@てばさき Cold,\n1\tえのき\tisn't it?\n2\tえのき\tI'm cold.\n"
    assert found(slipped) == ["mpc-B1 1: out of step or empty"]


def test_a_username_is_kept_as_written_and_its_short_form_may_be() -> None:
    assert len(found(GOOD.replace("@てばさき", "@Tebasaki"))) == 1
    assert len(found(GOOD.replace("えのきさん", "Enoki-san"))) == 1
    assert found(GOOD.replace("I'm cold.", "I'm cold, てばさん.")) == []


def test_a_username_the_source_does_not_list_is_kept_as_its_line_writes_it() -> None:
    strangers = Script(
        "rpc-1",
        REAL_PERSONA,
        1,
        (Utterance("A", "<CA>さんは猫派ですか？"), Utterance("B", "はい、メープルさんは？")),
        None,
        "Two strangers.",
    )
    good = "## rpc-1\n0\tA\tAre you a cat person, <CA>さん?\n1\tB\tYes, and you, メープルさん?\n"

    def said(english: str) -> list[str]:
        return problems([strangers], read_english(english))

    assert said(good) == []
    assert len(said(good.replace("メープルさん", "メイプルさん"))) == 1
    assert len(said(good.replace("メープルさん", "Mapleさん"))) == 1
    assert len(said(good.replace("<CA>さん", "<CA>さんは"))) == 1


def test_a_san_set_apart_from_its_username_is_kept_only_where_the_line_has_it() -> None:
    names = frozenset({"くじら", "りんご"})
    chat = Script(
        "mpc-B2", MULTI_PARTY, 2, (Utterance("くじら", "@りんご さんは？"),), None, "", names
    )

    def said(english: str) -> list[str]:
        return problems([chat], read_english(f"## mpc-B2\n0\tくじら\t{english}\n"))

    assert said("How about you, @りんご さん?") == []
    assert said("How about you, @りんご, みかん さん?") != []


def test_japanese_that_is_no_username_is_a_problem() -> None:
    assert len(found(GOOD.replace("I'm cold.", "寒い."))) == 1


def test_fiction_keeps_every_name_as_its_line_writes_it() -> None:
    good = (
        "## vn-09-1\n0\tルミネ\tBrother アーベン!\n1\t-\tルミネ ran.\n"
        "2\tアーベン\tルミネ? Let's go to 王都. You come too.\n"
    )

    def scene(english: str) -> list[str]:
        return problems([SCENE], read_english(english))

    assert scene(good) == []
    assert len(scene(good.replace("王都", "玉都"))) == 1
    assert len(scene(good.replace("2\tアーベン", "2\t-"))) == 1


def test_a_name_that_runs_through_a_scene_and_never_through_its_english_is_seen() -> None:
    lines = tuple(Utterance("", "ルミネだ。") for _ in range(3))
    scene = Script("vn-09-2", NOVELS, 2, lines, None, "", frozenset({"ルミネ"}), fiction=True)
    english = "## vn-09-2\n" + "".join(f"{n}\t-\tIt's Lumine.\n" for n in range(3))

    assert problems([scene], read_english(english)) == [
        "vn-09-2: ルミネ is in 3 lines and never in the English"
    ]


def test_corrections_replace_lines_and_one_that_spoils_a_username_is_refused() -> None:
    given = {"mpc-B1": {0: "@てばさき Cold.", 1: "And えのきさん?", 2: "Cold."}}
    better = Correction("mpc-B1", 2, "I'm cold.")
    spoiled = Correction("mpc-B1", 0, "@Tebasaki It's cold, isn't it?")
    missing = Correction("mpc-B1", 9, "Hello.")

    english, refused = corrected([FAMILY], given, [better, spoiled, missing])

    assert kept_text([FAMILY], english).splitlines() == [
        "## mpc-B1",
        "0\t@てばさき Cold.",
        "1\tAnd えのきさん?",
        "2\tI'm cold.",
    ]
    assert len(refused) == 2


def test_a_review_cut_short_is_not_taken_for_a_clean_one() -> None:
    finding = "mpc-B1\t2\tmeaning\terror\tI'm cold.\tleft out who"
    assert read_corrections(f"{finding}\nchecked\t3") == [Correction("mpc-B1", 2, "I'm cold.")]
    with pytest.raises(ValueError, match="not finished"):
        read_corrections(finding)


def test_batches_keep_their_order_and_a_long_chat_is_never_cut() -> None:
    chats = [
        Script(f"rpc-{n}", REAL_PERSONA, n, (Utterance("A", "あ" * size),), None, "")
        for n, size in enumerate((40, 50, 30, 200, 10))
    ]
    names = [[chat.name for chat in batch] for batch in batches(chats, 100)]
    assert names == [["rpc-0", "rpc-1"], ["rpc-2"], ["rpc-3"], ["rpc-4"]]


def test_a_cut_made_again_sorts_what_waits_and_leaves_what_is_begun(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def scene(name: str) -> Script:
        lines = (Utterance("", "あ" * 9_000),)
        return Script(f"vn-{name}", NOVELS, 1, lines, None, "", fiction=True)

    def ease(pack: Path) -> dict[str, float]:
        return {"vn-hard": 0.1, "vn-easy": 0.9, "vn-begun": 0.5}

    monkeypatch.setattr(translating, "WORK", tmp_path)
    monkeypatch.setattr(translating, "TRANSLATIONS", tmp_path / "kept")
    monkeypatch.setattr(translating, "read_scripts", lambda: map(scene, ("hard", "begun", "easy")))
    monkeypatch.setattr(translating, "ease", ease)
    (tmp_path / "1001.txt").write_text("=== rpc-1 ===\n", encoding="utf-8")
    (tmp_path / "2001.txt").write_text("=== vn-begun ===\n", encoding="utf-8")
    (tmp_path / "2001.tsv").write_text("", encoding="utf-8")
    (tmp_path / "2002.txt").write_text("=== vn-hard ===\n", encoding="utf-8")

    translating.cut(["vn"])

    first = {p.stem: p.read_text(encoding="utf-8").split()[1] for p in tmp_path.glob("*.txt")}
    assert first == {"1001": "rpc-1", "2001": "vn-begun", "2002": "vn-easy", "2003": "vn-hard"}


def test_the_chosen_are_cut_in_their_order_with_no_batch_for_both_kinds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def text(name: str) -> Script:
        fiction = name.startswith("vn")
        source = NOVELS if fiction else REAL_PERSONA
        return Script(name, source, 1, (Utterance("", "あ" * 6_000),), None, "", fiction=fiction)

    kept = tmp_path / "kept"
    (kept / "chats").mkdir(parents=True)
    (kept / "chats" / "5066.tsv").write_text("## rpc-kept\n0\tHi.\n", encoding="utf-8")
    chosen = tmp_path / "chosen.txt"
    chosen.write_text("rpc-2\nvn-b\nrpc-kept\nvn-begun\nrpc-1\nvn-a\n", encoding="utf-8")
    names = ("rpc-1", "rpc-2", "rpc-3", "rpc-kept", "vn-a", "vn-b", "vn-begun")
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.setattr(translating, "WORK", work)
    monkeypatch.setattr(translating, "TRANSLATIONS", kept)
    monkeypatch.setattr(translating, "CHOSEN", chosen)
    monkeypatch.setattr(translating, "read_scripts", lambda: map(text, names))
    (work / "3001.txt").write_text("=== vn-begun ===\n", encoding="utf-8")
    (work / "3001.tsv").write_text("", encoding="utf-8")
    (work / "3002.txt").write_text("=== vn-a ===\n=== vn-b ===\n", encoding="utf-8")

    translating.cut_chosen()

    first = {p.stem: p.read_text(encoding="utf-8").split()[1] for p in work.glob("*.txt")}
    assert first == {
        "3001": "vn-begun",
        "6001": "vn-b",
        "6002": "vn-a",
        "6003": "rpc-2",
        "6004": "rpc-1",
    }
