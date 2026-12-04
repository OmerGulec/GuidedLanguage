"""Lesson text as blocks a client lays out (010): headings, paragraphs and lists, with bold and
the readings over kanji.

Lessons are written in a small part of Markdown: `## ` headings, paragraphs, `- ` and `1. `
lists, `**bold**`, and links, of which only the text is kept. Anything else shows as written.
"""

import re
from collections.abc import Callable
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from api.ruby import Ruby

HEADING = "## "
NOTES = "Notes"
ITEM = re.compile(r"(- |\d+\. )")
NUMBERED = re.compile(r"\d+\. ")
BOLD = re.compile(r"\*\*(.+?)\*\*")
LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
BLANK_LINE = re.compile(r"\n[ \t]*\n")


class Run(BaseModel):
    text: str
    bold: bool
    ruby: list[Ruby]


class Heading(BaseModel):
    kind: Literal["heading"] = "heading"
    text: str
    ruby: list[Ruby]


class Paragraph(BaseModel):
    kind: Literal["paragraph"] = "paragraph"
    runs: list[Run]


class Items(BaseModel):
    kind: Literal["list"] = "list"
    numbered: bool
    items: list[list[Run]]


type Block = Annotated[Heading | Paragraph | Items, Field(discriminator="kind")]


def blocks(text: str, ruby: Callable[[str], list[Ruby]]) -> list[Heading | Paragraph | Items]:
    """A lesson's blocks, each piece of text with the ruby the given function chooses for it."""
    found: list[Heading | Paragraph | Items] = []
    for chunk in BLANK_LINE.split(text.strip()):
        lines = [line.strip() for line in chunk.splitlines() if line.strip()]
        if not lines:
            continue
        if lines[0].startswith(HEADING):
            heading = lines[0].removeprefix(HEADING).strip()
            found.append(Heading(text=heading, ruby=ruby(heading)))
            lines = lines[1:]
        if not lines:
            continue
        if ITEM.match(lines[0]):
            found.append(_items(lines, ruby))
        else:
            found.append(Paragraph(runs=runs(" ".join(lines), ruby)))
    return found


def taught(lesson: list[Heading | Paragraph | Items]) -> list[Heading | Paragraph | Items]:
    """A lesson as a study session shows it: without its notes, which are for reading at
    leisure, not for a learner meeting the point."""
    kept: list[Heading | Paragraph | Items] = []
    in_notes = False
    for block in lesson:
        if isinstance(block, Heading):
            in_notes = block.text == NOTES
        if not in_notes:
            kept.append(block)
    return kept


def _items(lines: list[str], ruby: Callable[[str], list[Ruby]]) -> Items:
    """A list, a line that starts no item continuing the one before it."""
    items: list[str] = []
    for line in lines:
        marker = ITEM.match(line)
        if marker is None and items:
            items[-1] += f" {line}"
        else:
            items.append(line[marker.end() :] if marker else line)
    numbered = NUMBERED.match(lines[0]) is not None
    return Items(numbered=numbered, items=[runs(i, ruby) for i in items])


def runs(text: str, ruby: Callable[[str], list[Ruby]]) -> list[Run]:
    """Text in runs, bold or not, with links reduced to their text."""
    parts = BOLD.split(LINK.sub(r"\1", text))
    # Splitting on a captured pattern alternates plain text and what the pattern caught.
    return [
        Run(text=part, bold=n % 2 == 1, ruby=ruby(part)) for n, part in enumerate(parts) if part
    ]
