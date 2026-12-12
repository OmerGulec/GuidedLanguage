"""The server: one process serving the API, and later the built web app (011)."""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI

from api import events, reader, session, settings, study, today, web
from api.learners import Learners
from api.library import load_library
from api.server import Server
from core.settings import Settings
from store.database import connect, open_database, per_thread


def create_app(
    users: Path,
    pack: Path,
    clock: Callable[[], datetime],
    secure_cookies: bool = False,
    built_web: Path | None = None,
) -> FastAPI:
    # Created or migrated once, before the threads that answer requests connect to it.
    open_database(users).close()
    db = per_thread(lambda: connect(users))
    server = Server(db, Learners(db), clock, secure_cookies)
    library = load_library(pack, Settings())
    signed_in = session.signed_in(server)

    app = FastAPI(title="GuidedLanguage")
    app.include_router(session.routes(server))
    app.include_router(events.routes(server, signed_in))
    app.include_router(settings.routes(server, signed_in))
    app.include_router(study.routes(server, library, signed_in))
    app.include_router(today.routes(server, library, signed_in))
    app.include_router(reader.routes(server, library, signed_in))
    if built_web is not None:
        app.include_router(web.routes(built_web))
    return app


def now() -> datetime:
    return datetime.now(UTC)
