"""What Reading gives on each of the first days: `reads.py DAYS`."""

import sys
from collections import Counter

from common import beginner, world
from quick import FastSimulation

from core.events import Read


def main():
    w = world()
    pack = w.pack
    source_of = dict(zip(pack.texts, pack.text_sources.tolist(), strict=True))
    learner = beginner(w, FastSimulation)
    for day in range(1, int(sys.argv[1]) + 1):
        before = len(learner.events)
        learner.run(1)
        lines = [e.payload for e in learner.events[before:] if isinstance(e.payload, Read)]
        texts = {line.text for line in lines if line.text is not None}
        sources = Counter(pack.sources[source_of[text]] for text in texts)
        words = sum(int(pack.passage_words[pack.passage_index[line.passage]]) for line in lines)
        said_again = len(lines) - len({line.passage for line in lines})
        print(
            f"{day}: {len(texts)} texts {dict(sources)}, {len(lines)} lines, {said_again} of them"
            f" said before, {words / max(1, len(lines)):.1f} words a line"
        )


main()
