import sys
from datetime import UTC, datetime, timedelta
from itertools import islice
from pathlib import Path

import numpy as np

import console
from core.candidates import Ranking, new_items, offered_item, ranking
from core.events import Event, Marked
from core.settings import Settings
from core.state import State, derive
from core.unknowns import unknowns
from core.values import values
from langs.ja.content import rows
from langs.ja.wordlist import match
from store.pack import read_eligible, read_pack, read_words
from store.paths import PACK

SHOWN = 15


def read_word_list(path: Path) -> list[tuple[str, str | None]]:
    """One word per line, its reading optionally after a tab or a slash (Renshuu exports)."""
    words: list[tuple[str, str | None]] = []
    for row in rows(path):
        if len(row) > 1:
            spelling, reading = row[0], row[1]
        else:
            spelling, _, reading = row[0].partition("/")
        words.append((spelling, reading or None))
    return words


def next_words(state: State, ranking: Ranking) -> list[str]:
    """The words the learner would be offered next, in the app's order. Grammar is offered in
    the same order and is left out."""
    offered = (offered_item(offer, ranking) for offer in new_items(state, state, ranking))
    return list(islice((item for item in offered if item not in ranking.grammar), SHOWN))


def report(path: Path) -> None:
    pack, words = read_pack(PACK), read_words(PACK)
    settings = Settings()
    pack_ranking = ranking(pack, settings, read_eligible(PACK))
    matches = match(read_word_list(path), words, pack_ranking.frequency)
    labels = {w.id: w.spellings[0] if w.spellings else w.readings[0] for w in words}

    known, guessed, missing = len(matches.known), len(matches.guessed), len(matches.missing)
    print(f"known {known}, guessed {guessed}, missing {missing}")
    for line, ids in list(matches.guessed.items())[:SHOWN]:
        print(f"  guessed {line}: {labels[ids[0]]}, not {', '.join(labels[i] for i in ids[1:])}")
    if matches.missing:
        print("  missing:", ", ".join(matches.missing[:SHOWN]))

    imported_at = datetime.now(UTC)
    items = {*matches.known.values(), *(ids[0] for ids in matches.guessed.values())}
    marks = [
        Event(f"import-{i}", imported_at, "import", Marked(i, "known", "import")) for i in items
    ]
    state = derive(marks, settings)
    tomorrow = imported_at + timedelta(days=1)
    reading = values(state, pack, pack_ranking.spellings, settings, tomorrow, "reading")
    per_passage = unknowns(reading.counted, pack)
    print(f"passages fully known: {np.mean(per_passage < 0.5):.1%}")
    print(f"passages with one unknown: {np.mean((per_passage >= 0.5) & (per_passage < 1.5)):.1%}")

    print("most frequent words not yet known:")
    print("  " + ", ".join(labels[item] for item in next_words(state, pack_ranking)))


if __name__ == "__main__":
    console.use_utf8()
    report(Path(sys.argv[1]))
