"""What the learner reads from a pack and core never does: sources, translations, every sense of
a word, grammar pages, readings over kanji, and passages with their items for display."""

import json
import sqlite3
from collections.abc import Iterable, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from core.pack import Column, Occurrence, Passage, Source, Word


@dataclass(frozen=True, slots=True)
class Page:
    """A grammar item's page, or a form page (010)."""

    id: str
    kind: Literal["form", "use", "formation", "system"]
    name: str
    written: str | None
    label: str | None
    form: str | None
    key: str | None
    # What the learner reads; the lesson's examples are kept apart, as passages.
    body: str
    examples: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Ruby:
    """A reading printed over kanji at a span of a text, and the word it belongs to there, as the
    column its value is kept under; none for names and numbers."""

    start: int
    end: int
    kana: str
    word: Column | None


def write_texts(
    path: Path,
    translations: Mapping[str, str],
    senses: Mapping[str, Sequence[Sequence[str]]],
    pages: Iterable[Page],
    ruby: Mapping[str, Sequence[Ruby]],
    page_ruby: Mapping[str, Sequence[Ruby]],
) -> None:
    """Ruby is kept per passage, and per run of Japanese in the pages' text."""
    with closing(sqlite3.connect(path)) as db:
        db.executemany("INSERT INTO translations VALUES (?, ?)", translations.items())
        db.executemany(
            "INSERT INTO senses VALUES (?, ?)",
            ((word, json.dumps(glosses, ensure_ascii=False)) for word, glosses in senses.items()),
        )
        db.executemany(
            "INSERT INTO pages VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                (
                    p.id,
                    p.kind,
                    p.name,
                    p.written,
                    p.label,
                    p.form,
                    p.key,
                    p.body,
                    json.dumps(p.examples),
                )
                for p in pages
            ),
        )
        db.executemany(
            "INSERT INTO ruby VALUES (?, ?, ?, ?, ?, ?)",
            (_ruby_row(passage, r) for passage, found in ruby.items() for r in found),
        )
        db.executemany(
            "INSERT INTO page_ruby VALUES (?, ?, ?, ?, ?, ?)",
            (_ruby_row(text, r) for text, found in page_ruby.items() for r in found),
        )
        db.commit()


def _ruby_row(text: str, ruby: Ruby) -> tuple[str, int, int, str, str | None, str | None]:
    word = ruby.word
    if word is None:
        return text, ruby.start, ruby.end, ruby.kana, None, None
    return text, ruby.start, ruby.end, ruby.kana, word.item, word.spelling


def open_texts(path: Path) -> sqlite3.Connection:
    """One read-only connection, shared by the server's threads."""
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True, check_same_thread=False)


def read_sources(db: sqlite3.Connection) -> dict[str, Source]:
    return {row[0]: Source(*row) for row in db.execute("SELECT * FROM sources")}


def read_translation(db: sqlite3.Connection, passage: str) -> str | None:
    row = db.execute("SELECT text FROM translations WHERE passage = ?", (passage,)).fetchone()
    return None if row is None else row[0]


def read_senses(db: sqlite3.Connection, word: str) -> tuple[tuple[str, ...], ...]:
    row = db.execute("SELECT glosses FROM senses WHERE word = ?", (word,)).fetchone()
    return () if row is None else tuple(map(tuple, json.loads(row[0])))


def read_page(db: sqlite3.Connection, id: str) -> Page | None:
    row = db.execute("SELECT * FROM pages WHERE id = ?", (id,)).fetchone()
    if row is None:
        return None
    *fields, examples = row
    return Page(*fields, examples=tuple(json.loads(examples)))


def read_word(db: sqlite3.Connection, id: str) -> Word | None:
    row = db.execute(
        "SELECT spellings, readings, glosses, common FROM words WHERE id = ?", (id,)
    ).fetchone()
    if row is None:
        return None
    spellings, readings, glosses, common = row
    return Word(
        id,
        tuple(json.loads(spellings)),
        tuple(json.loads(readings)),
        tuple(json.loads(glosses)),
        bool(common),
    )


def read_passage(db: sqlite3.Connection, id: str) -> Passage | None:
    row = db.execute("SELECT * FROM passages WHERE id = ?", (id,)).fetchone()
    return None if row is None else Passage(*row)


def read_occurrences(db: sqlite3.Connection, passage: str) -> list[Occurrence]:
    """A passage's occurrences in reading order, every use a grammar form may have among them."""
    rows = db.execute(
        "SELECT * FROM occurrences WHERE passage = ? ORDER BY start, end", (passage,)
    ).fetchall()
    return [Occurrence(p, i, s, bool(ph), start, end, pr) for p, i, s, ph, start, end, pr in rows]


def read_ruby(db: sqlite3.Connection, passage: str) -> list[Ruby]:
    rows = db.execute(
        "SELECT start, end, kana, item, spelling FROM ruby WHERE passage = ? ORDER BY start",
        (passage,),
    ).fetchall()
    return [_ruby(*row) for row in rows]


def read_page_ruby(db: sqlite3.Connection, text: str) -> list[Ruby]:
    """The ruby of a run of Japanese in a page."""
    rows = db.execute(
        "SELECT start, end, kana, item, spelling FROM page_ruby WHERE text = ? ORDER BY start",
        (text,),
    ).fetchall()
    return [_ruby(*row) for row in rows]


def _ruby(start: int, end: int, kana: str, item: str | None, spelling: str | None) -> Ruby:
    return Ruby(start, end, kana, None if item is None else Column(item, spelling))
