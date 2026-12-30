"""Three made-up learners, on the simulator (server/sim)."""

import random
from datetime import date, timedelta

from core.candidates import ranked
from core.cards import CLOZE, Card
from core.events import Introduced, Marked, Payload, Reviewed
from sim.learner import Learner, Simulation

WORDS = 1437
BEGAN, LEFT, HERE = date(2024, 6, 10), date(2026, 5, 5), date(2026, 12, 13)
# How the other app spaced its cards, in days, and how many it asked a day.
STEPS = (1, 3, 7, 14, 30, 60, 120, 240)
ASKED = (25, 75)
IDLE = 0.12
# The grammar ticked as known on the first day here (docs/status.md, Running).
GRAMMAR = """copula-forms da de.means de.place desu e ga.subject ka.question kara.from made masu-stem mo.also
nai ne ni.goal ni.place ni.target ni.time no.link o.object ta to.and to.with wa.topic yo""".split()


def owner_size(pack, order, eligible, settings, days: int) -> Simulation:
    """Two years in another app, seven months of nothing, then here every day."""
    sim = Simulation(Learner("owner-size", seed=7), pack, order, eligible, settings, BEGAN)
    rnd = random.Random(7)
    pool = [i for i in ranked(order.frequency, order.grammar.keys()) if i in order.teachable][:3500]
    place = {item: n for n, item in enumerate(pool)}
    # Common words more often than rare ones, and mostly earlier.
    words = sorted(pool, key=lambda i: -(rnd.random() ** (1 / (1 - place[i] / 3600) ** 2)))[:WORDS]
    words.sort(key=lambda i: place[i] + rnd.gauss(0, 700))
    grammar = [item for item in GRAMMAR if item in pack.grammar]

    span = (LEFT - BEGAN).days
    level: dict[str, int] = {}
    due: dict[str, int] = {}
    given = 0
    for n in range(span + 1):
        sim.day = BEGAN + timedelta(days=n)
        now = sim._study_time()
        if rnd.random() < IDLE:
            continue
        payloads: list[Payload] = []
        until = int(WORDS * (n + 1) / (span + 1))
        new = [(item, [Card((item,), order.spellings[item], rung).id for rung in ("recognize", CLOZE)]) for item in words[given:until]]
        given = until
        if n < 200 and n % 25 == 0:
            new += [(item, [Card((item,), None, "sentence").id]) for item in grammar[n // 25 * 3 : n // 25 * 3 + 3]]
        for item, cards in new:
            payloads.append(Introduced(item, "import"))
            due |= dict.fromkeys(cards, n)
            level |= dict.fromkeys(cards, 0)
        ready = sorted((card for card, day in due.items() if day <= n), key=lambda card: (level[card], due[card]))
        for card in ready[: rnd.randint(*ASKED)]:
            passed = sim._recall(card, now)
            payloads.append(Reviewed(card, passed, "import"))
            level[card] = min(level[card] + 1, len(STEPS) - 1) if passed else max(level[card] - 1, 0)
            due[card] = n + STEPS[level[card]]
        if payloads:
            sim._apply(now, payloads)

    # About two thirds are still right after the months away, as the owner's overdue answers were.
    for trace in sim._traces.values():
        trace.half_life = max(trace.half_life * 2, 380 * 2 ** rnd.gauss(0, 1.1))
    sim.day = HERE
    sim._apply(sim._study_time() - timedelta(hours=1), [Marked(item, "known", "hand") for item in grammar])
    sim.run(days)
    return sim


def beginner(pack, order, eligible, settings, days: int) -> Simulation:
    sim = Simulation(Learner("beginner", seed=5), pack, order, eligible, settings, date(2026, 12, 24))
    sim.run(days)
    return sim


def after_a_break(pack, order, eligible, settings) -> Simulation:
    sim = Simulation(Learner("back-from-a-break", seed=11), pack, order, eligible, settings, date(2026, 7, 28))
    sim.run(110)
    sim.day += timedelta(days=40)
    sim.run(6)
    return sim


def twice_a_week(pack, order, eligible, settings, weeks: int) -> Simulation:
    sim = Simulation(Learner("twice-a-week", seed=12), pack, order, eligible, settings, date(2026, 9, 30))
    for _ in range(weeks):
        for rest in (3, 2):
            sim.run(1)
            sim.day += timedelta(days=rest)
    return sim
