"""What a source gives the pack: a text as a script, who says each line and what they say."""

import re
import subprocess
from collections.abc import Mapping, Set
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from core.pack import Source
from store.paths import DATA

KATAKANA = re.compile(r"[\u30a1-\u30fa\u30fc]+")


@dataclass(frozen=True, slots=True)
class Utterance:
    # Empty where nobody speaks: a narrator, or a source that does not say who.
    speaker: str
    text: str


@dataclass(frozen=True, slots=True)
class Script:
    # As its translation names it: the source's id and the source's own name for the text
    # (rpc-13996, mpc-B10701).
    name: str
    source: Source
    # The source's number for the text, which its source's link takes.
    number: int
    utterances: tuple[Utterance, ...]
    # When it was written, where its source says.
    written: date | None
    # What its translator is told of it.
    about: str
    # The people in it, whose names its English keeps as they are written.
    names: frozenset[str] = frozenset()
    # In fiction every name stays as written in English, not only its speakers'.
    fiction: bool = False
    # Where its source comes with English, a line for each utterance.
    english: tuple[str, ...] | None = None


def clone(repository: str) -> Path:
    path = DATA / "sources" / repository.rsplit("/", 1)[1]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", repository, str(path)], check=True)
    return path


def one_line(text: str) -> str:
    return " ".join(text.split())


def read_translations(folder: Path, batches: str = "*.tsv") -> dict[str, dict[int, str]]:
    """Per text, its English by line number: each file a `## name` line per text, then
    `number<TAB>English` per line."""
    texts: dict[str, dict[int, str]] = {}
    for path in sorted(folder.glob(batches)):
        lines: dict[int, str] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                lines = texts.setdefault(line.removeprefix("## "), {})
            elif line:
                number, english = line.split("\t", 1)
                lines[int(number)] = english
    return texts


def misaligned(
    scripts: Mapping[str, Script], english: Mapping[str, Mapping[int, str]]
) -> list[str]:
    """Translated texts whose English is not exactly one line per utterance."""
    failures: list[str] = []
    for name, lines in english.items():
        script = scripts.get(name)
        if script is None:
            failures.append(f"{name} is translated, but no source holds it")
        elif set(lines) != set(range(len(script.utterances))):
            failures.append(f"{name} has {len(lines)} English lines for {len(script.utterances)}")
    return failures


def named(script: Script, text: str) -> list[tuple[int, int]]:
    """Where a line names the script's people, whatever words the names are made of. A character's
    name in kanji or hiragana is left to the analyser, since 空 and 姫 are words too."""
    if script.fiction:
        return [run.span() for run in KATAKANA.finditer(text) if run[0] in script.names]
    return addressed(text, script.names)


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
