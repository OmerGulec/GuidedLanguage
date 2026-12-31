"""The server: one process serving the API, and later the built web app (011)."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI

from api import (
    copies,
    dictionary,
    events,
    progress,
    reader,
    session,
    settings,
    sign_up,
    study,
    today,
    typed,
    web,
    word_lists,
)
from api.entries import index
from api.learners import Learners
from api.library import Library, load_library
from api.questions import Questions, read_questions
from api.server import Server
from api.word_pages import NO_WORD_PAGES, WordPages
from core.settings import Settings
from store.database import connect, open_database, per_thread
from store.pack import read_words
from store.paths import QUESTIONS

EVERY_ADDRESS = "0.0.0.0"
THIS_COMPUTER = "127.0.0.1"
LOCALHOST = "--localhost"


def address(arguments: list[str]) -> tuple[str, list[str]]:
    """Where the server listens, and the arguments left once `--localhost` is taken out. On this
    computer alone, Windows lets it listen without asking to open the firewall."""
    if LOCALHOST in arguments:
        return THIS_COMPUTER, [argument for argument in arguments if argument != LOCALHOST]
    return EVERY_ADDRESS, arguments


def create_app(
    users: Path,
    pack: Path,
    clock: Callable[[], datetime],
    secure_cookies: bool = False,
    built_web: Path | None = None,
    questions: Path | None = QUESTIONS,
    word_pages: WordPages = NO_WORD_PAGES,
) -> FastAPI:
    server, library = serving(users, pack, clock, secure_cookies, word_pages)
    days = progress.Days(server.db, library)
    learners = Learners(server.db, library.ranking.gaps.keys(), days.recording)
    server = replace(server, learners=learners)
    signed_in = session.signed_in(server)
    listed = index(library, read_words(pack))
    asked: Mapping[str, Questions] = {} if questions is None else read_questions(questions)

    app = FastAPI(title="GuidedLanguage")
    app.include_router(session.routes(server))
    app.include_router(sign_up.routes(server))
    app.include_router(events.routes(server, signed_in))
    app.include_router(settings.routes(server, signed_in))
    app.include_router(copies.routes(server, signed_in))
    app.include_router(progress.routes(server, days, signed_in))
    app.include_router(study.routes(server, library, signed_in))
    app.include_router(today.routes(server, library, listed, signed_in))
    app.include_router(reader.routes(server, library, signed_in, asked))
    app.include_router(typed.routes(library, listed.lookup, signed_in))
    app.include_router(dictionary.routes(server, library, listed, signed_in))
    app.include_router(word_lists.routes(server, library, listed, signed_in))
    if built_web is not None:
        app.include_router(web.routes(built_web))
    return app


def serving(
    users: Path,
    pack: Path,
    clock: Callable[[], datetime],
    secure_cookies: bool = False,
    word_pages: WordPages = NO_WORD_PAGES,
) -> tuple[Server, Library]:
    """What the app answers from: the learners and the library. Commands that report on an
    account start from the same."""
    # Created or migrated once, before the threads that answer requests connect to it.
    open_database(users).close()
    db = per_thread(lambda: connect(users))
    library = load_library(pack, Settings(), word_pages)
    server = Server(db, Learners(db, library.ranking.gaps.keys()), clock, secure_cookies)
    return server, library


def now() -> datetime:
    return datetime.now(UTC)
