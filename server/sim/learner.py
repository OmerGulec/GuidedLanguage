import random
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

import numpy as np
from numpy.typing import NDArray

from core.candidates import Ranking
from core.cards import CLOZE, GAP, RECOGNIZE, SPELLING, Card, Goal
from core.days import study_day
from core.events import Event, Introduced, LookedUp, Marked, Modality, Payload, Read, Reviewed
from core.pack import Column, Pack
from core.plan import Situation, plan, readable_gaps
from core.reading import READABLE, lines_read, next_passages, next_text
from core.settings import Settings
from core.state import EMPTY, advance
from core.stretches import Stretch, longest_stretches
from core.unknowns import unknowns
from core.values import values

# Simulated memory forgets exponentially, unlike the scheduler's power curve, so the simulator
# never checks the scheduler against a copy of itself.
FIRST_HALF_LIFE_DAYS = 5.0
KNOWN_HALF_LIFE_DAYS = 200.0
HALF_LIFE_SPREAD = 0.5
# A pass multiplies the half-life by 1 + SPACING_GAIN * (1 - recall chance): little for a
# repetition a minute later, about 2.5 for a review at the scheduler's 90% target.
SPACING_GAIN = 15.0
SHRINK_ON_FAIL = 0.5
FIRST_ANSWER_PASS = 0.8
# A word asked from its meaning for the first time, by whether it was last right from its spelling:
# how one learner's answers in Renshuu went (docs/words.md).
FIRST_GAP_PASS = 0.82
FIRST_GAP_PASS_AFTER_MISS = 0.63
# How often a word the learner remembers can be typed too: nobody has measured it, so these are
# guesses. A miss shows the word, which helps the next time.
TYPED_AFTER_MISS = 0.1
TYPED_ONCE_RIGHT = 0.9
LOOKUP_CHANCE = 0.6

STUDY_HOUR = 20
ANSWER_TIME = timedelta(seconds=20)
SESSION_GAP = timedelta(minutes=15)
SESSIONS_PER_DAY = 3
MODALITIES: tuple[Modality, ...] = ("reading", "listening")


@dataclass(frozen=True, slots=True)
class Learner:
    name: str
    seed: int
    goal: Goal = "reader"
    situation: Situation = field(default_factory=Situation)
    # Of the words they remember, how many they can type into a sentence the first time.
    types: float = 0.5


@dataclass(frozen=True, slots=True)
class DayRecord:
    day: date
    reviews: int
    failed: int
    new: int


@dataclass(slots=True)
class _Trace:
    half_life: float
    seen: datetime


class Simulation:
    def __init__(
        self,
        learner: Learner,
        pack: Pack,
        ranking: Ranking,
        eligible: NDArray[np.bool_],
        settings: Settings,
        start: date,
    ) -> None:
        self.learner = learner
        self.pack = pack
        self.ranking = ranking
        self.eligible = eligible
        self.settings = settings
        self.day = start
        self.events: list[Event] = []
        self.state = EMPTY
        self.days: list[DayRecord] = []
        self._random = random.Random(learner.seed)
        self._traces: dict[str, _Trace] = {}
        # Each item's cards' traces, so that understanding a word read needs no search.
        self._item_traces: dict[str, list[_Trace]] = {}
        self._known: dict[str, _Trace] = {}
        # How likely each word tried can be typed while it is remembered.
        self._typing: dict[str, float] = {}
        self._passage_columns: list[set[Column]] = [set() for _ in pack.passages]
        passages: list[int] = pack.appearance_passages.tolist()
        columns: list[int] = pack.appearance_columns.tolist()
        for passage, column in zip(passages, columns, strict=True):
            self._passage_columns[passage].add(pack.columns[column])

    def import_answers(self, cards: Iterable[str], days_ago: Iterable[int]) -> None:
        """Cards answered in another app on days before this one, then left alone. Their history
        comes before anything else that happens to the learner."""
        cards = list(cards)
        items = [item for card in cards for item in Card.parse(card).items]
        introduced: list[Payload] = [Introduced(item, "import") for item in items]
        for ago in sorted(days_ago, reverse=True):
            at = self._study_time() - timedelta(days=ago)
            answers = [Reviewed(card, self._answer(card, at), "import") for card in cards]
            self._apply(at, [*introduced, *answers])
            introduced = []

    def import_known(self, items: Iterable[str]) -> None:
        """Items marked known by an import that ends as the day's study begins."""
        items = list(items)
        at = self._study_time() - ANSWER_TIME * len(items)
        marks: list[Payload] = []
        for item in items:
            self._known[item] = _Trace(self._half_life(item, KNOWN_HALF_LIFE_DAYS), at)
            marks.append(Marked(item, "known", "import"))
        self._apply(at, marks)

    def run(self, days: int) -> None:
        for _ in range(days):
            self._study_day()
            self.day += timedelta(days=1)

    def _study_day(self) -> None:
        now = self._study_time()
        value = {m: self._values(now, m) for m in MODALITIES}
        unknown = {m: unknowns(value[m], self.pack) for m in MODALITIES}
        readable = readable_gaps(unknown["reading"], self.pack, self.ranking.gaps)
        began = self.state
        reviews = failed = new = 0

        for session in range(SESSIONS_PER_DAY):
            today = plan(
                self.state,
                self.pack,
                self.ranking,
                self.learner.goal,
                self.learner.situation,
                self.settings,
                now,
                began,
                readable,
            )
            payloads: list[Payload] = [Introduced(item, "lesson") for item in today.lessons]
            payloads += [Introduced(item, "reteach") for item in today.reteach]
            for card in (*today.checks, *today.reviews):
                passed = self._answer(card, now)
                typed = Card.parse(card).rung == CLOZE
                payloads.append(Reviewed(card, passed, "typed" if typed else "self"))
                reviews, failed = reviews + 1, failed + (not passed)
            for offer in today.new:
                new += 1
                # A formation is offered by its item id: its page is shown, and it has no card.
                if offer in self.pack.grammar:
                    payloads.append(Introduced(offer, "new"))
                    continue
                for item in Card.parse(offer).items:
                    if item not in self.state.introduced:
                        payloads.append(Introduced(item, "new"))
                payloads.append(Reviewed(offer, self._answer(offer, now), "self"))
            # With nothing else left, steps due later come early, as the app shows them.
            for card in today.later:
                passed = self._answer(card, now)
                payloads.append(Reviewed(card, passed, "self"))
                reviews, failed = reviews + 1, failed + (not passed)
            reading: Mapping[Modality, int] = today.reading if session == 0 else {}
            if not payloads and not any(reading.values()):
                break
            now = self._apply(now, payloads)
            for modality, words in reading.items():
                now = self._read(modality, words, value[modality], unknown[modality], now)
            now += SESSION_GAP

        self.days.append(DayRecord(self.day, reviews, failed, new))

    def _values(self, at: datetime, modality: Modality) -> NDArray[np.float64]:
        spellings = self.ranking.spellings
        return values(self.state, self.pack, spellings, self.settings, at, modality).counted

    def _answer(self, card: str, at: datetime) -> bool:
        """Being asked from its spelling keeps a word known from its meaning too, and being asked
        from its meaning does nothing for its spelling, as the same learner's answers show."""
        parsed = Card.parse(card)
        if parsed.rung == CLOZE:
            return self._type(parsed.items[0], at)
        if parsed.rung == GAP and card not in self._traces:
            return self._first_gap(card, at)

        passed = self._recall(card, at)
        gap = self._traces.get(Card(parsed.items, None, GAP).id)
        if parsed.rung == RECOGNIZE and gap is not None:
            self._practise(gap, passed, at)
        return passed

    def _type(self, item: str, at: datetime) -> bool:
        ability = self._typing.get(item, self.learner.types)
        typed = self._random.random() < ability * self._understanding(item, at)
        after_miss = min(ability + TYPED_AFTER_MISS, TYPED_ONCE_RIGHT)
        self._typing[item] = TYPED_ONCE_RIGHT if typed else after_miss
        return typed

    def _first_gap(self, card: str, at: datetime) -> bool:
        item = Card.parse(card).items[0]
        known = [t for t in (*self._item_traces.get(item, ()), self._known.get(item)) if t]
        strongest = max(trace.half_life for trace in known)
        self._traces[card] = _Trace(strongest, at)
        missed = any(
            not held.passed
            for id, held in self.state.cards.items()
            if (read := Card.parse(id)).rung == RECOGNIZE and item in read.items
        )
        return self._random.random() < (FIRST_GAP_PASS_AFTER_MISS if missed else FIRST_GAP_PASS)

    def _recall(self, card: str, at: datetime) -> bool:
        trace = self._traces.get(card)
        if trace is None:
            known = self._first_rung_known(card)
            if known is None:
                self._trace(card, _Trace(self._half_life(card, FIRST_HALF_LIFE_DAYS), at))
                return self._random.random() < FIRST_ANSWER_PASS
            trace = self._trace(card, _Trace(known.half_life, known.seen))

        passed = self._random.random() < self._chance(trace, at)
        self._practise(trace, passed, at)
        return passed

    def _practise(self, trace: _Trace, passed: bool, at: datetime) -> None:
        gain = 1 + SPACING_GAIN * (1 - self._chance(trace, at))
        trace.half_life *= gain if passed else SHRINK_ON_FAIL
        trace.seen = at

    def _read(
        self,
        modality: Modality,
        words: int,
        value: NDArray[np.float64],
        unknown: NDArray[np.float64],
        at: datetime,
    ) -> datetime:
        """Reads what Reading offers until the day's words are read, as the app records it: a
        text's stretch, then sentences on their own once no text is offered. Only reading offers
        texts so far."""
        pack = self.pack
        stretches: list[Stretch] = []
        if modality == "reading":
            stretches = longest_stretches(value, unknown, pack, lines_read(self.state), READABLE)
        today = study_day(at, self.settings)
        while words > 0 and (stretch := next_text(stretches, pack, self.state, today)) is not None:
            start = int(pack.text_starts[stretch.text])
            lines = pack.text_lines[start + stretch.first : start + stretch.last + 1]
            numbers: list[int] = lines.tolist()
            passages = [pack.passages[i] for i in numbers]
            words -= self._words(passages)
            at = self._apply(at, self._lines(passages, modality, pack.texts[stretch.text], at))

        read = self.state.read[modality].keys()
        chosen: list[str] = []
        for passage in next_passages(unknown, pack, read, self.eligible, max(0, words)):
            if words <= 0:
                break
            chosen.append(passage)
            words -= self._words([passage])
        return self._apply(at, self._lines(chosen, modality, None, at))

    def _words(self, passages: Iterable[str]) -> int:
        """The words the day's reading counts in passages read together, each once."""
        pack = self.pack
        return sum(int(pack.passage_words[pack.passage_index[p]]) for p in set(passages))

    def _lines(
        self, passages: Iterable[str], modality: Modality, text: str | None, at: datetime
    ) -> list[Payload]:
        payloads: list[Payload] = []
        for passage in passages:
            payloads.append(Read(passage, modality, text))
            columns = self._passage_columns[self.pack.passage_index[passage]] - self.pack.latin
            for column in sorted(columns, key=lambda c: (c.item, c.spelling or "")):
                understood = self._random.random() < self._understanding(column.item, at)
                if not understood and self._random.random() < LOOKUP_CHANCE:
                    looked_up = LookedUp(column.item, passage, "", "", column.spelling)
                    payloads.append(looked_up)
        return payloads

    def _trace(self, card: str, trace: _Trace) -> _Trace:
        self._traces[card] = trace
        parsed = Card.parse(card)
        # How a word is read in one more spelling says nothing of what it means.
        if parsed.rung != SPELLING:
            for item in parsed.items:
                self._item_traces.setdefault(item, []).append(trace)
        return trace

    def _understanding(self, item: str, at: datetime) -> float:
        traces = list(self._item_traces.get(item, ()))
        if item in self._known:
            traces.append(self._known[item])
        return max((self._chance(t, at) for t in traces), default=0.0)

    def _first_rung_known(self, card: str) -> _Trace | None:
        parsed = Card.parse(card)
        if parsed.rung != "recognize":
            return None
        return next((self._known[i] for i in parsed.items if i in self._known), None)

    def _half_life(self, key: str, typical: float) -> float:
        spread = random.Random(f"{self.learner.seed}:{key}").gauss(0, HALF_LIFE_SPREAD)
        return typical * 2**spread

    @staticmethod
    def _chance(trace: _Trace, at: datetime) -> float:
        elapsed = (at - trace.seen) / timedelta(days=1)
        return 2 ** (-elapsed / trace.half_life)

    def _study_time(self) -> datetime:
        return datetime.combine(self.day, time(STUDY_HOUR), tzinfo=self.settings.zone)

    def _apply(self, at: datetime, payloads: list[Payload]) -> datetime:
        events: list[Event] = []
        for payload in payloads:
            events.append(Event(f"{self.learner.name}-{len(self.events)}", at, "sim", payload))
            self.events.append(events[-1])
            at += ANSWER_TIME
        self.state = advance(self.state, events, self.settings, self.ranking.gaps.keys())
        return at
