import json
from pathlib import Path

import pytest

from core.pack import Line, Text
from pipeline.build import passage_translations
from pipeline.chats import MULTI_PARTY, Chat, Message, misaligned, read_chats, read_translations


def dialogue(path: Path, id: str | int, *messages: tuple[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    utterances = [
        {"utterance_id": n, "interlocutor_id": speaker, "text": text}
        for n, (speaker, text) in enumerate(messages)
    ]
    path.write_text(json.dumps({"dialogue_id": id, "utterances": utterances}), encoding="utf-8")


def test_chats_are_named_as_their_translations_name_them(tmp_path: Path) -> None:
    rpc, mpc = tmp_path / "rpc", tmp_path / "mpc"
    dialogue(rpc / "real_persona_chat/dialogues/13996.json", 13996, ("AA", "眠い"), ("AB", "ね"))
    family = mpc / "multi_relational_multi_party_chat_corpus/dialogues/B_family/B10701.json"
    dialogue(family, "B10701", ("うさぎ", "おはよう"))

    chats = list(read_chats(rpc, mpc))

    assert [(c.name, c.number) for c in chats] == [("rpc-13996", 13996), ("mpc-B10701", 10701)]


def test_strangers_are_lettered_in_the_order_they_speak_and_nicknames_kept(
    tmp_path: Path,
) -> None:
    rpc, mpc = tmp_path / "rpc", tmp_path / "mpc"
    talk = (("BF", "眠い"), ("AA", "ね"), ("BF", "うん"))
    dialogue(rpc / "real_persona_chat/dialogues/00007.json", 7, *talk)
    family = mpc / "multi_relational_multi_party_chat_corpus/dialogues/B_family/B10701.json"
    dialogue(family, "B10701", ("うさぎ", "おはよう"), ("ねこ", "おはよう"))

    strangers, relatives = read_chats(rpc, mpc)

    assert strangers.messages == (Message("A", "眠い"), Message("B", "ね"), Message("A", "うん"))
    assert [m.speaker for m in relatives.messages] == ["うさぎ", "ねこ"]


def test_a_chat_whose_messages_skip_a_number_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "real_persona_chat/dialogues/00001.json"
    path.parent.mkdir(parents=True)
    utterances = [{"utterance_id": n, "interlocutor_id": "AA", "text": "あ"} for n in (0, 2)]
    path.write_text(json.dumps({"dialogue_id": 1, "utterances": utterances}), encoding="utf-8")

    with pytest.raises(ValueError):
        list(read_chats(tmp_path, tmp_path / "none"))


def test_translations_are_read_per_chat_and_message(tmp_path: Path) -> None:
    (tmp_path / "001.tsv").write_text("## mpc-B1\n0\tMorning!\n1\tA\tB\n\n## rpc-2\n0\tHi.\n")
    (tmp_path / "002.tsv").write_text("## rpc-3\n0\tYes.\n")

    assert read_translations(tmp_path) == {
        "mpc-B1": {0: "Morning!", 1: "A\tB"},
        "rpc-2": {0: "Hi."},
        "rpc-3": {0: "Yes."},
    }


def test_english_must_be_one_line_per_message() -> None:
    chat = Chat("mpc-B1", MULTI_PARTY, 1, (Message("a", "うん"), Message("b", "ね")))
    chats = {chat.name: chat}

    assert misaligned(chats, {"mpc-B1": {0: "Yeah.", 1: "Right?"}}) == []
    assert len(misaligned(chats, {"mpc-B1": {0: "Yeah."}})) == 1
    assert len(misaligned(chats, {"mpc-B1": {0: "Yeah.", 2: "Right?"}})) == 1
    assert len(misaligned(chats, {"mpc-B9": {0: "Yeah."}})) == 1


def test_a_repeated_sentence_takes_the_first_translation_it_has() -> None:
    texts = [
        Text("rpc-1", "rpc", 1, (Line("hai", "AA"), Line("neko", "AB"))),
        Text("rpc-2", "rpc", 2, (Line("hai", "AA"), Line("inu", "AB"))),
        Text("rpc-3", "rpc", 3, (Line("hai", "AA"),)),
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
