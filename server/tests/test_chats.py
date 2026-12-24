import json
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import pytest

from core.pack import Line, Text
from pipeline.build import passage_translations
from pipeline.chats import MULTI_PARTY, read_chats, read_named
from pipeline.scripts import Script, Utterance, addressed, misaligned, read_translations


def dialogue(
    path: Path, id: str | int, *messages: tuple[str, str], timestamps: Sequence[str] = ()
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    utterances: list[dict[str, str | int]] = [
        {"utterance_id": n, "interlocutor_id": speaker, "text": text}
        for n, (speaker, text) in enumerate(messages)
    ]
    for utterance, timestamp in zip(utterances, timestamps, strict=False):
        utterance["timestamp"] = timestamp
    path.write_text(json.dumps({"dialogue_id": id, "utterances": utterances}), encoding="utf-8")


def test_chats_are_named_as_their_translations_name_them(tmp_path: Path) -> None:
    rpc, mpc = tmp_path / "rpc", tmp_path / "mpc"
    dialogue(rpc / "real_persona_chat/dialogues/13996.json", 13996, ("AA", "眠い"), ("AB", "ね"))
    family = mpc / "multi_relational_multi_party_chat_corpus/dialogues/B_family/B10701.json"
    dialogue(family, "B10701", ("うさぎ", "おはよう"))

    chats = list(read_chats(rpc, mpc))

    assert [(c.name, c.number) for c in chats] == [("rpc-13996", 13996), ("mpc-B10701", 10701)]
    assert list(read_named([c.name for c in reversed(chats)], rpc, mpc)) == chats[::-1]


def test_strangers_are_lettered_in_the_order_they_speak_and_nicknames_kept(
    tmp_path: Path,
) -> None:
    rpc, mpc = tmp_path / "rpc", tmp_path / "mpc"
    talk = (("BF", "眠い"), ("AA", "ね"), ("BF", "うん"))
    dialogue(rpc / "real_persona_chat/dialogues/00007.json", 7, *talk)
    family = mpc / "multi_relational_multi_party_chat_corpus/dialogues/B_family/B10701.json"
    dialogue(family, "B10701", ("うさぎ", "おはよう"), ("ねこ", "おはよう"))

    strangers, relatives = read_chats(rpc, mpc)

    assert strangers.utterances == (
        Utterance("A", "眠い"),
        Utterance("B", "ね"),
        Utterance("A", "うん"),
    )
    assert [m.speaker for m in relatives.utterances] == ["うさぎ", "ねこ"]


def test_a_chat_is_dated_by_its_first_message_with_a_time(tmp_path: Path) -> None:
    rpc, mpc = tmp_path / "rpc", tmp_path / "mpc"
    talk = (("AA", "眠い"), ("AB", "ね"))
    dated = ("NaT", "2022-08-06T23:59:48.482000")
    dialogue(rpc / "real_persona_chat/dialogues/00001.json", 1, *talk, timestamps=dated)
    dialogue(rpc / "real_persona_chat/dialogues/00002.json", 2, *talk, timestamps=("NaT", "NaT"))
    family = mpc / "multi_relational_multi_party_chat_corpus/dialogues/B_family/B10701.json"
    dialogue(family, "B10701", ("うさぎ", "おはよう"))

    assert [c.written for c in read_chats(rpc, mpc)] == [date(2022, 8, 6), None, None]


def test_a_chat_whose_messages_skip_a_number_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "real_persona_chat/dialogues/00001.json"
    path.parent.mkdir(parents=True)
    utterances = [{"utterance_id": n, "interlocutor_id": "AA", "text": "あ"} for n in (0, 2)]
    path.write_text(json.dumps({"dialogue_id": 1, "utterances": utterances}), encoding="utf-8")

    with pytest.raises(ValueError):
        list(read_chats(tmp_path, tmp_path / "none"))


def test_translations_are_read_per_chat_and_message(tmp_path: Path) -> None:
    (tmp_path / "001.tsv").write_text(
        "## mpc-B1\n0\tMorning!\n1\tA\tB\n\n## rpc-2\n0\tHi.\n", encoding="utf-8"
    )
    (tmp_path / "002.tsv").write_text("## rpc-3\n0\tYes.\n", encoding="utf-8")

    assert read_translations(tmp_path) == {
        "mpc-B1": {0: "Morning!", 1: "A\tB"},
        "rpc-2": {0: "Hi."},
        "rpc-3": {0: "Yes."},
    }


def test_english_must_be_one_line_per_message() -> None:
    talk = (Utterance("a", "うん"), Utterance("b", "ね"))
    chat = Script("mpc-B1", MULTI_PARTY, 1, talk, None, "")
    chats = {chat.name: chat}

    assert misaligned(chats, {"mpc-B1": {0: "Yeah.", 1: "Right?"}}) == []
    assert len(misaligned(chats, {"mpc-B1": {0: "Yeah."}})) == 1
    assert len(misaligned(chats, {"mpc-B1": {0: "Yeah.", 2: "Right?"}})) == 1
    assert len(misaligned(chats, {"mpc-B9": {0: "Yeah."}})) == 1


def test_a_repeated_sentence_takes_the_first_translation_it_has() -> None:
    texts = [
        Text("rpc-1", "rpc", 1, (Line("hai", "AA"), Line("neko", "AB")), None, None),
        Text("rpc-2", "rpc", 2, (Line("hai", "AA"), Line("inu", "AB")), None, None),
        Text("rpc-3", "rpc", 3, (Line("hai", "AA"),), None, None),
    ]
    english = {
        ("rpc-1", 1): "A cat.",
        ("rpc-2", 0): "Yes.",
        ("rpc-2", 1): "A dog.",
        ("rpc-3", 0): "Yeah.",
    }

    assert passage_translations(texts, english) == {
        "neko": "A cat.",
        "hai": "Yes.",
        "inu": "A dog.",
    }


def test_a_speaker_addressed_by_nickname_is_found_and_a_stray_at_sign_is_not() -> None:
    speakers = {"くま", "くまのみ", "たまご"}

    assert addressed("@たまご 免許取ったんですね", speakers) == [(1, 4)]
    assert addressed("@くまのみ @くま ありがとう", speakers) == [(1, 5), (7, 9)]
    assert addressed("ありがとう\u3000@たまご", speakers) == [(7, 10)]
    assert addressed("@そうです", speakers) == []


def test_a_nickname_run_into_the_next_word_is_left_to_be_read_as_words() -> None:
    assert addressed("@いかがですか", {"いか", "たまご"}) == []
    assert addressed("@たまごどうですか", {"たまご"}) == []
