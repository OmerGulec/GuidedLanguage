"""Today against the lessons-first plan, on the project's simulator.
jobs.py runs many. compare.py PACK LEARNER BEHAVIOUR BUDGET_MINUTES|full [SEED] ; LEARNER beginner|owner|importer|check"""
import json, math, pickle, random, sys, time
from collections import Counter
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import core.plan, core.state, core.reading
from api.library import gaps
from api.word_pages import read_word_pages
from core.candidates import ranked, ranking
from core.cards import FIRST_RUNGS, GAP, Card
from core.days import study_day
from core.events import Event, Introduced, Marked, Reviewed
from core.memory import recall, review
from core.settings import Settings
from core.state import derive, starting
from core.stretches import longest_stretches
from core.unknowns import unknowns
from core.values import values
from sim.learner import MODALITIES, SESSION_GAP, SESSIONS_PER_DAY, DayRecord, Learner, Simulation, _Trace
from sim.learners import START, importer
from store.pack import read_eligible, read_pack

OUT = Path("/home/user/review/numbers/results")
CARD, WORD, LESSON, WPM = 9, 30, 120, 10
TICKS = "copula-forms da de.means de.place desu e ga.subject ka.question kara.from made masu-stem mo.also nai ne ni.goal ni.place ni.target ni.time no.link o.object ta to.and to.with wa.topic yo".split()
IMPORTED = "da de.place desu ga.object ga.subject ka.question masu mo.also nai ni.goal ni.time no.link o.object ta te.and to.and wa.topic".split()  # + i-adjective-forms/undo
OWNER_START = date(2026, 12, 27)
# name: lessons first (A), grammar first (D), word cap, no new words for days, order
B = {
    "today":       (False, False, None, 0, "reviews new reading"),
    "plan":        (True, True, None, 0, "lessons reviews new reading"),
    "plan-newfirst": (True, True, None, 0, "lessons new reviews reading"),
    "plan60":      (True, True, 60, 14, "lessons reviews new reading"),
    "plan60-newfirst": (True, True, 60, 14, "lessons new reviews reading"),
    "plan-restart": (True, True, None, 0, "lessons reviews new reading"),
    "plan100":     (True, True, 100, 14, "lessons reviews new reading"),
    "today-goal-due": (False, False, None, 0, "reviews new reading"),
    "a-only":      (True, False, None, 0, "lessons reviews new reading"),
}
WAIT: set[str] = set()
FLAGS = {"grammar_first": False, "word_cap": None}

def visible(cards, marks):
    if not WAIT: return cards, marks
    return ({c: h for c, h in cards.items() if WAIT.isdisjoint(Card.parse(c).items)},
            {i: m for i, m in marks.items() if i not in WAIT})

_due = core.state.due_cards
def due_cards(cards, marks, made_due, day, settings):
    if FLAGS.get("goal_only"): cards = {c: h for c, h in cards.items() if Card.parse(c).rung in ("recognize", "sentence", GAP)}
    return _due(*visible(cards, marks), made_due, day, settings)
core.state.due_cards = core.reading.due_cards = due_cards

_reviews = core.plan._reviews
def reviews(state, rank, goal, situation, settings, now):
    cards, marks = visible(state.cards, state.marks)
    shown = replace(state, cards=cards, marks=marks)
    asked, later = _reviews(shown, rank, goal, situation, replace(settings, review_cap=10**9), now)
    today = study_day(now, settings)
    def step(c):
        h = cards.get(c)
        return h is not None and h.memory.phase != "review" and study_day(h.memory.due, settings) == today
    steps = [c for c in asked if step(c)]; due = [c for c in asked if not step(c)]
    grammar = lambda c: Card.parse(c).items[0] in rank.grammar
    if FLAGS["grammar_first"]: due.sort(key=lambda c: not grammar(c))
    done = [c for c, h in cards.items() if study_day(h.asked, settings) == today and h.learned < today]
    if FLAGS["word_cap"] is None:
        due = due[: max(0, settings.review_cap - len(done))]
    else:
        room = max(0, FLAGS["word_cap"] - sum(not grammar(c) for c in done))
        words = [c for c in due if not grammar(c)][:room]
        keep = set(words); due = [c for c in due if grammar(c) or c in keep]
    return (*steps, *due), later
core.plan._reviews = reviews

class Compared(Simulation):
    def setup(self, behaviour, budget, credited=()):
        a, d, cap, quiet, order = B[behaviour]
        FLAGS.update(grammar_first=d, word_cap=cap)
        self.quiet, self.order, self.budget = quiet, order.split(), budget
        place = lambda i: (self.pack.grammar[i].position is None, self.pack.grammar[i].position or 0)
        self.credited = sorted((i for i in credited if i in self.pack.grammar), key=place)
        FLAGS['goal_only'] = behaviour == 'today-goal-due'
        self.a = a; self.restart = behaviour == 'plan-restart'
        self.pending = list(self.credited) if a else []
        WAIT.clear(); WAIT.update(self.pending)
        self.log, self.lessons, self.unready = [], Counter(), []
        self.taught: set[str] = set()
        self.asked_cards: set[str] = set()

    def lesson(self, item, reason, kind):
        self.lessons[kind] += 1
        self.taught.add(item)
        return Introduced(item, reason)

    def _study_day(self):
        now = self._study_time(); n = len(self.log); spent = 0.0
        value = {m: values(self.state, self.pack, self.settings, now, m) for m in MODALITIES}
        unknown = {m: unknowns(value[m], self.pack) for m in MODALITIES}
        rec = Counter(); out = False; grammar = self.pack.grammar
        def pay(cost):
            nonlocal spent, out
            if out or spent + cost > self.budget: out = True; return False
            spent += cost; return True
        for session in range(SESSIONS_PER_DAY):
            payloads = []
            if session == 0 and self.a:
                for item in self.pending[:3]:
                    if not pay(LESSON): break
                    for p in grammar[item].prerequisites:
                        if grammar[p].kind != "system" and p not in self.taught: self.unready.append((item, p))
                    payloads.append(self.lesson(item, "explanation", "credited")); self.pending.remove(item); WAIT.discard(item)
                    rec["credited"] += 1
                if payloads:
                    now = self._apply(now, payloads)
                    if self.restart:
                        # The card counts as just taught: its history from elsewhere no longer schedules it.
                        cards = dict(self.state.cards)
                        for p in payloads:
                            if grammar[p.item].kind != "use": continue
                            m = review(None, False, now - timedelta(minutes=15), self.settings)
                            cards[f"{p.item}/sentence"] = core.state.CardState(m, now, study_day(now, self.settings) - timedelta(days=1), False, False, 0, False)
                        self.state = replace(self.state, cards=cards)
                    payloads = []
            today = core.plan.plan(self.state, self.pack, self.ranking, self.learner.goal, self.learner.situation, self.settings, now)
            offers = list(today.new)
            if n < self.quiet: offers = [o for o in offers if o in grammar or Card.parse(o).items[0] in grammar]
            first = lambda o: o in grammar or Card.parse(o).rung in FIRST_RUNGS
            unlocked = [o for o in offers if not first(o)]; fresh = [o for o in offers if first(o)]
            if n == 0 and session == 0 and not hasattr(self, "first_list"): self.first_list = list(today.reviews)
            def ask(cards):
                for card in cards:
                    if not pay(CARD): return
                    passed = self._answer(card, now); self.asked_cards.add(card)
                    payloads.append(Reviewed(card, passed, "self"))
                    rec["reviews"] += 1; rec["failed"] += not passed
                    if Card.parse(card).items[0] in grammar: rec["grammar_reviews"] += 1
            for step in self.order:
                if step == "reviews":
                    for item in today.reteach:
                        g = item in grammar
                        if not pay(LESSON if g else WORD): break
                        payloads.append(self.lesson(item, "reteach", "credited again" if item in self.credited and self.a else "credited, after a fail" if item in self.credited else "retaught") if g else Introduced(item, "reteach"))
                    ask([*today.reviews, *unlocked])
                elif step == "new":
                    for offer in fresh:
                        g = offer in grammar or Card.parse(offer).items[0] in grammar
                        if not pay(LESSON if g else WORD): break
                        rec["new"] += 1; rec["new_grammar"] += g
                        if offer in grammar:
                            payloads.append(self.lesson(offer, "new", "new")); continue
                        for item in Card.parse(offer).items:
                            if item not in self.state.introduced:
                                payloads.append(self.lesson(item, "new", "new") if g else Introduced(item, "new"))
                        payloads.append(Reviewed(offer, self._answer(offer, now), "self"))
            ask(today.later)
            if not payloads: break
            now = self._apply(now, payloads) + SESSION_GAP
            if out: break
        if not out:
            words = core.plan.words_left(self.state, self.pack, self.ranking, "reading", study_day(now, self.settings), self.settings)
            rec["reading_offered"] = words
            words = int(min(words, (self.budget - spent) / 60 * WPM))
            if words > 0:
                before = len(self.state.reads)
                self._read("reading", words, value["reading"], unknown["reading"], now)
                got = {r.passage for _, r in self.state.reads[before:]}
                rec["read"] = self._words(got); spent += rec["read"] / WPM * 60
        rec["minutes"] = spent / 60
        self.log.append(dict(rec)); self.days.append(DayRecord(self.day, rec["reviews"], rec["failed"], rec["new"]))

    def measure(self):
        at = datetime.combine(self.day - timedelta(days=1 if self.log else 0), datetime.min.time().replace(hour=23), tzinfo=self.settings.zone)
        v = values(self.state, self.pack, self.settings, at, "reading"); u = unknowns(v, self.pack)
        week = self.log[-7:]; mean = lambda k: round(sum(d.get(k, 0) for d in week) / max(1, len(week)), 1)
        day = study_day(at, self.settings); s = self.state
        askable = [c for c, h in s.cards.items() if Card.parse(c).rung in ("recognize", "sentence", GAP)]
        res = dict(day=len(self.log), reviews=mean("reviews"), grammar_reviews=mean("grammar_reviews"),
            fail=round(sum(d.get("failed", 0) for d in week) / max(1, sum(d.get("reviews", 0) for d in week)), 3),
            due_all=due_cards(s.cards, s.marks, s.made_due, day, self.settings),
            due_goal=due_cards({c: s.cards[c] for c in askable}, s.marks, s.made_due, day, self.settings),
            new=mean("new"), new_grammar=mean("new_grammar"), minutes=mean("minutes"), read=mean("read"), offered=mean("reading_offered"),
            days_with_new=sum(d.get("new", 0) > 0 for d in self.log), days_with_reading=sum(d.get("read", 0) > 0 for d in self.log),
            lessons=dict(self.lessons), full=round(100 * float(np.mean(u < .5)), 1), one=round(100 * float(np.mean(u < 1.5)), 1),
            texts=sum(x.sentences >= 3 for x in longest_stretches(v, u, self.pack)))
        old = getattr(self, "old", None)
        if old:
            true = [self._chance(self._traces[c], at) for c in old]
            res["old_true_recall"] = round(float(np.mean(true)), 3); res["old_true_below_half"] = sum(t < .5 for t in true)
            res["old_never_asked"] = sum(c not in self.asked_cards for c in old)
            g = [f"{i}/sentence" for i in self.credited if f"{i}/sentence" in self._traces]
            idx = {c.item: n for n, c in enumerate(self.pack.columns)}
            res["credited_app_value"] = round(float(np.mean([v[idx[Card.parse(c).items[0]]] for c in g if Card.parse(c).items[0] in idx])), 3)
            res["credited_true"] = round(float(np.mean([self._chance(self._traces[c], at) for c in g])), 3)
            res["credited_due_past_90_days"] = sum(c in s.cards and (s.cards[c].memory.due - at).days > 90 for c in g)
            res["credited_asked"] = sum(c in self.asked_cards for c in g)
        return res

def history(card, rng, begin, end, growth, passing, settings, grow_fail=0.3):
    """Reviews a card got in the other app: gaps that grow after a pass and shrink after a miss."""
    day, gap, out = begin, 1.0, []
    while day <= end:
        ok = rng.random() < passing
        out.append((day, ok)); gap = max(1.0, gap * (growth if ok else grow_fail)); day += timedelta(days=max(1, round(gap)))
    return out

def owner(pack, rank, eligible, settings, seed, growth=None, passing=None, pool=None):
    growth, passing, pool = growth or OWNER[0], passing or OWNER[1], pool or OWNER[2]
    sim = Compared(Learner("owner", seed=seed), pack, rank, eligible, settings, OWNER_START)
    rng = random.Random(f"owner{seed}")
    words = [w for w in ranked(rank.frequency, excluded=frozenset(pack.grammar)) if w in rank.teachable][:pool]
    words = rng.sample(words, min(1410, len(words)))
    first, last = date(2024, 6, 1), date(2026, 5, 5)
    span = (last - first).days
    cards = {}
    kanji = [w for w in words if rank.spellings.get(w) is not None]
    both = set(rng.sample(kanji, min(345, len(kanji)))); cloze = set(rng.sample(words, min(1401, len(words)))); listen = set(rng.sample(words, min(91, len(words))))
    begun = {w: first + timedelta(days=int(rng.random() * (span - 20))) for w in words}
    for w in words:
        ids = [Card((w,), rank.spellings.get(w), "recognize").id]
        if w in both: ids.append(Card((w,), None, "recognize").id)
        if w in cloze: ids.append(Card((w,), None, "cloze").id)
        if w in listen: ids.append(Card((w,), None, "listen").id)
        # Words differ in how hard they are, or none would be both well held and still counted.
        ease = min(.99, max(.3, passing + rng.uniform(-EASE_SPREAD, EASE_SPREAD)))
        for c in ids: cards[c] = history(c, rng, begun[w], last, growth, ease, settings)
    for i in IMPORTED:
        cards[f"{i}/sentence"] = history(i, rng, date(2024, 6, 1) + timedelta(days=rng.randrange(150)), date(2025, 1, 31), growth, passing, settings)
        begun[i] = cards[f"{i}/sentence"][0][0]
    cards["i-adjective-forms/undo"] = history("i", rng, date(2024, 9, 1), date(2025, 1, 31), growth, passing, settings); begun["i-adjective-forms"] = date(2024, 9, 1)
    noon = lambda d: datetime(d.year, d.month, d.day, 12, tzinfo=UTC)
    events = [Event(f"r/{w}", noon(d), "renshuu", Introduced(w, "import")) for w, d in begun.items()]
    events += [Event(f"r/{c}/{d}", noon(d), "renshuu", Reviewed(c, ok, "import")) for c, h in cards.items() for d, ok in h]
    events += [Event(f"t/{i}", datetime(2026, 12, 13, 20, tzinfo=settings.zone), "hand", Marked(i, "known", "hand")) for i in TICKS]
    sim.reviews_imported = sum(map(len, cards.values()))
    sim.events = events; sim.state = derive(events, settings)
    at = datetime(2026, 12, 27, 20, tzinfo=settings.zone)
    for c in cards:
        if not c.endswith("/recognize"): continue
        m = sim.state.cards[c].memory; r = min(.999, recall(m, at, settings))
        sim._trace(c, _Trace((at - m.last_review) / timedelta(days=1) / -math.log2(r), m.last_review))
    for i in {*IMPORTED, *TICKS}:
        g = pack.grammar.get(i)
        if g is None or g.kind != "use": continue
        # Weak: the learner understands the form about two times in five when the simulation starts.
        seen = datetime(2025, 1, 15, 12, tzinfo=UTC)
        sim._trace(f"{i}/sentence", _Trace((at - seen) / timedelta(days=1) / -math.log2(GRAMMAR_RECALL), seen))
    sim.old = [c for c in cards if c.endswith("/recognize")]
    return sim

GRAMMAR_RECALL = 0.4
EASE_SPREAD = 0.3
OWNER = (4, 0.70, 2200)

def totals(sim, at):
    s, st = sim.state, sim.settings
    rec = [recall(s.cards[c].memory, at, st) for c in sim.old]
    v = values(s, sim.pack, st, at, "reading"); u = unknowns(v, sim.pack)
    return dict(reviews=sim.reviews_imported, cards=len(s.cards), recognize=len(sim.old), median_recall=round(float(np.median(rec)), 3), below70=round(float(np.mean(np.array(rec) < .7)), 3),
        due=due_cards(s.cards, s.marks, s.made_due, study_day(at, st), st), full=round(100 * float(np.mean(u < .5)), 1), exactly_one=round(100 * float(np.mean((u >= .5) & (u < 1.5))), 1))

def load(path):
    pack = read_pack(path); eligible = read_eligible(path); settings = Settings(zone=ZoneInfo("Europe/Istanbul"))
    return pack, ranking(pack, settings, eligible, gaps(read_word_pages(), pack)), eligible, settings

def run(loaded, who, behaviour, budget, *rest):
    seed = int(rest[0]) if rest else {"beginner": 3, "owner": 7, "importer": 2}[who]
    days = [int(x) for x in (rest[1].split(",") if len(rest) > 1 else (7, 28, 84))]
    b = math.inf if budget == "full" else float(budget) * 60
    credited = ()
    if who == "owner": sim = owner(*loaded, seed); credited = sorted({*IMPORTED, *TICKS, "i-adjective-forms"})
    elif who == "beginner": sim = Compared(Learner("regular", seed=seed), *loaded, START)
    else:
        base = importer(*loaded); base.__class__ = Compared; sim = base
    sim.setup(behaviour, b, credited)
    result = dict(who=who, behaviour=behaviour, budget=budget, seed=seed, start=sim.measure() if who == "owner" else None, cells=[])
    if who == "owner": result["totals"] = totals(sim, datetime(2026, 12, 13, 20, tzinfo=sim.settings.zone))
    began = time.time()
    for d in days:
        sim.run(d - len(sim.log)); result["cells"].append(sim.measure())
        if d == days[0]:
            g = sim.pack.grammar; l = sim.first_list
            result["day1"] = dict(asked=len(l), grammar_at=[(n + 1, Card.parse(c).items[0]) for n, c in enumerate(l) if Card.parse(c).items[0] in g])
        result["log"] = sim.log; result["unready"] = sim.unready; result["seconds"] = round(time.time() - began)
        OUT.mkdir(exist_ok=True)
        (OUT / f"{who}-{behaviour}-{budget}-{seed}.json").write_text(json.dumps(result, default=float))
    print({k: x for k, x in result.items() if k not in ("log",)})

if __name__ == "__main__": run(load(Path(sys.argv[1])), *sys.argv[2:])
