"""What the app shows an account, to check from the command line:
`uv run python -m api.overview EMAIL [TEXT] [--pack PACK]`. Without TEXT, what Today asks, how many
texts have a stretch to read and how often a word typed, or read in another spelling, was right the
first time; with TEXT, a text's id (rpc-13805) or words from one of its lines, that text line by
line: each line's unknowns, each word not known as the page underlines it, and the stretch with its
share of words known (009). --pack reads another pack, such as one just built, for the same
account."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

import console
from api.app import now, serving
from api.first_tries import read_at_first_sight, typed_at_first_try
from api.library import Library, grammar_view, text_view, word_view
from api.study import GOAL, Day, item_of, planned, sequence
from api.today import today_of
from api.word_pages import read_word_pages
from core.plan import Situation
from core.reading import lines_read
from core.state import asked, due_on
from core.stretches import FEWEST_WORDS, KNOWN_SHARE, Stretch, longest_stretches
from store.accounts import account_by_email
from store.events import history
from store.paths import PACK, USERS
from store.texts import texts_with

# Counted apart: a stretch this long is reading at length, past the few messages of the first
# months (docs/reading.md).
LONG_STRETCH = 5
FIRST_NEW_SHOWN = 10


def label(library: Library, item: str, day: Day) -> str:
    word = word_view(library, item)
    if word is not None:
        return (word.spellings or word.readings)[0]
    grammar = grammar_view(library, item, day.viewer)
    if grammar is None:
        return item
    return (
        grammar.name.text
        if grammar.written is None
        else f"{grammar.written.text} ({grammar.name.text})"
    )


def word_share(stretch: Stretch, day: Day, library: Library) -> tuple[float, float]:
    """The stretch's words known, a fading word counting by its value, and its words, as 009
    asks the share of: grammar and names make no words, and a short sentence counts for none."""
    pack = library.pack
    is_word = np.array([c.item not in pack.grammar for c in pack.columns], dtype=np.float64)
    weights = is_word[pack.appearance_columns]
    count = len(pack.passages)
    words = np.bincount(pack.appearance_passages, weights=weights, minlength=count)
    known = np.bincount(
        pack.appearance_passages,
        weights=weights * day.reading[pack.appearance_columns],
        minlength=count,
    )
    start = int(pack.text_starts[stretch.text])
    lines = pack.text_lines[start + stretch.first : start + stretch.last + 1]
    lines = lines[pack.passage_words[lines] >= FEWEST_WORDS]
    return float(known[lines].sum()), float(words[lines].sum())


def show_today(day: Day, library: Library) -> None:
    today = today_of(day, library)
    state = day.state
    due = asked(due_on(day.study_day, state, library.ranking.gaps, day.settings), GOAL)
    first = dict.fromkeys(item_of(step, library) for step in sequence("new", day, library))
    print(f"study day {today.day}: {due} cards due")
    print(
        f"Today asks {today.lessons} lessons, {today.reviews} reviews, {today.new} new items,"
        f" {today.reading} words read"
    )
    names = [label(library, item, day) for item in list(first)[:FIRST_NEW_SHOWN]]
    print("first new: " + ", ".join(names))

    pack = library.pack
    stretches = longest_stretches(day.reading, day.unknown, pack, lines_read(state))
    source_of: list[str] = [pack.sources[i] for i in pack.text_sources.tolist()]
    every = Counter(source_of[s.text] for s in stretches)
    long = Counter(source_of[s.text] for s in stretches if s.sentences >= LONG_STRETCH)
    print("texts with a stretch to read, by source (of them, five lines or more):")
    for source, texts in sorted(every.items()):
        print(f"  {library.sources[source].name}: {texts} ({long[source]})")


def show_text(id: str, day: Day, library: Library) -> None:
    pack = library.pack
    view = text_view(library, id, day.viewer)
    if view is None:
        raise SystemExit(f"no text {id}")
    index = pack.texts.index(id)
    stretches = longest_stretches(day.reading, day.unknown, pack, lines_read(day.state))
    stretch = next((s for s in stretches if s.text == index), None)
    print(f"{id}, {view.source.name}")
    for number, line in enumerate(view.lines):
        inside = stretch is not None and stretch.first <= number <= stretch.last
        unknowns = day.unknown[pack.passage_index[line.passage]]
        print(f"{number:3} {'|' if inside else ' '} {line.speaker}: {line.text}  ({unknowns:.2f})")
        marked = [
            f"{line.text[s.start : s.end]} {s.status}" for s in line.spans if s.status != "known"
        ]
        if marked:
            print("        " + ", ".join(marked))
    if stretch is None:
        print("no stretch to read")
        return
    known, words = word_share(stretch, day, library)
    print(
        f"stretch: lines {stretch.first}-{stretch.last}, {stretch.sentences} sentences;"
        f" {known:.2f} of {words:.0f} words known ({known / words:.0%}; needs {KNOWN_SHARE:.0%})"
    )


if __name__ == "__main__":
    console.use_utf8()
    arguments, pack = sys.argv[1:], PACK
    match arguments:
        case [*rest, "--pack", path]:
            arguments, pack = rest, Path(path)
        case _:
            pass
    match arguments:
        case [email] | [email, _]:
            pass
        case _:
            raise SystemExit("usage: python -m api.overview EMAIL [TEXT] [--pack PACK]")

    server, library = serving(USERS, pack, now, word_pages=read_word_pages())
    account = account_by_email(server.db(), email)
    if account is None:
        raise SystemExit(f"no account has {email}")
    day = planned(server, library, account, Situation(sound=False, keyboard=False))
    match arguments:
        case [_, text] if text in library.pack.texts:
            show_text(text, day, library)
        case [_, words]:
            found = texts_with(library.db(), words)
            if len(found) != 1:
                raise SystemExit(f"{len(found)} texts have a line with {words}: {found[:10]}")
            show_text(found[0], day, library)
        case _:
            show_today(day, library)
            events = [event for _, event in history(server.db(), account)]
            tries, sights = typed_at_first_try(events), read_at_first_sight(events)
            print(f"typed right at the first try: {sum(tries)} of {len(tries)}")
            print(f"other spellings read right at first sight: {sum(sights)} of {len(sights)}")
