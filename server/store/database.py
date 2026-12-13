"""The user database: SQLite in WAL mode, migrated by numbered SQL files (011); and the
connections of the server's threads, which never share one."""

import sqlite3
import threading
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS = Path(__file__).parent / "migrations"
BUSY_TIMEOUT_MS = 5000


def open_database(path: Path) -> sqlite3.Connection:
    """A connection to the user database, created or migrated first where it needs to be."""
    path.parent.mkdir(parents=True, exist_ok=True)
    db = connect(path)
    db.execute("PRAGMA journal_mode = WAL")
    _migrate(db)
    return db


def connect(path: Path) -> sqlite3.Connection:
    """A connection to the user database as it is; `open_database` creates and migrates it."""
    db = sqlite3.connect(path, autocommit=True)
    db.execute(f"PRAGMA busy_timeout = {BUSY_TIMEOUT_MS}")
    db.execute("PRAGMA foreign_keys = ON")
    return db


class _Local(threading.local):
    db: sqlite3.Connection | None = None


def per_thread(opener: Callable[[], sqlite3.Connection]) -> Callable[[], sqlite3.Connection]:
    """The calling thread's own connection, made on its first call: SQLite fails when two
    threads use one connection at once. Once a thread ends, Python closes its connection when it
    next collects garbage."""
    local = _Local()

    def connection() -> sqlite3.Connection:
        if local.db is None:
            local.db = opener()
        return local.db

    return connection


@contextmanager
def transaction(db: sqlite3.Connection) -> Generator[sqlite3.Connection]:
    """All the writes inside take effect together or not at all."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield db
    except BaseException:
        db.execute("ROLLBACK")
        raise
    db.execute("COMMIT")


def _migrate(db: sqlite3.Connection) -> None:
    (version,) = db.execute("PRAGMA user_version").fetchone()
    for script in sorted(MIGRATIONS.glob("*.sql")):
        number = int(script.stem)
        if number > version:
            sql = script.read_text(encoding="utf-8")
            db.executescript(f"BEGIN; {sql} PRAGMA user_version = {number}; COMMIT;")
