import pytest

from api.app import serving
from api.library import Library
from api.overview import word_share
from api.study import Day, planned
from core.plan import Situation
from core.stretches import KNOWN_SHARE, longest_stretches
from store.accounts import account_by_email
from store.texts import read_passage, read_text, texts_with
from tests.dev import EMAIL, learner_database
from tests.packs import FIXTURE
from tests.server import NOW

# The app sums each sentence's margin; the overview sums words and values first.
ROUNDING = 1e-9


@pytest.fixture(scope="module")
def texts_open(tmp_path_factory: pytest.TempPathFactory) -> tuple[Day, Library]:
    """The simulator's learner the day after real texts first took over, as the app plans."""
    users = learner_database("texts-open", FIXTURE, tmp_path_factory.mktemp("learner"), NOW)
    server, library = serving(users, FIXTURE, lambda: NOW)
    account = account_by_email(server.db(), EMAIL)
    assert account is not None
    return planned(server, library, account, Situation(sound=False, keyboard=False)), library


def test_every_stretch_the_app_offers_shows_the_share_of_words_it_was_chosen_by(
    texts_open: tuple[Day, Library],
) -> None:
    day, library = texts_open
    stretches = longest_stretches(day.reading, day.unknown, library.pack)

    shares = [word_share(stretch, day, library) for stretch in stretches]

    assert stretches
    assert all(words > 0 and known >= KNOWN_SHARE * words - ROUNDING for known, words in shares)


def test_a_text_is_found_by_the_words_of_one_of_its_lines(
    texts_open: tuple[Day, Library],
) -> None:
    _, library = texts_open
    first = library.pack.texts[0]
    text = read_text(library.db(), first)
    assert text is not None
    line = read_passage(library.db(), text.lines[-1].passage)
    assert line is not None

    assert first in texts_with(library.db(), line.text)
