"""Two chat corpora of Nagoya University's dialogue group (`docs/sources.md`): RealPersonaChat,
text chats between two strangers, and the multi-party chats among three, in half of which two are
family. The English is made ahead from batches (`content/ja/translations/`)."""

import json
from collections.abc import Iterable, Iterator, Mapping
from datetime import date, datetime
from pathlib import Path

from core.pack import Source
from pipeline.scripts import Script, Utterance

REAL_PERSONA = Source(
    "rpc",
    "RealPersonaChat",
    "CC BY-SA 4.0",
    "full",
    "https://github.com/nu-dialogue/real-persona-chat/blob/main/real_persona_chat/dialogues/"
    "{position:05d}.json",
)
MULTI_PARTY = Source(
    "mpc",
    "Multi-Relational Multi-Party Chat",
    "CC BY-SA 4.0",
    "full",
    "https://github.com/nu-dialogue/multi-relational-multi-party-chat-corpus",
)
REAL_PERSONA_REPOSITORY = "https://github.com/nu-dialogue/real-persona-chat"
MULTI_PARTY_REPOSITORY = "https://github.com/nu-dialogue/multi-relational-multi-party-chat-corpus"
REAL_PERSONA_DIALOGUES = "real_persona_chat/dialogues/*.json"
MULTI_PARTY_DIALOGUES = "multi_relational_multi_party_chat_corpus/dialogues/*/*.json"


def read_chats(real_persona: Path, multi_party: Path) -> Iterator[Script]:
    for path in sorted(real_persona.glob(REAL_PERSONA_DIALOGUES)):
        yield read_chat(REAL_PERSONA, path)
    for path in sorted(multi_party.glob(MULTI_PARTY_DIALOGUES)):
        yield read_chat(MULTI_PARTY, path)


def read_named(names: Iterable[str], real_persona: Path, multi_party: Path) -> Iterator[Script]:
    """The chats of these names alone, without reading the rest of their corpora."""
    folders = {REAL_PERSONA.id: REAL_PERSONA_DIALOGUES, MULTI_PARTY.id: MULTI_PARTY_DIALOGUES}
    roots = {
        REAL_PERSONA.id: (REAL_PERSONA, real_persona),
        MULTI_PARTY.id: (MULTI_PARTY, multi_party),
    }
    for name in names:
        prefix, id = name.split("-", 1)
        source, root = roots[prefix]
        file = f"{id:0>5}.json"
        yield read_chat(source, next(root.glob(folders[prefix].replace("*.json", file))))


def read_chat(source: Source, path: Path) -> Script:
    dialogue = json.loads(path.read_text(encoding="utf-8"))
    id = str(dialogue["dialogue_id"])
    utterances = dialogue["utterances"]
    # Translations number messages by their place in the chat.
    if [u["utterance_id"] for u in utterances] != list(range(len(utterances))):
        raise ValueError(f"{path}: messages are not numbered in order")
    messages = tuple(Utterance(u["interlocutor_id"], u["text"]) for u in utterances)
    number = int(id.lstrip("AB"))
    name, written = f"{source.id}-{id}", begun(utterances)
    if source == REAL_PERSONA:
        about = "Two strangers, A and B, in a text chat."
        return Script(name, source, number, lettered(messages), written, about)
    family = dialogue.get("relationship", ())
    about = (
        f"Three people in a group chat. {' and '.join(family)} are family."
        if family
        else "Three strangers in a group chat."
    )
    speakers = frozenset(message.speaker for message in messages)
    return Script(name, source, number, messages, written, about, speakers)


def begun(utterances: Iterable[Mapping[str, str]]) -> date | None:
    """The day of the first message with a time; the corpus writes a missing one as NaT."""
    for utterance in utterances:
        timestamp = utterance.get("timestamp", "NaT")
        if timestamp != "NaT":
            return datetime.fromisoformat(timestamp).date()
    return None


def lettered(messages: tuple[Utterance, ...]) -> tuple[Utterance, ...]:
    """Speakers as A, B and on, in the order they first speak. RealPersonaChat names each person
    by a code kept across the corpus (AA, AB), which tells a reader nothing; the three-person
    chats keep their nicknames, since the speakers call each other by them."""
    letters: dict[str, str] = {}
    for message in messages:
        letters.setdefault(message.speaker, chr(ord("A") + len(letters)))
    return tuple(Utterance(letters[m.speaker], m.text) for m in messages)
