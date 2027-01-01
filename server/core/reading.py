"""What Reading offers next (009), and how many words a study day's reading holds (013)."""

from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable, Set
from datetime import date

import numpy as np
from numpy.typing import NDArray

from core.candidates import Ranking
from core.cards import Goal
from core.days import study_day
from core.events import Modality
from core.pack import Pack
from core.settings import Settings
from core.state import State, asked, due_on
from core.stretches import FEWEST_WORDS, Stretch

# A text counts as one the learner can read once it holds a stretch this long.
READABLE = 3
# Until this many unread texts are readable, Reading serves Tatoeba's sentences.
OPEN_TEXTS = 20


def lines_read(state: State) -> dict[str, set[str]]:
    """The passages read in each text, whose lines count in no later stretch of it."""
    lines: dict[str, set[str]] = {}
    for _, read in state.reads:
        if read.modality == "reading" and read.text is not None:
            lines.setdefault(read.text, set()).add(read.passage)
    return lines


def next_text(
    stretches: Iterable[Stretch], pack: Pack, state: State, today: date
) -> Stretch | None:
    """The longest stretch among texts that may be offered and are not skipped, taking in turn the
    sources that have one, so that no one source fills the day. A text read before is offered again
    once enough new lines of it are readable, but not on the day it was read, when it would look as
    if Done had not been taken. None while too few texts are readable for real texts to take over
    from Tatoeba's sentences."""
    read = state.texts_read["reading"]
    offered = [
        s
        for s in stretches
        if s.sentences >= READABLE
        and pack.text_offered[s.text]
        and pack.texts[s.text] not in state.skipped
        and read.get(pack.texts[s.text]) != today
    ]
    if not offered or (not read and _readable_texts(offered, pack) < OPEN_TEXTS):
        return None

    index = pack.text_index
    turns = {(day, r.text) for day, r in state.reads if r.modality == "reading" and r.text}
    read_per_source = Counter(
        int(pack.text_sources[index[text]]) for _, text in turns if text in index
    )
    best: dict[int, Stretch] = {}
    for stretch in offered:
        source = int(pack.text_sources[stretch.text])
        if source not in best or stretch.sentences > best[source].sentences:
            best[source] = stretch
    source = min(best, key=lambda s: (read_per_source[s], -best[s].sentences, s))
    return best[source]


def _readable_texts(stretches: Iterable[Stretch], pack: Pack) -> int:
    """How many texts can be read, each counted by the lines that none counted before it has: in the
    first days the same few (いいですね！) open one text after another."""
    said: set[int] = set()
    texts = 0
    for stretch in stretches:
        start = int(pack.text_starts[stretch.text])
        lines = pack.text_lines[start + stretch.first : start + stretch.last + 1]
        own = set(lines[pack.passage_words[lines] >= FEWEST_WORDS].tolist()) - said
        if len(own) >= READABLE:
            said |= own
            texts += 1
    return texts


def next_passages(
    unknowns: NDArray[np.float64],
    pack: Pack,
    read: Set[str],
    eligible: NDArray[np.bool_],
    count: int,
) -> tuple[str, ...]:
    """The sentences to read on their own next, such as Tatoeba's: the fewest unknowns, then the
    lowest difficulty (009), skipping those read, those the shell may not show and those too short
    to count in a stretch, which would fill a day of words one word at a time. A line of a text
    is read in its text, where who says it and what came before make sense of it."""
    readable = eligible & (pack.passage_words >= FEWEST_WORDS)
    readable[pack.text_lines] = False
    readable[[pack.passage_index[passage] for passage in read if passage in pack.passage_index]] = (
        False
    )
    found = np.flatnonzero(readable)
    if len(found) > count:
        # Only those with the fewest unknowns need sorting.
        most = np.partition(unknowns[found], count - 1)[count - 1]
        found = found[unknowns[found] <= most]
    order = np.lexsort((pack.passage_items[found], unknowns[found]))
    chosen: list[int] = found[order][:count].tolist()
    return tuple(pack.passages[i] for i in chosen)


def words_left(
    state: State,
    pack: Pack,
    ranking: Ranking,
    goal: Goal,
    modality: Modality,
    today: date,
    settings: Settings,
) -> int:
    """Words left in the study day's reading: its amount less the words read on it, so that it
    ends (013). Each earlier day the learner read or skipped on moves the amount a step: down
    after one they left unfinished or skipped more texts than they read with Another text, up
    after one they began a text on once its amount was read. Time on screen never moves it."""
    texts = _texts_read(state, pack, modality)
    # A text that reads wrong says nothing about how much the learner reads.
    skipped = Counter(skip.day for skip in state.skipped.values() if skip.reason == "another")
    met = _words_met(state, ranking, settings)

    def amount(day: date, factor: float) -> int:
        words = settings.reading_start + settings.reading_per_word * bisect_left(met, day)
        due = state.due.get(day)
        if due is None:
            due = due_on(day, state, ranking.gaps.keys(), settings)
        return round(words * factor / (2 if asked(due, goal) > settings.halving_due else 1))

    factor = 1.0
    for day in sorted(texts.keys() | skipped.keys()):
        if day >= today:
            break
        read = texts.get(day, [])
        full = amount(day, factor)
        if sum(read) < full or skipped[day] > len(read):
            factor *= 1 - settings.reading_step
        elif sum(read[:-1]) >= full:
            factor *= 1 + settings.reading_step
    return max(0, amount(today, factor) - sum(texts.get(today, [])))


def _texts_read(state: State, pack: Pack, modality: Modality) -> dict[date, list[int]]:
    """The words read in each text, per study day, in the order the texts were begun. A sentence
    read on its own is a text of one sentence, and a line read twice in a text counts once."""
    passages: dict[date, dict[str, set[str]]] = {}
    for day, read in state.reads:
        if read.modality == modality:
            text = read.text or read.passage
            passages.setdefault(day, {}).setdefault(text, set()).add(read.passage)

    words: list[int] = pack.passage_words.tolist()
    # A passage the pack no longer holds counts nothing; refusing such a pack is 011's check.
    index = pack.passage_index
    return {
        day: [sum(words[index[p]] for p in lines if p in index) for lines in begun.values()]
        for day, begun in passages.items()
    }


def _words_met(state: State, ranking: Ranking, settings: Settings) -> list[date]:
    """The study day each word was met on, introduced or marked known, in order."""
    met = {
        item: study_day(at, settings)
        for item, at in state.introduced.items()
        if item in ranking.spellings
    }
    for item, mark in state.marks.items():
        if mark.status == "known" and item in ranking.spellings:
            day = study_day(mark.at, settings)
            met[item] = min(met.get(item, day), day)
    return sorted(met.values())
