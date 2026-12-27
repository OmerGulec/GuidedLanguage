"""Pace while the pile lasts: the plan as revised (credited lessons first, cards restarted, three
lessons a day in all, no reordering), with new words held back by several rules.
pace.py PACK JOBS_FILE ; a job is: learner cap hold budget seed [extras,...]
hold: none | fixedN (no new words for N days) | qN (new words only on days that begin with at most N
cards to ask) ; extras: gaps (old words' gap cards wait too), oldfirst (old words before new ones),
goaldue (reading halves only on cards the app asks), today (the app as it is: no plan)"""
import json, math, sys, time
from collections import Counter
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
import numpy as np
import compare as c
import core.plan, core.state
from core.cards import FIRST_RUNGS, GAP, Card
from core.days import study_day
from core.events import Introduced, Reviewed
from core.memory import review
from core.unknowns import unknowns
from core.values import values
from sim.learner import MODALITIES, SESSION_GAP, SESSIONS_PER_DAY, DayRecord, Learner
from sim.learners import START

OUT = Path("/home/user/review/numbers/results-pace"); OUT.mkdir(exist_ok=True)
LESSON = 270            # a median lesson is about 770 English words and 520 Japanese characters
LESSONS_A_DAY = 3
REPORT = (7, 28, 84)

class Paced(c.Compared):
    def prepare(self, cap, hold, budget, extras, credited):
        c.FLAGS.update(grammar_first=False, word_cap=None, goal_only="goaldue" in extras)
        self.settings = replace(self.settings, review_cap=cap)
        self.hold, self.budget, self.extras, self.plan_on = hold, budget, extras, "today" not in extras
        place = lambda i: (self.pack.grammar[i].position is None, self.pack.grammar[i].position or 0)
        self.credited = sorted(credited, key=place)
        self.pending = list(self.credited) if self.plan_on else []
        c.WAIT.clear(); c.WAIT.update(self.pending)
        self.old_words = {Card.parse(x).items[0] for x in getattr(self, "old", [])}
        self.log, self.taught, self.asked_cards, self.lessons = [], set(), set(), Counter()

    def queue(self, now):
        """Every card the app would ask today with no limit on the day."""
        asked, later = c._reviews(self.shown(), self.ranking, self.learner.goal, self.learner.situation, replace(self.settings, review_cap=10**9), now)
        return [*asked, *later]

    def shown(self):
        cards, marks = c.visible(self.state.cards, self.state.marks)
        return replace(self.state, cards=cards, marks=marks)

    def kind(self, card):
        p = Card.parse(card)
        if p.items[0] in self.pack.grammar: return "grammar"
        return ("old " if p.items[0] in self.old_words else "new ") + ("gap" if p.rung == GAP else "word")

    def _study_day(self):
        now = self._study_time(); n = len(self.log); spent = 0.0; out = False
        rec = Counter(); grammar = self.pack.grammar; pack = self.pack
        value = {m: values(self.state, pack, self.settings, now, m) for m in MODALITIES}
        unknown = {m: unknowns(value[m], pack) for m in MODALITIES}
        begin = self.queue(now); rec["queue"] = len(begin)
        for k in Counter(map(self.kind, begin)).items(): rec["due " + k[0]] = k[1]
        h = self.hold
        words_wait = (h.startswith("fixed") and n < int(h[5:])) or (h.startswith("q") and len(begin) > int(h[1:]))
        rec["held"] = int(words_wait)

        def pay(cost):
            nonlocal spent, out
            if out or spent + cost > self.budget: out = True; return False
            spent += cost; return True

        for session in range(SESSIONS_PER_DAY):
            payloads = []
            if session == 0 and self.pending:
                for item in self.pending[:LESSONS_A_DAY]:
                    if not pay(LESSON): break
                    payloads.append(Introduced(item, "explanation")); self.lessons["credited"] += 1
                    self.pending.remove(item); c.WAIT.discard(item); rec["credited"] += 1
                if payloads:
                    now = self._apply(now, payloads); cards = dict(self.state.cards)
                    for p in payloads:
                        if grammar[p.item].kind != "use": continue
                        m = review(None, False, now - timedelta(minutes=15), self.settings)
                        cards[f"{p.item}/sentence"] = core.state.CardState(m, now, study_day(now, self.settings) - timedelta(days=1), False, False, 0, False)
                    self.state = replace(self.state, cards=cards); payloads = []
            settings = self.settings
            if self.plan_on:
                settings = replace(settings, grammar_cap=max(0, min(settings.grammar_cap, LESSONS_A_DAY - rec["credited"])))
            today = core.plan.plan(self.state, pack, self.ranking, self.learner.goal, self.learner.situation, settings, now)
            isg = lambda o: o in grammar or Card.parse(o).items[0] in grammar
            first = lambda o: o in grammar or Card.parse(o).rung in FIRST_RUNGS
            unlocked = [o for o in today.new if not first(o)]; fresh = [o for o in today.new if first(o)]
            if words_wait:
                fresh = [o for o in fresh if isg(o)]
                if "gaps" in self.extras: unlocked = []
            reviews = list(today.reviews)

            def ask(cards):
                for card in cards:
                    if not pay(c.CARD): return
                    passed = self._answer(card, now); self.asked_cards.add(card)
                    payloads.append(Reviewed(card, passed, "self"))
                    rec["reviews"] += 1; rec["failed"] += not passed; rec["asked " + self.kind(card)] += 1

            for item in today.reteach:
                g = item in grammar
                if not pay(LESSON if g else c.WORD): break
                payloads.append(Introduced(item, "reteach")); self.lessons["again"] += g
            ask([*reviews, *unlocked])
            for offer in fresh:
                g = isg(offer)
                if not pay(LESSON if g else c.WORD): break
                rec["new grammar" if g else "new words"] += 1
                if offer in grammar: payloads.append(Introduced(offer, "new")); continue
                for item in Card.parse(offer).items:
                    if item not in self.state.introduced: payloads.append(Introduced(item, "new"))
                payloads.append(Reviewed(offer, self._answer(offer, now), "self"))
            ask(today.later)
            if not payloads: break
            now = self._apply(now, payloads) + SESSION_GAP
            if out: break
        if not out:
            words = core.plan.words_left(self.state, pack, self.ranking, "reading", study_day(now, self.settings), self.settings)
            words = int(min(words, (self.budget - spent) / 60 * c.WPM))
            if words > 0:
                before = len(self.state.reads); self._read("reading", words, value["reading"], unknown["reading"], now)
                rec["read"] = self._words({r.passage for _, r in self.state.reads[before:]}); spent += rec["read"] / c.WPM * 60
        rec["left"] = len(self.queue(now)); rec["minutes"] = spent / 60
        self.log.append(dict(rec)); self.days.append(DayRecord(self.day, rec["reviews"], rec["failed"], 0))

    def cell(self):
        m = c.Compared.measure(self) if False else None
        at = self.events[-1].at; v = values(self.state, self.pack, self.settings, at, "reading"); u = unknowns(v, self.pack)
        week = self.log[-7:]; mean = lambda k: round(sum(d.get(k, 0) for d in week) / len(week), 1)
        r = dict(day=len(self.log), minutes=mean("minutes"), reviews=mean("reviews"), queue=self.log[-1]["queue"], left=self.log[-1]["left"],
            words=sum(d.get("new words", 0) for d in self.log), grammar=sum(d.get("new grammar", 0) for d in self.log), credited=self.lessons["credited"],
            read=mean("read"), read_days=sum(d.get("read", 0) > 0 for d in self.log), full=round(100 * float(np.mean(u < .5)), 1), one=round(100 * float(np.mean(u < 1.5)), 1),
            asked={k[6:]: mean(k) for k in ("asked grammar", "asked old word", "asked old gap", "asked new word", "asked new gap")},
            waiting={k[4:]: self.log[-1].get(k, 0) for k in ("due grammar", "due old word", "due old gap", "due new word", "due new gap")})
        if getattr(self, "old", None):
            true = [self._chance(self._traces[x], at) for x in self.old]
            r["old_below_half"] = sum(t < .5 for t in true); r["old_recall"] = round(float(np.mean(true)), 3); r["old_never_asked"] = sum(x not in self.asked_cards for x in self.old)
        return r

_plain = core.plan._reviews
def old_first(state, rank, goal, situation, settings, now):
    """Today's order, but words from the other app before words met here."""
    asked, later = c.reviews(state, rank, goal, situation, replace(settings, review_cap=10**9), now)
    today = study_day(now, settings)
    held = state.cards
    step = [x for x in asked if x in held and held[x].memory.phase != "review" and study_day(held[x].memory.due, settings) == today]
    rest = [x for x in asked if x not in set(step)]
    rest.sort(key=lambda x: SIM.kind(x).startswith("new"))
    done = sum(study_day(h.asked, settings) == today and h.learned < today for h in held.values())
    return (*step, *rest[: max(0, settings.review_cap - done)]), later
SIM = None

def run(loaded, who, cap, hold, budget, seed, extras=""):
    global SIM
    t = time.time(); extras = set(filter(None, extras.split(","))); seed = int(seed)
    b = math.inf if budget == "full" else float(budget) * 60
    if who == "owner":
        sim = c.owner(*loaded, seed); credited = sorted({*c.IMPORTED, *c.TICKS, "i-adjective-forms", "te-ta"})
    else: sim, credited = c.Compared(Learner("regular", seed=seed), *loaded, START), []
    sim.__class__ = Paced; sim.prepare(int(cap), hold, b, extras, credited); SIM = sim
    core.plan._reviews = old_first if "oldfirst" in extras else c.reviews
    cells = []
    for d in REPORT: sim.run(d - len(sim.log)); cells.append(sim.cell())
    log = sim.log; day = lambda k: next((i + 1 for i, d in enumerate(log) if d.get(k, 0) > 0), None)
    cleared = next((i + 1 for i, d in enumerate(log) if d["left"] <= 10), None)
    opened = day("new words")
    name = "-".join([who, cap, hold, budget, str(seed), *sorted(extras)])
    head = dict(job=name, cleared=cleared, first_word=opened, first_grammar=day("new grammar"), first_reading=day("read"), held_after_opening=sum(d["held"] for d in log[(opened or 1) - 1:]),
        longest_queue_after=max((d["queue"] for d in log[(cleared or len(log)) - 1:]), default=None), days_with_words=sum(d.get("new words", 0) > 0 for d in log), week1=cells[0]["minutes"], seconds=round(time.time() - t))
    (OUT / f"{name}.json").write_text(json.dumps(dict(head=head, cells=cells, log=log), default=float))
    print(json.dumps(head), flush=True)

if __name__ == "__main__":
    loaded = c.load(Path(sys.argv[1]))
    for job in Path(sys.argv[2]).read_text().splitlines():
        if job.strip():
            try: run(loaded, *job.split())
            except Exception as e: print("FAILED", job, repr(e), flush=True); raise
