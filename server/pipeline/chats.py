"""Two chat corpora of Nagoya University's dialogue group (`docs/sources.md`): RealPersonaChat,
text chats between two strangers, and the multi-party chats among three, in half of which two are
family. The English is made ahead from batches (`content/ja/translations/`)."""

import json
import subprocess
from collections.abc import Iterable, Iterator, Mapping, Set
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from core.pack import Source
from store.paths import CONTENT, DATA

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
TRANSLATIONS = CONTENT / "translations" / "chats"


@dataclass(frozen=True, slots=True)
class Message:
    speaker: str
    text: str


@dataclass(frozen=True, slots=True)
class Chat:
    # As the translations name it: the source and the corpus's own id (rpc-13996, mpc-B10701).
    name: str
    source: Source
    # The corpus's number for the chat, which its source's link takes.
    number: int
    messages: tuple[Message, ...]
    # RealPersonaChat times each message; the three-person chats are not dated.
    written: date | None
    # The speakers of a three-person chat who are family, if any are.
    family: tuple[str, ...] = ()


def clone(repository: str) -> Path:
    path = DATA / "sources" / repository.rsplit("/", 1)[1]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", repository, str(path)], check=True)
    return path


def read_chats(real_persona: Path, multi_party: Path) -> Iterator[Chat]:
    for path in sorted(real_persona.glob(REAL_PERSONA_DIALOGUES)):
        yield read_chat(REAL_PERSONA, path)
    for path in sorted(multi_party.glob(MULTI_PARTY_DIALOGUES)):
        yield read_chat(MULTI_PARTY, path)


def read_named(names: Iterable[str], real_persona: Path, multi_party: Path) -> Iterator[Chat]:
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


def read_chat(source: Source, path: Path) -> Chat:
    dialogue = json.loads(path.read_text(encoding="utf-8"))
    id = str(dialogue["dialogue_id"])
    utterances = dialogue["utterances"]
    # Translations number messages by their place in the chat.
    if [u["utterance_id"] for u in utterances] != list(range(len(utterances))):
        raise ValueError(f"{path}: messages are not numbered in order")
    messages = tuple(Message(u["interlocutor_id"], u["text"]) for u in utterances)
    if source == REAL_PERSONA:
        messages = lettered(messages)
    family = tuple(dialogue.get("relationship", ()))
    number = int(id.lstrip("AB"))
    return Chat(f"{source.id}-{id}", source, number, messages, begun(utterances), family)


def begun(utterances: Iterable[Mapping[str, str]]) -> date | None:
    """The day of the first message with a time; the corpus writes a missing one as NaT."""
    for utterance in utterances:
        timestamp = utterance.get("timestamp", "NaT")
        if timestamp != "NaT":
            return datetime.fromisoformat(timestamp).date()
    return None


def addressed(text: str, speakers: Set[str]) -> list[tuple[int, int]]:
    """Where a message addresses a speaker as @name, the name's span. The three-person chats
    call each other by nicknames that are words too (たまご, くじら); there they are names. Only
    a name followed by a space or the line's end: one run into the next word could be part of
    it (いか in @いかがですか), and a nickname read as a word costs less than a word lost."""
    spans: list[tuple[int, int]] = []
    at = text.find("@")
    while at >= 0:
        start = at + 1
        for name in sorted(speakers, key=len, reverse=True):
            end = start + len(name)
            if text.startswith(name, start) and (end == len(text) or text[end].isspace()):
                spans.append((start, end))
                break
        at = text.find("@", start)
    return spans


def lettered(messages: tuple[Message, ...]) -> tuple[Message, ...]:
    """Speakers as A, B and on, in the order they first speak. RealPersonaChat names each person
    by a code kept across the corpus (AA, AB), which tells a reader nothing; the three-person
    chats keep their nicknames, since the speakers call each other by them."""
    letters: dict[str, str] = {}
    for message in messages:
        letters.setdefault(message.speaker, chr(ord("A") + len(letters)))
    return tuple(Message(letters[m.speaker], m.text) for m in messages)


def read_translations(folder: Path, batches: str = "*.tsv") -> dict[str, dict[int, str]]:
    """Per chat, its English by message number: each file a `## name` line per chat, then
    `number<TAB>English` per message."""
    chats: dict[str, dict[int, str]] = {}
    for path in sorted(folder.glob(batches)):
        lines: dict[int, str] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                lines = chats.setdefault(line.removeprefix("## "), {})
            elif line:
                number, english = line.split("\t", 1)
                lines[int(number)] = english
    return chats


def misaligned(chats: Mapping[str, Chat], english: Mapping[str, Mapping[int, str]]) -> list[str]:
    """Translated chats whose English is not exactly one line per message."""
    failures: list[str] = []
    for name, lines in english.items():
        chat = chats.get(name)
        if chat is None:
            failures.append(f"{name} is translated, but no corpus holds it")
        elif set(lines) != set(range(len(chat.messages))):
            failures.append(
                f"{name} has {len(lines)} English lines for {len(chat.messages)} messages"
            )
    return failures
