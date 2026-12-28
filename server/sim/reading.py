"""What a simulated learner meets first and can read in the texts as the months pass, by
curriculum: ranked by Tatoeba alone, by the whole library, and by the whole library with grammar
in the authored order. Name curricula to run only those."""

import sys
from collections import Counter
from dataclasses import replace

import console
from core.candidates import ranking
from core.pack import Pack
from core.settings import Settings
from core.stretches import longest_stretches
from core.unknowns import unknowns
from core.values import values
from sim.learner import Learner, Simulation
from sim.learners import START
from store.pack import read_eligible, read_pack, read_words
from store.paths import PACK

DAYS = (14, 30, 60, 90, 180)
# A text counts as one the learner can read once it holds a stretch this long (`docs/reading.md`).
READABLE = 3
# Days whose grammar is listed, in the order the learner met it.
FIRST_DAYS = 21


def report() -> None:
    pack = read_pack(PACK)
    settings = Settings()
    eligible = read_eligible(PACK)
    labels = {w.id: (w.spellings or w.readings)[0] for w in read_words(PACK)}
    text_sources = [text.split("-")[0] for text in pack.texts]

    curricula = {
        "tatoeba": tatoeba_only(by_frequency(pack)),
        "library": by_frequency(pack),
        "authored": pack,
    }
    for name in sys.argv[1:] or curricula:
        order = ranking(curricula[name], settings, eligible)
        print(f"\n{name}")
        print("  day  readable texts by source              longest  words met")
        simulation = Simulation(Learner("regular", seed=3), pack, order, eligible, settings, START)
        for day in (FIRST_DAYS, *DAYS):
            simulation.run(day - len(simulation.days))
            if day == FIRST_DAYS:
                met = sorted(simulation.state.introduced.items(), key=lambda pair: pair[1])
                grammar = [item for item, _ in met if item in pack.grammar]
                print(f"  grammar met in the first {day} days: {' '.join(grammar)}")
                continue
            at = simulation.events[-1].at
            spellings = order.spellings
            reading = values(simulation.state, pack, spellings, settings, at, "reading").counted
            found = longest_stretches(reading, unknowns(reading, pack), pack)
            readable = Counter(text_sources[s.text] for s in found if s.sentences >= READABLE)
            longest = max((s.sentences for s in found), default=0)
            known = sum(1 for item in simulation.state.introduced if item in labels)
            counts = "  ".join(f"{source} {n:>5}" for source, n in sorted(readable.items()))
            print(f"  {day:>3}  {counts:<36}  {longest:>7}  {known:>9}")


def by_frequency(pack: Pack) -> Pack:
    """The pack with grammar ranked by frequency, as before the authored order (009)."""
    grammar = {id: replace(item, position=None) for id, item in pack.grammar.items()}
    return replace(pack, grammar=grammar)


def tatoeba_only(pack: Pack) -> Pack:
    """The pack as it was before the chats: what Tatoeba's sentences hold."""
    tatoeba = pack.sources.index("tatoeba")
    kept = pack.passage_sources[pack.appearance_passages] == tatoeba
    return replace(
        pack,
        appearance_passages=pack.appearance_passages[kept],
        appearance_columns=pack.appearance_columns[kept],
        appearance_probabilities=pack.appearance_probabilities[kept],
    )


if __name__ == "__main__":
    console.use_utf8()
    report()
