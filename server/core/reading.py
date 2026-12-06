"""Which text Reading offers next (009)."""

from collections import Counter
from collections.abc import Iterable

from core.pack import Pack
from core.state import State
from core.stretches import Stretch

# A text counts as one the learner can read once it holds a stretch this long.
READABLE = 3
# Until this many unread texts are readable, Reading serves Tatoeba's sentences.
OPEN_TEXTS = 20


def next_text(stretches: Iterable[Stretch], pack: Pack, state: State) -> Stretch | None:
    """The longest stretch among texts not read or skipped, taking in turn the sources that have
    one, so that no one source fills the day. None while too few texts are readable for real
    texts to take over from Tatoeba's sentences."""
    read = state.texts_read["reading"]
    closed = read.keys() | state.skipped.keys()
    unread = [s for s in stretches if s.sentences >= READABLE and pack.texts[s.text] not in closed]
    if not unread or (len(unread) < OPEN_TEXTS and not read):
        return None

    index = {text: i for i, text in enumerate(pack.texts)}
    read_per_source = Counter(int(pack.text_sources[index[text]]) for text in read if text in index)
    best: dict[int, Stretch] = {}
    for stretch in unread:
        source = int(pack.text_sources[stretch.text])
        if source not in best or stretch.sentences > best[source].sentences:
            best[source] = stretch
    source = min(best, key=lambda s: (read_per_source[s], -best[s].sentences, s))
    return best[source]
