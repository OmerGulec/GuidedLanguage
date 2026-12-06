"""What a simulated learner can read in the texts as the months pass, with the curriculum ranked
by Tatoeba alone and by the whole library."""

from collections import Counter
from dataclasses import replace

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
FIRST_SHOWN = 30


def report() -> None:
    pack = read_pack(PACK)
    settings = Settings()
    eligible = read_eligible(PACK)
    labels = {w.id: (w.spellings or w.readings)[0] for w in read_words(PACK)}
    text_sources = [text.split("-")[0] for text in pack.texts]

    for name, ranked_by in (("Tatoeba alone", tatoeba_only(pack)), ("the library", pack)):
        order = ranking(ranked_by, settings, eligible)
        first = [labels.get(item, item) for item in order.order if item in order.examples]
        print(f"\nranked by {name}; first words and forms: {' '.join(first[:FIRST_SHOWN])}")
        print("  day  readable texts by source              longest  words met")
        simulation = Simulation(Learner("regular", seed=3), pack, order, eligible, settings, START)
        for day in DAYS:
            simulation.run(day - len(simulation.days))
            at = simulation.events[-1].at
            reading = values(simulation.state, pack, settings, at, "reading")
            found = longest_stretches(reading, unknowns(reading, pack), pack)
            readable = Counter(text_sources[s.text] for s in found if s.sentences >= READABLE)
            longest = max((s.sentences for s in found), default=0)
            known = sum(1 for item in simulation.state.introduced if item in labels)
            counts = "  ".join(f"{source} {n:>5}" for source, n in sorted(readable.items()))
            print(f"  {day:>3}  {counts:<36}  {longest:>7}  {known:>9}")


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
    report()
