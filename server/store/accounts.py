"""Accounts and their sign-in sessions (011)."""

import hashlib
import secrets
import sqlite3
from datetime import datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from store.database import transaction
from store.settings import write_settings

SESSION_LENGTH = timedelta(days=90)
TOKEN_BYTES = 32

_hasher = PasswordHasher()


def create_account(
    db: sqlite3.Connection, email: str, password: str, now: datetime, settings: str | None = None
) -> int | None:
    """The new account's id, or None when the email already has one. It is made with the settings
    given, or with none."""
    # Slow by design, so it comes before anybody else's writes have to wait.
    hashed = _hasher.hash(password)
    with transaction(db):
        try:
            cursor = db.execute(
                "INSERT INTO accounts (email, password, created) VALUES (?, ?, ?)",
                (_normal(email), hashed, now.isoformat()),
            )
        except sqlite3.IntegrityError:
            return None
        account = cursor.lastrowid
        assert account is not None
        if settings is not None:
            write_settings(db, account, settings)
    return account


def set_password(db: sqlite3.Connection, account: int, password: str) -> None:
    """Whoever was signed in with the old one is signed out."""
    hashed = _hasher.hash(password)
    with transaction(db):
        db.execute("UPDATE accounts SET password = ? WHERE id = ?", (hashed, account))
        db.execute("DELETE FROM sessions WHERE account = ?", (account,))


def account_by_email(db: sqlite3.Connection, email: str) -> int | None:
    row = db.execute("SELECT id FROM accounts WHERE email = ?", (_normal(email),)).fetchone()
    return None if row is None else row[0]


def every_account(db: sqlite3.Connection) -> list[int]:
    return [id for (id,) in db.execute("SELECT id FROM accounts ORDER BY id")]


def sign_in(db: sqlite3.Connection, email: str, password: str, now: datetime) -> str | None:
    """A new session's token, or None when the email or password is wrong."""
    row = db.execute(
        "SELECT id, password FROM accounts WHERE email = ?", (_normal(email),)
    ).fetchone()
    if row is None:
        return None
    account, stored = row
    try:
        _hasher.verify(stored, password)
    except VerificationError:
        return None
    return open_session(db, account, now)


def open_session(db: sqlite3.Connection, account: int, now: datetime) -> str:
    """The token of a new session, which signs its holder in to the account."""
    token = secrets.token_urlsafe(TOKEN_BYTES)
    db.execute(
        "INSERT INTO sessions VALUES (?, ?, ?)",
        (_digest(token), account, (now + SESSION_LENGTH).isoformat()),
    )
    return token


def account_of(db: sqlite3.Connection, token: str, now: datetime) -> int | None:
    row = db.execute(
        "SELECT account, expires FROM sessions WHERE token = ?", (_digest(token),)
    ).fetchone()
    if row is None or datetime.fromisoformat(row[1]) <= now:
        return None
    return row[0]


def sign_out(db: sqlite3.Connection, token: str) -> None:
    db.execute("DELETE FROM sessions WHERE token = ?", (_digest(token),))


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _normal(email: str) -> str:
    return email.strip().lower()
