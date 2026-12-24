"""Writes the test fixture: a sample of the built pack, with the chats learners can read first
whole, as the first translation batch holds them."""

from pathlib import Path

import console
from pipeline.library import CHATS
from pipeline.scripts import read_translations
from store.pack import sample_pack
from store.paths import PACK

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "pack.sqlite"
EVERY = 125
FIRST_BATCH = "001.tsv"


if __name__ == "__main__":
    console.use_utf8()
    chats = read_translations(CHATS, FIRST_BATCH)
    sample_pack(PACK, FIXTURE, EVERY, chats)
    print(f"written {FIXTURE}")
