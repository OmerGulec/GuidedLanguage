"""How far a learner has come, as You shows it, for simulated learners on the fixture pack."""

from collections.abc import Callable, Iterable
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.app import create_app, serving
from api.progress import A_LONG_BREAK, TOLD_FOR, AfterBreak, GrammarMissing, Progress, WordsOnly
from api.settings import LearnerSettings
from api.study import planned
from api.today import Today
from api.word_pages import NO_WORD_PAGES, WordPages, read_word_pages
from core.days import end_of, study_day
from core.events import Event, Introduced, Marked, Retracted, Reviewed
from core.plan import Situation
from core.settings import Settings
from core.stretches import FEWEST_WORDS, MOST_UNKNOWNS
from store.accounts import create_account
from store.database import open_database
from store.events import append, history
from store.pack import read_words
from store.settings import write_settings
from tests.dev import EMAIL, PASSWORD, learner_database
from tests.packs import FIXTURE
from tests.server import NOW

SETTINGS = Settings()
TODAY = study_day(NOW, SETTINGS)
A_DAY = timedelta(days=1)


class Learner:
    """An account of its own with a history, and the app at any instant of it."""

    def __init__(self, folder: Path, events: Iterable[Event]) -> None:
        self.users = folder / "users.sqlite"
        self.db = open_database(self.users)
        account = create_account(self.db, EMAIL, PASSWORD, NOW)
        assert account is not None
        self.account = account
        self.add(events)

    def add(self, events: Iterable[Event]) -> None:
        append(self.db, self.account, events, NOW)

    def app(self, clock: Callable[[], datetime], pages: WordPages = NO_WORD_PAGES) -> TestClient:
        app = create_app(self.users, FIXTURE, clock=clock, questions=None, word_pages=pages)
        client = TestClient(app)
        client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
        return client

    def kept(self) -> list[tuple[str, str, str]]:
        return self.db.execute("SELECT day, basis, value FROM progress ORDER BY day").fetchall()


type Histories = Callable[[str], list[Event]]
type WithHistory = Callable[[Iterable[Event]], Learner]


@pytest.fixture(scope="module")
def histories(tmp_path_factory: pytest.TempPathFactory) -> Histories:
    folder = tmp_path_factory.mktemp("histories")

    def of(name: str) -> list[Event]:
        found = folder / f"{name}.sqlite"
        path = found if found.exists() else learner_database(name, FIXTURE, folder, NOW)
        return [event for _, event in history(open_database(path), 1)]

    return of


@pytest.fixture
def learner(tmp_path: Path) -> WithHistory:
    def with_history(events: Iterable[Event]) -> Learner:
        folder = tmp_path / str(len(list(tmp_path.iterdir())))
        folder.mkdir()
        return Learner(folder, events)

    return with_history


def progress(client: TestClient) -> Progress:
    return Progress.model_validate(client.get("/api/progress").json())


def before(events: Iterable[Event], instant: datetime) -> list[Event]:
    return [event for event in events if event.at < instant]


def late_on(day: date) -> datetime:
    return end_of(day, SETTINGS) - timedelta(minutes=1)


# The first brought answers along; the second began here.
@pytest.mark.parametrize("name", ["back-after-months", "third-day"])
def test_a_past_day_gives_what_it_gave_when_it_was_today(
    name: str,
    histories: Callable[[str], list[Event]],
    learner: Callable[[Iterable[Event]], Learner],
) -> None:
    events = histories(name)
    days = progress(learner(events).app(lambda: NOW)).days
    assert [d.day for d in days] == [days[0].day + n * A_DAY for n in range(len(days))]
    assert days[-1].day == TODAY
    assert days[0].reviews == days[0].new == 0 < days[1].new
    assert days[-1].known > days[0].known

    for day in [*days[1:4], *days[4:-1:19]]:
        late = late_on(day.day)
        client = learner(before(events, end_of(day.day, SETTINGS))).app(lambda late=late: late)
        assert progress(client).days[-1] == day
        today = Today.model_validate(client.get("/api/today").json())
        assert (today.reviewed, today.met, today.words_read) == (
            day.reviews,
            day.new,
            day.words_read,
        )
        assert today.missed.reviews == day.missed


def test_days_kept_one_at_a_time_are_those_worked_out_at_once(
    histories: Histories, learner: WithHistory
) -> None:
    events = histories("back-after-months")
    clock = NOW - timedelta(days=30)
    served = learner(before(events, clock))
    client = served.app(lambda: clock)
    progress(client)
    while clock < NOW:
        earlier, clock = clock, clock + timedelta(hours=31)
        served.add(e for e in before(events, min(clock, NOW)) if e.at >= earlier)
        client.get("/api/today")
    clock = NOW
    at_once = learner(events)
    assert progress(client) == progress(at_once.app(lambda: NOW))
    # By the same basis too, so that a server started again works none of them out again.
    assert served.kept() == at_once.kept()


def test_a_line_counts_as_the_library_judges_it(histories: Histories, learner: WithHistory) -> None:
    kept = learner(histories("back-after-months"))
    server, library = serving(kept.users, FIXTURE, lambda: NOW)
    unknown = planned(server, library, kept.account, Situation()).unknown
    pack = library.pack
    lines = np.unique(pack.text_lines)
    lines = lines[pack.passage_words[lines] >= FEWEST_WORDS]
    of_lines = unknown[lines]

    now = progress(kept.app(lambda: NOW)).days[-1]
    assert now.known == pytest.approx(100 * np.mean(of_lines < 0.5), abs=0.01)
    one_missing = (of_lines >= 0.5) & (of_lines < MOST_UNKNOWNS)
    assert now.one_missing == pytest.approx(100 * np.mean(one_missing), abs=0.01)


def test_nothing_is_shown_before_the_first_answer_here(
    histories: Histories, learner: WithHistory
) -> None:
    brought = learner(histories("importer"))
    assert progress(brought.app(lambda: NOW)).days == []
    assert progress(brought.app(lambda: NOW)).kinds != []
    assert brought.kept() == []


def moved_back(events: Iterable[Event], days: int) -> list[Event]:
    return [replace(event, at=event.at - timedelta(days=days)) for event in events]


def test_a_break_takes_lines_away_and_is_told_for_a_week_once_back(
    histories: Histories, learner: WithHistory
) -> None:
    events, away = histories("back-after-months"), 40
    returned = end_of(TODAY - 4 * A_DAY, SETTINGS)
    earlier = before(events, returned)
    later = [event for event in events if event.at >= returned]
    broken = learner([*moved_back(earlier, away), *later])

    found = progress(broken.app(lambda: NOW))
    last_before, left = found.days[-5 - away], found.days[-5]
    assert last_before.new > 0 and left.new == left.reviews == 0
    assert left.known + left.one_missing < last_before.known + last_before.one_missing
    remark = found.remark
    assert isinstance(remark, AfterBreak) and remark.days == away
    # The two numbers of the page, added as they stand there.
    shown = sum(int(number + 0.5) for number in (left.known, left.one_missing))
    assert remark.left == shown < remark.now

    for days_on, told in ((TOLD_FOR - 5, True), (TOLD_FOR - 3, False)):
        then = NOW + days_on * A_DAY
        assert isinstance(progress(broken.app(lambda then=then: then)).remark, AfterBreak) == told

    still_away = learner(moved_back(events, A_LONG_BREAK + 1))
    assert not isinstance(progress(still_away.app(lambda: NOW)).remark, AfterBreak)


def test_an_undo_changes_its_day_and_none_before(
    histories: Histories, learner: WithHistory
) -> None:
    kept = learner(histories("back-after-months"))
    client = kept.app(lambda: NOW)
    was = progress(client).days
    undone_on = -20
    start = end_of(was[undone_on - 1].day, SETTINGS)
    asked: set[str] = set()
    for event in histories("back-after-months"):
        if isinstance(event.payload, Reviewed):
            if event.at >= start and event.payload.card in asked:
                break
            asked.add(event.payload.card)
    else:
        raise LookupError("no review that day")

    kept.add([Event("undo", NOW, "ours", Retracted(event.id))])
    now = progress(client).days
    assert now[:undone_on] == was[:undone_on]
    assert now[undone_on].reviews == was[undone_on].reviews - 1
    assert now == progress(kept.app(lambda: NOW)).days


def test_an_import_of_older_answers_raises_the_line_from_the_first_day(
    histories: Histories, learner: WithHistory
) -> None:
    kept = learner(histories("third-day"))
    client = kept.app(lambda: NOW)
    was = progress(client).days
    long_ago = NOW - timedelta(days=100)
    words = [
        event.payload.card
        for event in histories("back-after-months")
        if isinstance(event.payload, Reviewed) and "/recognize" in event.payload.card
    ]
    cards = dict.fromkeys(words)
    kept.add(
        Event(f"old/{n}/{card}", long_ago + n * 9 * A_DAY, "elsewhere", payload)
        for card in cards
        for n, payload in enumerate(
            [Introduced(card.split("@")[0], "import"), *3 * [Reviewed(card, True, "import")]]
        )
    )
    now = progress(client).days
    assert [d.day for d in now] == [d.day for d in was]
    assert all(
        a.known + a.one_missing > b.known + b.one_missing for a, b in zip(now, was, strict=True)
    )
    assert [d.reviews for d in now[:1]] == [0]


def test_only_a_setting_that_moves_the_days_draws_them_again(
    histories: Histories, learner: WithHistory
) -> None:
    kept = learner(histories("third-day"))
    client = kept.app(lambda: NOW)
    days = progress(client).days
    kept.db.execute("UPDATE progress SET value = json_set(value, '$.new', 1000)")

    chosen = LearnerSettings(new_budget=3, review_cap=20, readings="off")
    write_settings(kept.db, kept.account, chosen.model_dump_json())
    assert [d.new for d in progress(client).days[:-1]] == [1000] * (len(days) - 1)

    write_settings(kept.db, kept.account, LearnerSettings(day_start_hour=9).model_dump_json())
    assert 1000 not in [d.new for d in progress(client).days]


def test_the_words_with_a_question_written_move_no_number(
    histories: Histories, learner: WithHistory
) -> None:
    events = histories("back-after-months")
    plain = progress(learner(events).app(lambda: NOW)).days
    written = progress(learner(events).app(lambda: NOW, read_word_pages())).days
    assert [(d.known, d.one_missing) for d in written] == [(d.known, d.one_missing) for d in plain]


def test_words_are_told_of_until_lines_move_and_grammar_where_only_it_is_missing(
    histories: Histories, learner: WithHistory, monkeypatch: pytest.MonkeyPatch
) -> None:
    kept = learner(histories("second-day"))
    client = kept.app(lambda: NOW)
    assert progress(client).remark is None
    # Lines come sooner from the few chats here than from a library.
    monkeypatch.setattr("api.progress.FEW_LINES", 20)
    remark = progress(client).remark
    assert isinstance(remark, WordsOnly) and 0 < remark.known < 100

    words = [word.id for word in read_words(FIXTURE)]
    kept.add(
        Event(f"brought/{word}", NOW, "elsewhere", Marked(word, "known", "import"))
        for word in words
    )
    now = progress(client)
    assert isinstance(now.remark, GrammarMissing)
    assert now.remark.lines == 100 > now.days[-1].known


def test_a_day_that_cannot_be_kept_yet_holds_up_nothing_and_is_kept_later(
    histories: Histories, learner: WithHistory
) -> None:
    kept = learner(histories("third-day"))
    client = kept.app(lambda: NOW)
    kept.db.execute(
        "CREATE TRIGGER full BEFORE INSERT ON progress BEGIN SELECT RAISE(ABORT, 'full'); END"
    )
    assert client.get("/api/today").status_code == 200
    kept.db.execute("DROP TRIGGER full")
    days = progress(client).days
    assert days == progress(learner(histories("third-day")).app(lambda: NOW)).days
    assert len(kept.kept()) == len(days) - 1


def test_nothing_done_here_is_counted_on_the_eve_of_the_first_day(
    histories: Histories, learner: WithHistory
) -> None:
    here = histories("third-day")
    eve = end_of(study_day(here[0].at, SETTINGS), SETTINGS) - timedelta(days=1, hours=2)
    cards = list(dict.fromkeys(e.payload.card for e in here if isinstance(e.payload, Reviewed)))
    brought = [
        Event(f"old/{card}", eve, "elsewhere", Reviewed(card, True, "import")) for card in cards
    ]
    at_once = learner([*brought, *here])
    one_by_one = learner(brought)
    client = one_by_one.app(lambda: NOW)
    progress(client)
    one_by_one.add(here)
    assert progress(client).days == progress(at_once.app(lambda: NOW)).days
    assert one_by_one.kept() == at_once.kept()
    assert progress(client).days[0].reviews == 0
