"""The word lists learners pasted (014). A word of one is marked known like any other; the ids of
those events name the list, so that its words can be told from those marked one by one, and a list
taken back."""

import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import groupby
from uuid import uuid4

PREFIX = "word-list/"
# The first text that sorts after everything that starts with the prefix.
PAST_PREFIX = "word-list0"
# The marks of lists that still hold.
MARKS = (
    " FROM events WHERE account = :account AND id >= :first AND id < :past AND kind = 'Marked'"
    " AND id NOT IN (SELECT json_extract(payload, '$.event') FROM events"
    " WHERE account = :account AND kind = 'Retracted')"
)


@dataclass(frozen=True, slots=True)
class WordList:
    # What the ids of its marks start with; the word each is of follows.
    id: str
    at: datetime
    words: Sequence[str]


def new_list() -> str:
    return f"{PREFIX}{uuid4()}"


def mark_id(list: str, word: str) -> str:
    """The id of the event that marks a word of a list known."""
    return f"{list}/{word}"


def read_lists(db: sqlite3.Connection, account: int) -> list[WordList]:
    """An account's lists, the latest first, each with the words it marked known."""
    marks = db.execute(f"SELECT id, at{MARKS} ORDER BY id", _of(account)).fetchall()
    lists = [
        WordList(
            id,
            datetime.fromisoformat(of_list[0][1]),
            [mark.rsplit("/", 1)[1] for mark, _ in of_list],
        )
        for id, group in groupby(marks, lambda row: row[0].rsplit("/", 1)[0])
        if (of_list := list(group))
    ]
    return sorted(lists, key=lambda one: one.at, reverse=True)


def is_from_list(db: sqlite3.Connection, account: int, word: str) -> bool:
    row = db.execute(
        f"SELECT 1{MARKS} AND substr(id, -length(:word)) = :word LIMIT 1",
        {**_of(account), "word": f"/{word}"},
    ).fetchone()
    return row is not None


def _of(account: int) -> dict[str, int | str]:
    return {"account": account, "first": PREFIX, "past": PAST_PREFIX}
