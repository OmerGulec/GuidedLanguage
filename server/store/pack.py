import json
import re
import sqlite3
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from core.pack import (
    Column,
    GrammarItem,
    Occurrence,
    Pack,
    Passage,
    Source,
    Text,
    Word,
    in_latin_letters,
)

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE sources (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, license TEXT NOT NULL, display TEXT NOT NULL,
    link TEXT NOT NULL
);
CREATE TABLE words (
    id TEXT PRIMARY KEY, spellings TEXT NOT NULL, readings TEXT NOT NULL, glosses TEXT NOT NULL,
    common INTEGER NOT NULL, role TEXT NOT NULL
);
CREATE TABLE passages (
    id TEXT PRIMARY KEY, source TEXT NOT NULL REFERENCES sources,
    position INTEGER NOT NULL, text TEXT NOT NULL
);
CREATE TABLE texts (
    id TEXT PRIMARY KEY, source TEXT NOT NULL REFERENCES sources, position INTEGER NOT NULL,
    written TEXT, register TEXT
);
CREATE TABLE lines (
    text TEXT NOT NULL REFERENCES texts, number INTEGER NOT NULL,
    passage TEXT NOT NULL REFERENCES passages, speaker TEXT NOT NULL,
    PRIMARY KEY (text, number)
);
CREATE INDEX lines_by_passage ON lines (passage);
CREATE TABLE line_translations (
    text TEXT NOT NULL, number INTEGER NOT NULL, english TEXT NOT NULL,
    PRIMARY KEY (text, number), FOREIGN KEY (text, number) REFERENCES lines
);
CREATE TABLE grammar (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, prerequisites TEXT NOT NULL, nuance INTEGER NOT NULL,
    position INTEGER
);
CREATE TABLE occurrences (
    passage TEXT NOT NULL REFERENCES passages, item TEXT NOT NULL, spelling TEXT NOT NULL,
    phonetic INTEGER NOT NULL, start INTEGER NOT NULL, end INTEGER NOT NULL,
    probability REAL NOT NULL
);
CREATE INDEX occurrences_by_item ON occurrences (item);
CREATE INDEX occurrences_by_passage ON occurrences (passage);
CREATE TABLE translations (passage TEXT PRIMARY KEY REFERENCES passages, text TEXT NOT NULL);
CREATE TABLE senses (word TEXT PRIMARY KEY REFERENCES words, glosses TEXT NOT NULL);
CREATE TABLE ruby (
    passage TEXT NOT NULL REFERENCES passages, start INTEGER NOT NULL, end INTEGER NOT NULL,
    kana TEXT NOT NULL, item TEXT, spelling TEXT
);
CREATE INDEX ruby_by_passage ON ruby (passage);
CREATE TABLE names (
    passage TEXT NOT NULL REFERENCES passages, start INTEGER NOT NULL, end INTEGER NOT NULL,
    reading TEXT NOT NULL
);
CREATE INDEX names_by_passage ON names (passage);
CREATE TABLE page_ruby (
    text TEXT NOT NULL, start INTEGER NOT NULL, end INTEGER NOT NULL, kana TEXT NOT NULL,
    item TEXT, spelling TEXT
);
CREATE INDEX page_ruby_by_text ON page_ruby (text);
CREATE TABLE pages (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, name TEXT NOT NULL, written TEXT, label TEXT,
    form TEXT, key TEXT, body TEXT NOT NULL, examples TEXT NOT NULL
);
"""

# The texts the app may offer: a learner who is stuck on a line can always see its English.
OFFERED = """
SELECT t.id FROM texts t JOIN sources s ON s.id = t.source
WHERE s.display != 'analysis' AND (SELECT count(*) FROM lines l WHERE l.text = t.id)
    = (SELECT count(*) FROM line_translations e WHERE e.text = t.id)
"""

# Room for a whole pack, in KiB.
WRITING_CACHE = 2_000_000


def open_unfinished(path: Path) -> sqlite3.Connection:
    """A pack being written. Passage ids are hashes, so its indexes fill in no order: kept in
    memory, each page is written once, where a small cache writes it again and again, for an hour
    on a USB stick. It needs no journal, since a pack that fails is thrown away."""
    db = sqlite3.connect(path)
    db.execute(f"PRAGMA cache_size = -{WRITING_CACHE}")
    db.execute("PRAGMA journal_mode = OFF")
    db.execute("PRAGMA synchronous = OFF")
    return db


def write_pack(
    path: Path,
    meta: Mapping[str, str],
    sources: Iterable[Source],
    words: Iterable[Word],
    grammar: Iterable[GrammarItem],
    passages: Iterable[Passage],
    occurrences: Iterable[Occurrence],
    texts: Iterable[Text] = (),
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    with open_unfinished(path) as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO meta VALUES (?, ?)", meta.items())
        db.executemany(
            "INSERT INTO sources VALUES (?, ?, ?, ?, ?)",
            ((s.id, s.name, s.license, s.display, s.link) for s in sources),
        )
        db.executemany(
            "INSERT INTO words VALUES (?, ?, ?, ?, ?, ?)",
            (
                (w.id, _json(w.spellings), _json(w.readings), _json(w.glosses), w.common, w.role)
                for w in words
            ),
        )
        db.executemany(
            "INSERT INTO grammar VALUES (?, ?, ?, ?, ?)",
            ((g.id, g.kind, _json(g.prerequisites), g.nuance, g.position) for g in grammar),
        )
        db.executemany(
            "INSERT INTO passages VALUES (?, ?, ?, ?)",
            ((p.id, p.source, p.position, p.text) for p in passages),
        )
        db.executemany(
            "INSERT INTO occurrences VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                (o.passage, o.item, o.spelling, o.phonetic, o.start, o.end, o.probability)
                for o in occurrences
            ),
        )
        for text in texts:
            written = None if text.written is None else text.written.isoformat()
            db.execute(
                "INSERT INTO texts VALUES (?, ?, ?, ?, ?)",
                (text.id, text.source, text.position, written, text.register),
            )
            db.executemany(
                "INSERT INTO lines VALUES (?, ?, ?, ?)",
                ((text.id, n, line.passage, line.speaker) for n, line in enumerate(text.lines)),
            )
    db.close()


def sample_pack(source: Path, target: Path, every: int, texts: Iterable[str]) -> None:
    """Copy every n-th passage that stands alone in a pack, and the named texts whole, with
    their occurrences and the items they use."""
    target.unlink(missing_ok=True)
    with closing(sqlite3.connect(target)) as db:
        db.executescript(SCHEMA)
        db.execute("CREATE TEMPORARY TABLE whole (text TEXT PRIMARY KEY)")
        db.executemany("INSERT INTO whole VALUES (?)", ((text,) for text in texts))
        db.execute("ATTACH DATABASE ? AS source", (str(source),))
        db.executescript(f"""
            INSERT INTO meta SELECT * FROM source.meta;
            INSERT INTO sources SELECT * FROM source.sources;
            INSERT INTO passages SELECT * FROM source.passages
                WHERE rowid % {every} = 0 AND id NOT IN (SELECT passage FROM source.lines)
                OR id IN (SELECT passage FROM source.lines WHERE text IN (SELECT text FROM whole));
            INSERT INTO occurrences SELECT * FROM source.occurrences
                WHERE passage IN (SELECT id FROM passages);
            INSERT INTO words SELECT * FROM source.words
                WHERE id IN (SELECT item FROM occurrences);
            INSERT INTO grammar SELECT * FROM source.grammar;
            INSERT INTO translations SELECT * FROM source.translations
                WHERE passage IN (SELECT id FROM passages);
            INSERT INTO lines SELECT * FROM source.lines WHERE text IN (SELECT text FROM whole);
            INSERT INTO texts SELECT * FROM source.texts WHERE id IN (SELECT text FROM lines);
            INSERT INTO line_translations SELECT * FROM source.line_translations
                WHERE (text, number) IN (SELECT text, number FROM lines);
            INSERT INTO senses SELECT * FROM source.senses WHERE word IN (SELECT id FROM words);
            INSERT INTO pages SELECT * FROM source.pages;
            INSERT INTO ruby SELECT * FROM source.ruby WHERE passage IN (SELECT id FROM passages);
            INSERT INTO names SELECT * FROM source.names WHERE passage IN (SELECT id FROM passages);
            INSERT INTO page_ruby SELECT * FROM source.page_ruby;
        """)
        db.commit()
        db.execute("DETACH DATABASE source")
        db.execute("VACUUM")


def read_built(db: sqlite3.Connection) -> str:
    """When the pack was built, which tells it from any other."""
    (built,) = db.execute("SELECT value FROM meta WHERE key = 'built'").fetchone()
    return built


def read_words(path: Path) -> list[Word]:
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute(
            "SELECT id, spellings, readings, glosses, common, role FROM words"
        ).fetchall()
    return [
        Word(
            id,
            tuple(json.loads(spellings)),
            tuple(json.loads(readings)),
            tuple(json.loads(glosses)),
            bool(common),
            role,
        )
        for id, spellings, readings, glosses, common, role in rows
    ]


def read_passages(path: Path) -> list[Passage]:
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute("SELECT id, source, position, text FROM passages ORDER BY rowid")
        return [Passage(id, source, position, text) for id, source, position, text in rows]


@dataclass(frozen=True, slots=True)
class UnsettledForm:
    """A form in a passage that may have more than one use: what a label settles (006)."""

    passage: str
    start: int
    end: int
    uses: tuple[str, ...]


def read_unsettled_forms(path: Path) -> list[UnsettledForm]:
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute(
            "SELECT passage, start, end, group_concat(item, ' ') FROM occurrences"
            " WHERE item IN (SELECT id FROM grammar)"
            " GROUP BY passage, start, end HAVING COUNT(*) > 1 ORDER BY passage, start"
        ).fetchall()
    return [UnsettledForm(p, s, e, tuple(sorted(uses.split()))) for p, s, e, uses in rows]


def read_grammar(path: Path) -> dict[str, GrammarItem]:
    with closing(sqlite3.connect(path)) as db:
        return _grammar(db)


def read_words_with_a_meaning(path: Path) -> frozenset[str]:
    """Every word of the dictionary, whether or not a passage holds it, that says what it means."""
    with closing(sqlite3.connect(path)) as db:
        return frozenset(id for (id,) in db.execute("SELECT id FROM words WHERE glosses != '[]'"))


def read_eligible(path: Path) -> NDArray[np.bool_]:
    """Per passage, in the pack's order: whether the app may show it, being translated and
    allowed by its source's display policy (011)."""
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute(
            "SELECT t.passage IS NOT NULL AND s.display != 'analysis' FROM passages p"
            " JOIN sources s ON s.id = p.source LEFT JOIN translations t ON t.passage = p.id"
            " ORDER BY p.rowid"
        ).fetchall()
    return np.array([bool(shown) for (shown,) in rows], dtype=np.bool_)


def read_pack(path: Path) -> Pack:
    with closing(sqlite3.connect(path)) as db:
        sources = [row[0] for row in db.execute("SELECT id FROM sources ORDER BY id")]
        passages = db.execute("SELECT id, source FROM passages ORDER BY rowid").fetchall()
        appearances = db.execute(
            "SELECT passage, item, CASE WHEN phonetic THEN NULL ELSE spelling END AS written,"
            " MAX(probability) FROM occurrences GROUP BY passage, item, written"
        ).fetchall()
        # A form with several possible uses is one span with an occurrence for each use.
        spans = db.execute(
            "SELECT passage, COUNT(*) FROM (SELECT DISTINCT passage, start, end FROM occurrences)"
            " GROUP BY passage"
        ).fetchall()
        grammar = _grammar(db)
        lines = db.execute("SELECT text, passage FROM lines ORDER BY text, number").fetchall()
        text_source = dict(db.execute("SELECT id, source FROM texts").fetchall())
        offered = {text for (text,) in db.execute(OFFERED)}
        unlisted = frozenset(i for (i,) in db.execute("SELECT id FROM words WHERE glosses = '[]'"))
        english = dict(db.execute("SELECT passage, text FROM translations").fetchall())
        glosses = {
            id: json.loads(glosses) for id, glosses in db.execute("SELECT id, glosses FROM words")
        }

    source_index = {source: i for i, source in enumerate(sources)}
    passage_index = {passage: i for i, (passage, _) in enumerate(passages)}
    column_index: dict[Column, int] = {}
    appearance_columns = [
        column_index.setdefault(Column(item, spelling), len(column_index))
        for _, item, spelling, _ in appearances
    ]

    texts, text_lines, text_starts = _texts(
        [(text, passage_index[passage]) for text, passage in lines]
    )
    appearance_passage_numbers = np.array(
        [passage_index[passage] for passage, _, _, _ in appearances], dtype=np.int32
    )
    appearance_column_numbers = np.array(appearance_columns, dtype=np.int32)
    words = np.zeros(len(passages), dtype=np.int32)
    for passage, count in spans:
        words[passage_index[passage]] = count
    return Pack(
        passages=tuple(passage for passage, _ in passages),
        passage_index=passage_index,
        sources=tuple(sources),
        passage_sources=np.array([source_index[source] for _, source in passages], dtype=np.int32),
        passage_words=words,
        columns=tuple(column_index),
        appearance_passages=appearance_passage_numbers,
        appearance_columns=appearance_column_numbers,
        appearance_probabilities=np.array([p for *_, p in appearances], dtype=np.float64),
        appearance_said=_said(
            appearance_passage_numbers,
            appearance_column_numbers,
            [english.get(passage) for passage, _ in passages],
            [glosses.get(column.item) for column in column_index],
        ),
        grammar=grammar,
        texts=texts,
        text_sources=np.array([source_index[text_source[t]] for t in texts], dtype=np.int32),
        text_lines=text_lines,
        text_starts=text_starts,
        text_offered=np.array([text in offered for text in texts], dtype=np.bool_),
        unlisted=unlisted,
        latin=frozenset(
            column
            for column in column_index
            if column.spelling is not None and in_latin_letters(column.spelling)
        ),
    )


def _texts(
    lines: list[tuple[str, int]],
) -> tuple[tuple[str, ...], NDArray[np.int32], NDArray[np.int32]]:
    """Texts in order, their lines' passages one after another, and where each text starts."""
    per_text = Counter(text for text, _ in lines)
    texts = tuple(per_text)
    starts = np.cumsum([0] + [per_text[t] for t in texts], dtype=np.int32)
    return texts, np.array([passage for _, passage in lines], dtype=np.int32), starts


def _said(
    passages: NDArray[np.int32],
    columns: NDArray[np.int32],
    english: Sequence[str | None],
    glosses: Sequence[Sequence[str] | None],
) -> NDArray[np.bool_]:
    """Per appearance, whether its passage's English uses a word of the item's meanings. True where
    nothing can tell: of grammar, given no glosses, of a meaning of empty words alone, and of a
    passage without English."""
    said = np.ones(len(passages), dtype=np.bool_)
    judged = np.flatnonzero(
        np.array([text is not None for text in english], dtype=np.bool_)[passages]
        & np.array([meant is not None for meant in glosses], dtype=np.bool_)[columns]
    )
    terms: dict[int, frozenset[str]] = {}
    meanings: dict[int, frozenset[str]] = {}
    rows: list[int] = judged.tolist()
    in_passages: list[int] = passages[judged].tolist()
    in_columns: list[int] = columns[judged].tolist()
    for row, passage, column in zip(rows, in_passages, in_columns, strict=True):
        if passage not in terms:
            terms[passage] = _terms(english[passage] or "")
        if column not in meanings:
            meanings[column] = _terms(" ".join(glosses[column] or ()))
        said[row] = not meanings[column] or not meanings[column].isdisjoint(terms[passage])
    return said


def _terms(english: str) -> frozenset[str]:
    """The words of an English text that carry meaning, each without its ending: "went" and "go"
    stay apart, "swims" and "swimming" meet."""
    words = re.findall(r"[a-z]+", english.lower())
    return frozenset(_stem(word) for word in words if word not in _EMPTY)


def _stem(word: str) -> str:
    if word.endswith(("ies", "ied")) and len(word) > len("ies") + 1:
        return word[:-3] + "y"
    for ending in _ENDINGS:
        if word.endswith(ending) and len(word) - len(ending) >= _SHORTEST_STEM:
            return word[: -len(ending)]
    return word


# Words that name no meaning, and endings that change none.
_EMPTY = frozenset({"a", "an", "the", "of", "to", "be", "is", "it", "s"})
_ENDINGS = ("ing", "ed", "es", "s")
_SHORTEST_STEM = 3


def _grammar(db: sqlite3.Connection) -> dict[str, GrammarItem]:
    rows = db.execute("SELECT id, kind, prerequisites, nuance, position FROM grammar")
    return {
        id: GrammarItem(id, kind, tuple(json.loads(prerequisites)), bool(nuance), position)
        for id, kind, prerequisites, nuance, position in rows
    }


def _json(values: tuple[str, ...]) -> str:
    return json.dumps(values, ensure_ascii=False)
