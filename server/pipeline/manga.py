"""Five short manga from Mantra's OpenMantra dataset, balloon by balloon, with English by
professional translators (`docs/sources.md`). Only the words: the pages' pictures are not kept."""

import json
import subprocess
from collections.abc import Iterator
from pathlib import Path

from core.pack import Source
from pipeline.scripts import Script, Utterance, one_line
from store.paths import DATA

REPOSITORY = "https://github.com/mantra-inc/open-mantra-dataset"
MANGA = Source("manga", "OpenMantra", "CC BY-NC 4.0", "full", REPOSITORY)
WORDS = "annotation.json"


def clone_words() -> Path:
    """The dataset without its pictures, which are nearly all of its size."""
    path = DATA / "sources" / REPOSITORY.rsplit("/", 1)[1]
    if not (path / WORDS).exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = ["--depth", "1", "--filter=blob:none", "--no-checkout"]
        subprocess.run(["git", "clone", *partial, REPOSITORY, str(path)], check=True)
        subprocess.run(["git", "-C", str(path), "checkout", "HEAD", "--", WORDS], check=True)
    return path


def read_manga(clone: Path) -> Iterator[Script]:
    for number, book in enumerate(json.loads((clone / WORDS).read_text(encoding="utf-8"))):
        # A balloon's lines are cut where the balloon is narrow, not where a sentence is.
        balloons = [
            ("".join(balloon["text_ja"].split()), one_line(balloon["text_en"]))
            for page in book["pages"]
            for balloon in page["text"]
        ]
        spoken = [(japanese, english) for japanese, english in balloons if japanese and english]
        yield Script(
            f"{MANGA.id}-{book['book_title']}",
            MANGA,
            number,
            tuple(Utterance("", japanese) for japanese, _ in spoken),
            None,
            "A chapter of a manga.",
            fiction=True,
            english=tuple(english for _, english in spoken),
        )
