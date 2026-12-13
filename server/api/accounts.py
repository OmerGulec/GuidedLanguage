"""Making an account: `uv run python -m api.accounts EMAIL` asks for its password twice. v1 has
no sign-up page."""

import sys
from collections.abc import Callable
from getpass import getpass

import console
from api.app import now
from store.accounts import create_account
from store.database import open_database
from store.paths import USERS


def new_password(ask: Callable[[str], str]) -> str | None:
    """The password, when typed twice the same; None when empty or the two differ. Nothing
    shows as it is typed, and an account has no way yet to change its password."""
    password = ask("Password: ")
    if not password or ask("Again: ") != password:
        return None
    return password


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case [email]:
            password = new_password(getpass)
            if password is None:
                raise SystemExit("no account made: the password was empty or the two differed")
            account = create_account(open_database(USERS), email, password, now())
            print("that email already has an account" if account is None else f"account {account}")
        case _:
            raise SystemExit("usage: api.accounts EMAIL")
