"""How far a learner has come (005): how much of real text they know, and the reviews and the rest
of the work, on every study day since their first here."""

import sqlite3
from collections.abc import Callable, Generator, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import date
from functools import cache, cached_property
from hashlib import blake2b
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

import core
from api.coverage import Coverage, Kind, Sample
from api.learners import A_DAY, NAME_SIZE, DayEnded, Kept
from api.library import Library
from api.server import Server
from api.settings import core_settings, learner_settings
from api.study import Day
from api.work import Work
from core.days import end_of, study_day
from core.plan import Plan, Situation
from core.settings import Settings
from store.pack import read_built
from store.progress import has_day, read_days, write_days

# A break the learner is told what became of, and for how many days they are told once back.
A_LONG_BREAK = 14
TOLD_FOR = 7
# Under so many lines in all, hardly a line moves from one day to the next, and the words do.
FEW_LINES = 10
# So many lines where only the grammar is missing are worth saying so.
ONLY_GRAMMAR = 5
DECIMALS = 2

# What is counted of a day is what was done, whatever was planned.
NO_PLAN = Plan((), (), (), (), (), (), {})


class StudyDay(BaseModel):
    """A study day as it ended, or as today stands."""

    day: date
    # Of 100 lines, those the learner knows everything in, and those where one thing is missing.
    known: float
    one_missing: float
    # Counted as Today counts them: each review by its first answer.
    reviews: int
    missed: int
    new: int
    words_read: int


class KindCoverage(BaseModel):
    kind: Kind
    known: float
    one_missing: float


class AfterBreak(BaseModel):
    """Back from a long break: how many lines it left, counting both, and how many now."""

    kind: Literal["after-break"] = "after-break"
    days: int
    left: int
    now: int


class WordsOnly(BaseModel):
    """Hardly a line yet: of 100 words in them, those known."""

    kind: Literal["words"] = "words"
    known: int


class GrammarMissing(BaseModel):
    """Lines with every word known, in some of which the grammar is not."""

    kind: Literal["grammar-missing"] = "grammar-missing"
    lines: int


type Remark = Annotated[AfterBreak | WordsOnly | GrammarMissing, Field(discriminator="kind")]


class Progress(BaseModel):
    # From the eve of the first day here until today; none before anything has been done here.
    days: list[StudyDay]
    kinds: list[KindCoverage]
    remark: Remark | None


@dataclass(frozen=True, slots=True)
class Ended:
    """A day that has ended and is not kept yet."""

    account: int
    day: date
    basis: str
    kept: Kept


class Days:
    """Works out what each day came to, once, and keeps it. That is done apart from the request
    the day was found to have ended in, which neither waits for it nor fails with it."""

    def __init__(self, db: Callable[[], sqlite3.Connection], library: Library) -> None:
        self._db = db
        self._library = library
        self._sample = Sample(library)
        self._ended: list[Ended] = []
        # One worker, so that of two histories of a day the one told of last is kept.
        self._worker = ThreadPoolExecutor(max_workers=1)

    @contextmanager
    def recording(self, account: int) -> Generator[DayEnded]:
        found: list[Ended] = []

        def ended(kept: Kept, first: date, until: date) -> None:
            basis = f"{self._rests_on(kept.settings)}/{kept.applied}"
            eve = first - A_DAY
            day = max(kept.day or eve, eve)
            while day < until:
                # While others wait to be written, one of them may be another history of this day.
                if self._ended or not has_day(self._db(), account, day, basis):
                    found.append(Ended(account, day, basis, kept))
                day += A_DAY

        yield ended
        if found:
            self._ended.extend(found)
            self._worker.submit(self._keep)

    def settled(self) -> None:
        """Returns once every day told of is kept."""
        self._worker.submit(self._keep).result()

    def _keep(self) -> None:
        """What fails to be written waits for the next time."""
        waiting = tuple(self._ended)
        if waiting:
            write_days(self._db(), ((e.account, e.day, e.basis, self._value(e)) for e in waiting))
            del self._ended[: len(waiting)]

    def _value(self, ended: Ended) -> str:
        return self.day(ended.kept, ended.day)[0].model_dump_json()

    def day(self, kept: Kept, day: date) -> tuple[StudyDay, Coverage]:
        """A day on which nothing happened that is not in what is kept."""
        ends = end_of(day, kept.settings)
        coverage = self._sample.coverage(kept.state, kept.settings, ends)
        counts = {
            "known": round(coverage.known.everything, DECIMALS),
            "one_missing": round(coverage.known.one_missing, DECIMALS),
        }
        # Before the first day here, all there is was brought along.
        if kept.first is None or day < kept.first:
            return StudyDay(day=day, **counts, reviews=0, missed=0, new=0, words_read=0), coverage
        work = Work(
            Day(
                NO_PLAN,
                kept.state,
                kept.settings,
                Situation(),
                ends,
                day,
                kept.morning(day),
                self._library,
            )
        )
        return StudyDay(
            day=day,
            **counts,
            reviews=len(work.answered["reviews"]),
            missed=len(work.missed["reviews"]),
            new=len(work.met),
            words_read=work.words_read,
        ), coverage

    def _rests_on(self, settings: Settings) -> str:
        """What every day's numbers rest on besides its events. A new library, or a change to how a
        state or a number is worked out, draws the whole past again and puts no step in it."""
        # What decides only which work a day holds, or how a page looks, moves no number.
        neutral = replace(
            settings, new_budget=0, grammar_cap=0, chosen_per_day=0, review_cap=0, readings="off"
        )
        return _named(f"{self._built}/{_rules()}/{neutral}".encode())

    @cached_property
    def _built(self) -> str:
        return read_built(self._library.db())


@cache
def _rules() -> str:
    """The code a state and a day's numbers are worked out by, as it is written."""
    here = Path(__file__).parent
    counting = (here / f"{name}.py" for name in ("coverage", "progress", "study", "work"))
    files = [*sorted(Path(core.__file__).parent.glob("*.py")), *counting]
    return _named(b"".join(file.read_bytes() for file in files))


def _named(content: bytes) -> str:
    return blake2b(content, digest_size=NAME_SIZE).hexdigest()


def routes(server: Server, days: Days, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/progress")

    @router.get("")
    def get(account: Annotated[int, Depends(signed_in)]) -> Progress:
        return progress(server, days, account)

    return router


def progress(server: Server, days: Days, account: int) -> Progress:
    settings = core_settings(learner_settings(server, account))
    today = study_day(server.clock(), settings)
    kept = server.learners.kept(account, settings, today)
    now, coverage = days.day(kept, today)
    kinds = [
        KindCoverage(
            kind=kind,
            known=round(known.everything, DECIMALS),
            one_missing=round(known.one_missing, DECIMALS),
        )
        for kind, known in coverage.kinds.items()
    ]
    if kept.first is None:
        return Progress(days=[], kinds=kinds, remark=None)

    days.settled()
    stored = read_days(server.db(), account, kept.first - A_DAY, today)
    found = [*map(StudyDay.model_validate_json, stored), now]
    return Progress(days=found, kinds=kinds, remark=_remark(found, coverage))


def _remark(days: Sequence[StudyDay], today: Coverage) -> Remark | None:
    """The one thing most worth saying of the numbers, where there is one."""
    after_break = _after_break(days)
    if after_break is not None:
        return after_break
    if _both(days[-1]) < FEW_LINES:
        words = _shown(today.words)
        return WordsOnly(known=words) if words else None
    lines = _shown(today.every_word)
    if lines - _shown(days[-1].known) >= ONLY_GRAMMAR:
        return GrammarMissing(lines=lines)
    return None


def _after_break(days: Sequence[StudyDay]) -> AfterBreak | None:
    """Where a break took lines away and some are back."""
    worked = [n for n, day in enumerate(days) if day.reviews or day.new or day.words_read]
    for last, back in pairwise(worked):
        away, since = back - last - 1, len(days) - back
        before, left, now = (_both(days[n]) for n in (last, back - 1, -1))
        if away >= A_LONG_BREAK and since <= TOLD_FOR and left < min(before, now):
            return AfterBreak(days=away, left=left, now=now)
    return None


def _both(day: StudyDay) -> int:
    """The two numbers as the page shows them, added."""
    return _shown(day.known) + _shown(day.one_missing)


def _shown(number: float) -> int:
    """A half goes up, as it does in the web app."""
    return int(number + 0.5)
