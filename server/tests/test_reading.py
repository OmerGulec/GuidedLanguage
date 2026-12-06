from dataclasses import replace

import numpy as np

from core.events import Read, Skipped
from core.pack import Pack
from core.reading import OPEN_TEXTS, next_text
from core.state import derive
from core.stretches import Stretch
from tests.history import TOKYO, at, event
from tests.packs import pack_of


def texts(*sources: int) -> Pack:
    pack = pack_of(texts=[[] for _ in sources])
    return replace(pack, text_sources=np.array(sources, dtype=np.int32))


def test_real_texts_take_over_once_enough_are_readable() -> None:
    pack = texts(*[0] * OPEN_TEXTS)
    few = [Stretch(t, 0, 2, 3 + t) for t in range(OPEN_TEXTS - 1)]
    enough = [*few, Stretch(OPEN_TEXTS - 1, 0, 2, 3)]
    nothing = derive([], TOKYO)

    assert next_text(few, pack, nothing) is None
    assert next_text(enough, pack, nothing) == few[-1]


def test_a_text_read_or_skipped_is_not_offered_again() -> None:
    pack = texts(0, 0, 0)
    found = [Stretch(0, 0, 9, 9), Stretch(1, 0, 5, 5), Stretch(2, 0, 3, 3)]
    state = derive(
        [
            event(at(1, 9), Read("p", "reading", "t0")),
            event(at(1, 10), Skipped("t1", "another")),
        ],
        TOKYO,
    )

    assert next_text(found, pack, state) == found[2]


def test_sources_take_turns_whatever_their_stretches() -> None:
    pack = texts(0, 0, 1, 0)
    found = [Stretch(0, 0, 9, 9), Stretch(1, 0, 8, 8), Stretch(2, 0, 3, 3), Stretch(3, 0, 4, 4)]
    state = derive([event(at(1, 9), Read("p", "reading", "t0"))], TOKYO)

    assert next_text(found, pack, state) == found[2]
