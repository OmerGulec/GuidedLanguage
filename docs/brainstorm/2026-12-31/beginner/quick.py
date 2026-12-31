"""The simulator's Simulation (server/sim/learner.py) made quicker for years of days, with the same
result: what a reader never uses is not worked out, and a text's stretch is worked out again only
once something in it has changed. Shown the same by `same.py`."""

from functools import lru_cache

import numpy as np

import sim.learner as slow
from core.cards import Card
from core.days import study_day
from core.reading import lines_read, next_passages, next_text
from core.stretches import FEWEST_WORDS, KNOWN_SHARE, MOST_UNKNOWNS, Stretch, _longest

# A card's id says all there is to it, so reading it twice gives the same card.
Card.parse = staticmethod(lru_cache(maxsize=None)(Card.parse))


class Stretches:
    """core.stretches.longest_stretches, for the texts that may be offered, kept between days."""

    def __init__(self, pack):
        self.pack = pack
        self.lines = pack.text_lines.tolist()
        self.starts = pack.text_starts.tolist()
        self.counted = (pack.passage_words >= FEWEST_WORDS).tolist()
        sizes = np.diff(pack.text_starts)
        self.text_of_line = np.repeat(np.arange(len(pack.texts)), sizes)
        is_word = np.array([c.item not in pack.grammar for c in pack.columns], dtype=np.float64)
        self.word_appearances = is_word[pack.appearance_columns]
        self.words = np.bincount(
            pack.appearance_passages, weights=self.word_appearances, minlength=len(pack.passages)
        )
        self.index = {text: i for i, text in enumerate(pack.texts)}
        self.margin = self.readable = None
        self.best: dict[int, Stretch] = {}
        self.read: dict[str, set[str]] = {}

    def longest(self, values, unknown, read):
        pack = self.pack
        known = np.bincount(
            pack.appearance_passages,
            weights=self.word_appearances * values[pack.appearance_columns],
            minlength=len(pack.passages),
        )
        margin = known - KNOWN_SHARE * self.words
        readable = unknown < MOST_UNKNOWNS
        if self.margin is None:
            again = np.arange(len(pack.texts))
        else:
            changed = (margin != self.margin) | (readable != self.readable)
            again = np.unique(self.text_of_line[changed[pack.text_lines]])
        redo = set(again[pack.text_offered[again]].tolist())
        redo |= {
            self.index[t] for t, lines in read.items() if len(lines) != len(self.read.get(t, ()))
        }
        self.margin, self.readable = margin, readable
        self.read = {t: set(lines) for t, lines in read.items()}
        margins, readables = margin.tolist(), readable.tolist()
        for text in redo:
            if pack.text_offered[text]:
                found = self._best(text, read, margins, readables)
                if found is None:
                    self.best.pop(text, None)
                else:
                    self.best[text] = found
        return [self.best[t] for t in sorted(self.best)]

    def _best(self, text, read, margin, readable):
        best, run, said, counted, pack = None, [], set(), self.counted, self.pack
        lines = self.lines[self.starts[text] : self.starts[text + 1]]
        before = {pack.passage_index.get(p) for p in read.get(pack.texts[text], ())}
        for number, passage in [*enumerate(lines), (len(lines), -1)]:
            if passage >= 0 and (not counted[passage] or passage in before or passage in said):
                continue
            if passage >= 0 and readable[passage]:
                run.append(number)
                said.add(passage)
                continue
            candidate = _longest(run, lines, margin)
            if candidate and (best is None or candidate[2] > best.sentences):
                best = Stretch(text, *candidate)
            run, said = [], set()
        return best


class FastSimulation(slow.Simulation):
    def __init__(self, *arguments, **named):
        super().__init__(*arguments, **named)
        assert self.learner.goal == "reader"
        self.stretches = Stretches(self.pack)
        # Per study day: the words read, and of them in texts.
        self.words_read: dict = {}

    def _values(self, at, modality):
        if modality == "listening":
            return None
        return super()._values(at, modality)

    def _study_day(self):
        # A reader's plan has no listening, so its unknowns are never looked at.
        kept = slow.unknowns
        slow.unknowns = lambda value, pack: None if value is None else kept(value, pack)
        try:
            super()._study_day()
        finally:
            slow.unknowns = kept

    def _read(self, modality, words, value, unknown, at):
        pack = self.pack
        today = study_day(at, self.settings)
        before = words
        if words > 0:
            stretches = self.stretches.longest(value, unknown, lines_read(self.state))
            while words > 0 and (stretch := next_text(stretches, pack, self.state, today)):
                start = int(pack.text_starts[stretch.text])
                lines = pack.text_lines[start + stretch.first : start + stretch.last + 1]
                passages = [pack.passages[i] for i in lines.tolist()]
                words -= self._words(passages)
                at = self._apply(at, self._lines(passages, modality, pack.texts[stretch.text], at))
        in_texts = before - words
        chosen = []
        if words > 0:
            read = self.state.read[modality].keys()
            for passage in next_passages(unknown, pack, read, self.eligible, max(0, words)):
                if words <= 0:
                    break
                chosen.append(passage)
                words -= self._words([passage])
        self.words_read[self.day] = (before, before - words, in_texts)
        return self._apply(at, self._lines(chosen, modality, None, at))
