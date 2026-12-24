"""Conversations at work from the University of Tokyo's Business Scene Dialogue corpus, with
English by human translators (`docs/sources.md`). Half were written in English first: their
Japanese is a translation, so they stay out."""

import json
from collections.abc import Iterator
from pathlib import Path

from core.pack import Source
from pipeline.scripts import Script, Utterance, one_line

REPOSITORY = "https://github.com/tsuruoka-lab/BSD"
WORKPLACE = Source("bsd", "Business Scene Dialogue", "CC BY-NC-SA 4.0", "full", REPOSITORY)
PARTS = ("train.json", "dev.json", "test.json")
TITLE = "さん"


def read_workplace(clone: Path) -> Iterator[Script]:
    conversations = [
        conversation
        for part in PARTS
        for conversation in json.loads((clone / part).read_text(encoding="utf-8"))
    ]
    for number, conversation in enumerate(conversations):
        if conversation["original_language"] != "ja":
            continue
        lines = conversation["conversation"]
        yield Script(
            f"{WORKPLACE.id}-{conversation['id']}",
            WORKPLACE,
            number,
            tuple(
                Utterance(line["ja_speaker"].removesuffix(TITLE), one_line(line["ja_sentence"]))
                for line in lines
            ),
            None,
            f"A conversation at work ({conversation['tag']}): {conversation['title']}.",
            english=tuple(one_line(line["en_sentence"]) for line in lines),
        )
