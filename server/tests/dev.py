"""The development server: the app as a named learner (012).

`uv run python -m tests.dev LEARNER [PORT [PACK]] [--localhost]` simulates the learner into a
fresh user database, with their history ending yesterday, and serves the app on the real pack
unless another is named, as `python -m api` does. Sign in with the email and password it prints.

A simulation takes minutes, so each learner's history is kept and simulated again only once the
pack or the code that decides it has changed.
"""

import hashlib
import pickle
import sys
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import uvicorn
from numpy.typing import NDArray

import console
from api.app import address, create_app, now
from api.library import authored
from api.web import BUILD
from api.word_pages import read_word_pages
from core.candidates import Ranking, ranking
from core.days import study_day
from core.events import Event
from core.pack import Pack
from core.settings import Settings
from sim.learner import Simulation
from sim.learners import (
    back_after_months,
    day_zero,
    heavy_user,
    importer,
    second_day,
    texts_open,
    third_day,
    three_months,
)
from store.accounts import create_account
from store.database import open_database
from store.events import append
from store.pack import read_eligible, read_pack
from store.paths import DATA, PACK, SEED_ORDER

LEARNERS: dict[str, Callable[[Pack, Ranking, NDArray[np.bool_], Settings], Simulation]] = {
    "day-zero": day_zero,
    "second-day": second_day,
    "third-day": third_day,
    "importer": importer,
    "back-after-months": back_after_months,
    "texts-open": texts_open,
    "three-months": three_months,
    "heavy-user": heavy_user,
}
EMAIL = "learner@example.com"
PASSWORD = "learner"
DEFAULT_PORT = 8000
USAGE = f"usage: python -m tests.dev {{{','.join(LEARNERS)}}} [PORT [PACK]] [--localhost]"
SERVER = Path(__file__).resolve().parents[1]
# The packages whose code decides what a simulated learner does, and the versions of those it uses.
SIMULATED_BY = ("core", "langs", "sim", "store")
LOCKED = SERVER / "uv.lock"


def ending_yesterday(events: list[Event], today: datetime, settings: Settings) -> list[Event]:
    """The same history, moved by whole days so that its last study day is the one before
    today's. Study days, not dates: before the day starts, today is still yesterday's date."""
    if not events:
        return []
    last = max(event.at for event in events)
    days = (study_day(today, settings) - study_day(last, settings)).days - 1
    return [replace(event, at=event.at + timedelta(days=days)) for event in events]


def fingerprint(name: str, pack: Path) -> str:
    """Changes whenever the learner's simulation could: another pack, other words with a page, a
    gap question or another spelling, another order of the grammar, or other code."""
    stat = pack.stat()
    pages = read_word_pages()
    asked = sorted((id, page.gap and page.gap.passage) for id, page in pages.by_word.items())
    others = [(other.id, other.spelling, other.first) for other in pages.spellings.values()]
    digest = hashlib.sha256(
        f"{name}:{pack.resolve()}:{stat.st_size}:{stat.st_mtime_ns}:{asked}:{others}".encode()
    )
    digest.update(LOCKED.read_bytes())
    digest.update(SEED_ORDER.read_bytes())
    for package in SIMULATED_BY:
        for source in sorted((SERVER / package).rglob("*.py")):
            digest.update(source.read_bytes())
    return digest.hexdigest()


def simulated(name: str, pack: Path, folder: Path, settings: Settings) -> list[Event]:
    """The named learner's history as simulated, kept in `folder` for as long as it holds."""
    kept = folder / "simulated" / f"{name}-{fingerprint(name, pack)}.pickle"
    if kept.exists():
        return pickle.loads(kept.read_bytes())

    read, eligible = read_pack(pack), read_eligible(pack)
    pages = read_word_pages()
    order = ranking(read, settings, eligible, authored(pages, read))
    events = LEARNERS[name](read, order, eligible, settings).events
    kept.parent.mkdir(parents=True, exist_ok=True)
    for stale in kept.parent.glob(f"{name}-*.pickle"):
        stale.unlink()
    written = kept.with_suffix(".partial")
    written.write_bytes(pickle.dumps(events))
    written.replace(kept)
    return events


def learner_database(name: str, pack: Path, folder: Path, today: datetime) -> Path:
    """A fresh user database holding one account with the named learner's history."""
    settings = Settings()
    events = simulated(name, pack, folder, settings)

    path = folder / f"{name}.sqlite"
    for stale in folder.glob(f"{name}.sqlite*"):
        stale.unlink()
    db = open_database(path)
    account = create_account(db, EMAIL, PASSWORD, today)
    assert account is not None
    append(db, account, ending_yesterday(events, today, settings), today)
    db.close()
    return path


if __name__ == "__main__":
    console.use_utf8()
    host, arguments = address(sys.argv[1:])
    match arguments:
        case [name] if name in LEARNERS:
            port, pack = DEFAULT_PORT, PACK
        case [name, number] if name in LEARNERS and number.isdigit():
            port, pack = int(number), PACK
        case [name, number, path] if name in LEARNERS and number.isdigit():
            port, pack = int(number), Path(path)
        case _:
            raise SystemExit(USAGE)

    users = learner_database(name, pack, DATA / "dev", now())
    print(f"{name}: sign in as {EMAIL} with the password {PASSWORD}", flush=True)
    built_web = BUILD if BUILD.is_dir() else None
    app = create_app(users, pack, now, built_web=built_web, word_pages=read_word_pages())
    uvicorn.run(app, host=host, port=port)
