"""The made-up learners these scripts measure: a beginner with kana, a hundred starter words and no
grammar; and one who brings 1,400 words and most of the everyday grammar, as the owner does.

Run any of them from `server/` with this folder and `server/` on PYTHONPATH (README.md)."""

import gc
import pickle
import random
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from api.library import authored
from api.word_pages import WordPages, read_word_pages
from core.candidates import Authored, Ranking, ranked, ranking
from core.cards import RECOGNIZE, Card
from core.events import NOT_TOLD, Marked
from core.pack import Pack
from core.settings import Settings
import sim.learner
from sim.learner import (
    ANSWER_TIME,
    FIRST_HALF_LIFE_DAYS,
    KNOWN_HALF_LIFE_DAYS,
    Learner,
    _Trace,
)
from store.pack import read_eligible, read_pack
from store.paths import DATA, PACK

START = date(2027, 1, 4)
OUT = DATA / "beginner"
OUT.mkdir(exist_ok=True)
KEPT = OUT / "world.pickle"
STARTERS = Path(__file__).with_name("starters.tsv")
# What the second learner brings: words among the most common, and points of the N5 and N4 grammar.
BROUGHT_WORDS, AMONG_WORDS = 1400, 2500
BROUGHT_GRAMMAR = 0.85


@dataclass
class World:
    pack: Pack
    eligible: NDArray[np.bool_]
    pages: WordPages
    settings: Settings
    ranking: Ranking


def world() -> World:
    """The library and its order of teaching, kept in a file since reading them takes a minute.
    Delete the file after a new library."""
    if KEPT.exists():
        gc.disable()
        kept = pickle.loads(KEPT.read_bytes())
        gc.enable()
        return kept
    pack, eligible, pages, settings = (
        read_pack(PACK),
        read_eligible(PACK),
        read_word_pages(),
        Settings(),
    )
    order = ranking(pack, settings, eligible, authored(pages, pack))
    made = World(pack, eligible, pages, settings, order)
    KEPT.write_bytes(pickle.dumps(made, protocol=5))
    return made


def as_before(w: World) -> Ranking:
    """The order of teaching before the four changes of 31 December 2026: words by how common they
    are, page or no page, two lessons a day to the end, and every gap question once its word is
    known. Reading's own change is left as it is, since it hardly shows after the first days."""
    sim.learner.readable_gaps = lambda unknown, pack, gaps: gaps.keys()
    course = replace(authored(w.pages, w.pack), pages=frozenset(), advanced=frozenset())
    assert isinstance(course, Authored)
    return ranking(w.pack, w.settings, w.eligible, course)


def returning(w: World, simulation, settings: Settings | None = None, order: Ranking | None = None):
    """Brings words and grammar from elsewhere as marks, and has each point's lesson here first."""
    order = order or w.ranking
    made = simulation(
        Learner("returning", seed=5), w.pack, order, w.eligible, settings or w.settings, START
    )
    chance = random.Random(5)
    common = [i for i in ranked(order.frequency, order.grammar.keys()) if i in order.teachable]
    everyday = [
        item
        for item, point in sorted(order.grammar.items())
        if point.kind != "system" and item not in w.ranking.advanced and item in order.teachable
    ]
    made.import_known(
        chance.sample(common[:AMONG_WORDS], BROUGHT_WORDS)
        + chance.sample(everyday, round(BROUGHT_GRAMMAR * len(everyday)))
    )
    return made


def starters() -> list[str]:
    lines = STARTERS.read_text(encoding="utf8").splitlines()
    return [line.split("\t")[0] for line in lines if line]


def beginner(w: World, simulation, settings: Settings | None = None, order: Ranking | None = None):
    """Knows a hundred words by ear and in kana, and says so with I know this on each one's page
    in the Dictionary. Where the library writes one in kanji its check asks for that, which they
    can't read: they miss it, and the word is taught."""
    order = order or w.ranking
    learner = Learner("beginner", seed=3)
    made = _knowing_sounds(simulation)(
        learner, w.pack, order, w.eligible, settings or w.settings, START
    )
    known = starters()
    said_at = made._study_time() - ANSWER_TIME * (len(known) + 1)
    for item in known:
        made._known[item] = _Trace(made._half_life(item, KNOWN_HALF_LIFE_DAYS), said_at)
    made.unread = {item for item in known if order.spellings[item] is not None}
    made._apply(said_at, [Marked(item, "known", "hand", NOT_TOLD) for item in known])
    return made


def _knowing_sounds(simulation):
    class KnowingSounds(simulation):
        def _recall(self, card, at):
            parsed = Card.parse(card)
            first = card not in self._traces and parsed.rung == RECOGNIZE
            if first and parsed.spelling is not None and parsed.items[0] in self.unread:
                half_life = self._half_life(card, 2 * FIRST_HALF_LIFE_DAYS)
                self._trace(card, _Trace(half_life, at))
                return False
            return super()._recall(card, at)

    return KnowingSounds
