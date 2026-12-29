"""A learner's Renshuu history, fetched through its API and replayed as our events (013).

`uv run python -m integrations.renshuu fetch` saves it, with the read-only key in the environment;
`... import EMAIL` adds it to that account's history; `... mend EMAIL` puts right an account that
was filled when words shown in kana were still filed under a kanji spelling; `... report` shows what
it amounts to."""

import os
import sqlite3
import sys
import urllib.request
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

import console
from core.cards import Card
from core.events import Event, Introduced, Retracted, Reviewed
from core.pack import Word
from core.settings import Settings
from core.state import derive
from core.unknowns import unknowns
from core.values import values
from integrations.wordlist import match
from langs.ja.analyser import is_kana
from langs.ja.content import rows
from store.accounts import account_by_email
from store.database import open_database
from store.events import append, history
from store.pack import read_pack, read_words
from store.paths import CONTENT, DATA, PACK, USERS

API = "https://api.renshuu.org/v1"
KEY_VARIABLE = "read_only_renshuu"
TERM_TYPES = ("vocab", "kanji", "grammar")
DUMP = DATA / "renshuu"
GRAMMAR_MAP = CONTENT / "renshuu-grammar.tsv"
ORIGIN = "renshuu"
# Renshuu records the day of an answer, not the time. Noon UTC falls on the same study day in
# most time zones.
ANSWER_HOUR = 12

# Renshuu's study vectors by the rung they exercise, and whether in the word's kanji spelling.
# Kana > Kanji and Writing test writing, which no rung covers; their history stays in the dump.
VECTOR_RUNGS: dict[str, tuple[str, bool]] = {
    "Kanji > Kana": ("recognize", True),
    "Kanji > Meaning": ("recognize", True),
    "Kana > Meaning": ("recognize", False),
    "Listening": ("listen", False),
    "Accent": ("pitch", False),
    "Meaning > Kana": ("cloze", False),
    "Meaning > Kanji": ("cloze", False),
}


class _Answer(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    day: str = Field(alias="date")
    correct: Literal["yes", "no"]


class _Vector(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    answers: tuple[_Answer, ...] = Field(default=(), alias="study_history")


class _Progress(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    introduced: str | None = Field(default=None, alias="introduced_date")
    vectors: dict[str, _Vector] = Field(default_factory=dict[str, _Vector], alias="study_vectors")


class RenshuuWord(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    entry: str | None = Field(alias="edict_ent")
    spelling: str = Field(default="", alias="kanji_full")
    reading: str = Field(alias="hiragana_full")
    progress: _Progress | None = Field(default=None, alias="user_data")


class RenshuuGrammar(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    id: int
    title: str = Field(alias="title_japanese")
    progress: _Progress | None = Field(default=None, alias="user_data")


class _GrammarContents(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    points: tuple[RenshuuGrammar, ...] = Field(default=(), alias="terms")


class _GrammarPage(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    contents: _GrammarContents


class _Contents(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    pages: int = Field(alias="total_pg")
    words: tuple[RenshuuWord, ...] = Field(default=(), alias="terms")


class _Page(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    contents: _Contents


class _Pages(BaseModel):
    pages: int = Field(alias="total_pg")


class _PageCount(BaseModel):
    contents: _Pages


@dataclass(frozen=True, slots=True)
class Imported:
    events: list[Event]
    # Renshuu terms with nothing to map to here.
    unmatched: list[str]


def fetch(key: str, dump: Path) -> None:
    """Save every page of the learner's studied terms, with full answer history."""
    dump.mkdir(parents=True, exist_ok=True)
    for term_type in TERM_TYPES:
        page, pages = 1, 1
        while page <= pages:
            url = f"{API}/list/all/{term_type}?pg={page}&history=full"
            request = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
            with urllib.request.urlopen(request) as response:
                body: bytes = response.read()
            (dump / f"{term_type}-{page}.json").write_bytes(body)
            pages = _PageCount.model_validate_json(body).contents.pages
            page += 1


def read_words_dump(dump: Path) -> list[RenshuuWord]:
    pages = sorted(dump.glob("vocab-*.json"))
    return [w for p in pages for w in _Page.model_validate_json(p.read_bytes()).contents.words]


def read_grammar_dump(dump: Path) -> list[RenshuuGrammar]:
    pages = sorted(dump.glob("grammar-*.json"))
    return [
        g for p in pages for g in _GrammarPage.model_validate_json(p.read_bytes()).contents.points
    ]


def read_grammar_map(path: Path) -> dict[int, tuple[str, ...]]:
    return {int(term): tuple(exercised.split()) for term, _, exercised in rows(path)}


class _History:
    """Introductions and answers gathered from several terms. Per card and day one review,
    failed if any answer that day was wrong; event ids are fixed, so importing again adds
    nothing."""

    def __init__(self) -> None:
        self.introduced: dict[str, str] = {}
        self.passed: dict[tuple[str, str], bool] = {}

    def introduce(self, item: str, day: str) -> None:
        self.introduced[item] = min(day, self.introduced.get(item, day))

    def answer(self, card: str, day: str, correct: bool) -> None:
        self.passed[card, day] = self.passed.get((card, day), True) and correct

    def events(self) -> list[Event]:
        events = [
            Event(f"{ORIGIN}/{item}", _at(day), ORIGIN, Introduced(item, "import"))
            for item, day in self.introduced.items()
        ]
        events += [
            Event(f"{ORIGIN}/{card}/{day}", _at(day), ORIGIN, Reviewed(card, passed, "import"))
            for (card, day), passed in self.passed.items()
        ]
        return events


def replay(words: Iterable[RenshuuWord], known: Mapping[str, Word]) -> Imported:
    """Each word's introduction, and its answers as reviews of the cards they exercise."""
    history = _History()
    unmatched: list[str] = []
    for renshuu_word in words:
        item = _item(renshuu_word, known)
        if item is None:
            unmatched.append(renshuu_word.spelling or renshuu_word.reading)
            continue
        progress = renshuu_word.progress
        if progress is None:
            continue
        if progress.introduced:
            history.introduce(item, progress.introduced)

        spelling = _spelling(renshuu_word, known[item])
        for name, vector in progress.vectors.items():
            if name not in VECTOR_RUNGS:
                continue
            rung, in_kanji = VECTOR_RUNGS[name]
            card = Card((item,), spelling if in_kanji else None, rung).id
            for answer in vector.answers:
                history.answer(card, answer.day, answer.correct == "yes")
    return Imported(history.events(), unmatched)


def replay_grammar(
    points: Iterable[RenshuuGrammar], exercised: Mapping[int, Sequence[str]]
) -> Imported:
    """Each grammar point introduces what it exercises here, and its answers become reviews of
    those cards. A Renshuu point may exercise several items, and several points one card."""
    history = _History()
    unmatched: list[str] = []
    for point in points:
        targets = exercised.get(point.id)
        if targets is None:
            unmatched.append(point.title)
            continue
        if point.progress is None:
            continue
        answers = [a for vector in point.progress.vectors.values() for a in vector.answers]
        for target in targets:
            card = Card.parse(target) if "/" in target else None
            if point.progress.introduced:
                history.introduce(card.items[0] if card else target, point.progress.introduced)
            if card is not None:
                for answer in answers:
                    history.answer(target, answer.day, answer.correct == "yes")
    return Imported(history.events(), unmatched)


def _item(renshuu_word: RenshuuWord, known: Mapping[str, Word]) -> str | None:
    if renshuu_word.entry is not None:
        item = f"w:{renshuu_word.entry}"
        return item if item in known else None
    # Renshuu files a few する verbs as words of their own; the dictionary has the noun.
    wanted = [(renshuu_word.spelling or renshuu_word.reading, renshuu_word.reading)]
    found = match(wanted, known.values(), frequency={})
    ids = [*found.known.values(), *(ids[0] for ids in found.guessed.values())]
    return ids[0] if ids else None


def _spelling(renshuu_word: RenshuuWord, word: Word) -> str | None:
    """The kanji spelling Renshuu showed, or the dictionary's first where it lacks that one; none
    for a word shown in kana, whatever kanji the dictionary has for it (屹度 for きっと)."""
    if renshuu_word.spelling in word.spellings:
        return renshuu_word.spelling
    if is_kana(renshuu_word.spelling) or not word.spellings:
        return None
    return word.spellings[0]


def _at(day: str) -> datetime:
    year, month, number = map(int, day.split("/"))
    return datetime(year, month, number, ANSWER_HOUR, tzinfo=UTC)


def replay_dump(dump: Path, words: Iterable[Word]) -> list[Event]:
    """The saved history of words and grammar points as events, naming what found nothing here."""
    renshuu_words = read_words_dump(dump)
    imported = replay(renshuu_words, {w.id: w for w in words})
    print(f"{len(renshuu_words)} words, {len(imported.unmatched)} not in the dictionary")
    if imported.unmatched:
        print("  not found:", ", ".join(imported.unmatched))

    points = read_grammar_dump(dump)
    grammar = replay_grammar(points, read_grammar_map(GRAMMAR_MAP))
    print(f"{len(points)} grammar points, {len(grammar.unmatched)} not mapped")
    if grammar.unmatched:
        print("  not mapped:", ", ".join(grammar.unmatched))
    return imported.events + grammar.events


def add_history(
    db: sqlite3.Connection, email: str, events: list[Event], now: datetime
) -> int | None:
    """How many of the events the account did not have yet, or None when no account has the
    email."""
    account = account_by_email(db, email)
    if account is None:
        return None
    return append(db, account, events, now)


def refiled(
    words: Iterable[RenshuuWord], known: Mapping[str, Word], held: Iterable[Event], now: datetime
) -> list[Event]:
    """What puts right the answers an earlier import filed under a kanji spelling of a word that
    Renshuu shows in kana (更に for さらに): a retraction of each, and the day's answer under the
    word in kana. What was answered here in that spelling stays."""
    words, held = [*words], [*held]
    items = ((_item(word, known), word) for word in words)
    in_kana = {i for i, word in items if i is not None and _spelling(word, known[i]) is None}
    replayed = {event.id for event in replay(words, known).events}
    undone = {event.payload.event for event in held if isinstance(event.payload, Retracted)}
    imported = {
        event.id: (event.at, event.payload)
        for event in held
        if event.origin == ORIGIN and event.id not in undone and isinstance(event.payload, Reviewed)
    }

    # By the id the day's answer in kana has in an import.
    misfiled: dict[str, list[str]] = defaultdict(list)
    for id, (_, answer) in imported.items():
        card = Card.parse(answer.card)
        if card.spelling is not None and card.items[0] in in_kana and id not in replayed:
            kana = Card(card.items, None, card.rung)
            misfiled[id.replace(f"/{card.id}/", f"/{kana.id}/")].append(id)

    def retracted(id: str) -> Event:
        return Event(f"{ORIGIN}/retracted/{id}", now, ORIGIN, Retracted(id))

    events: list[Event] = []
    for id, wrong in misfiled.items():
        events += map(retracted, wrong)
        at, answer = imported[wrong[0]]
        kana = Card(Card.parse(answer.card).items, None, Card.parse(answer.card).rung).id
        # A day with any wrong answer is a miss, as in an import.
        passed = all(imported[each][1].passed for each in wrong)
        if id in imported:
            if passed or not imported[id][1].passed:
                continue
            events.append(retracted(id))
            id = id.replace(f"{ORIGIN}/", f"{ORIGIN}/refiled/", 1)
        events.append(Event(id, at, ORIGIN, Reviewed(kana, passed, "import")))
    return events


def mend(users: Path, email: str, dump: Path, words: Iterable[Word], now: datetime) -> str:
    """Refiles an account's answers, after copying the database beside itself; says what it did."""
    db = open_database(users)
    account = account_by_email(db, email)
    if account is None:
        sys.exit(f"no account has {email}")
    renshuu_words = read_words_dump(dump)
    if not renshuu_words:
        sys.exit(f"no words from Renshuu in {dump}, so there is nothing to go by")
    copy = users.with_name(f"{users.stem}-before-mending-{now:%Y%m%d-%H%M%S}{users.suffix}")
    with closing(sqlite3.connect(copy)) as kept:
        db.backup(kept)

    held = [event for _, event in history(db, account)]
    events = refiled(renshuu_words, {word.id: word for word in words}, held, now)
    append(db, account, events, now)
    moved = sum(isinstance(event.payload, Retracted) for event in events)
    return f"copied to {copy.name}; {moved} answers put right"


def report(dump: Path) -> None:
    pack = read_pack(PACK)
    events = replay_dump(dump, read_words(PACK))

    reviews = [e.payload for e in events if isinstance(e.payload, Reviewed)]
    rungs = Counter(Card.parse(review.card).rung for review in reviews)
    print(f"{len(reviews)} reviews by rung:", ", ".join(f"{r} {n}" for r, n in rungs.most_common()))

    settings = Settings()
    state = derive(events, settings)
    now = datetime.now(UTC)
    overdue = sum(card.memory.due < now for card in state.cards.values())
    print(f"{len(state.cards)} cards, {overdue} due now")

    # An import marks nothing known, so no word needs the spelling it is taught in.
    per_passage = unknowns(values(state, pack, {}, settings, now, "reading").counted, pack)
    print(f"passages fully known: {np.mean(per_passage < 0.5):.1%}")
    print(f"passages with one unknown: {np.mean((per_passage >= 0.5) & (per_passage < 1.5)):.1%}")


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case ["fetch"]:
            key = os.environ.get(KEY_VARIABLE)
            if not key:
                sys.exit(f"set {KEY_VARIABLE} to the read-only Renshuu API key first")
            fetch(key, DUMP)
        case ["import", email]:
            events = replay_dump(DUMP, read_words(PACK))
            added = add_history(open_database(USERS), email, events, datetime.now(UTC))
            if added is None:
                sys.exit(f"no account has {email}; make one with python -m api.accounts")
            print(f"{added} events added, {len(events) - added} already there")
        case ["mend", email]:
            print(mend(USERS, email, DUMP, read_words(PACK), datetime.now(UTC)))
        case ["report"]:
            report(DUMP)
        case _:
            sys.exit("usage: python -m integrations.renshuu fetch|import EMAIL|mend EMAIL|report")
