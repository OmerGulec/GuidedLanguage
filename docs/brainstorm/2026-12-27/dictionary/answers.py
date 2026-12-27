"""What the server could answer for the Dictionary, for the drawings: the project's own words and
lessons, and a made-up learner with about as many words, reviews and misses as the owner.
From server/: uv run python ../docs/brainstorm/2026-12-27/dictionary/answers.py PACK OUT"""

import json, random, re, sys
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path[:0] = [".", str(HERE.parent / "scripts")]

import compare
from api.library import Viewer, load_library, passage_view, word_view
from api.prose import blocks, taught
from api.ruby import Ruby
from api.word_pages import read_word_pages
from core.cards import FIRST_RUNGS, Card
from core.days import study_day
from core.events import Event, Introduced, Marked, Reviewed
from core.settings import Settings
from core.state import derive, starting
from core.values import value, values
from langs.ja.analyser import Analyser, hiragana
from langs.ja.grammar import Grammar, read_rules
from langs.ja.ruby import _over, japanese
from pipeline.lessons import read_lessons, read_seed_order
from store.paths import CONTENT

ZONE = ZoneInfo("Europe/Istanbul")
SETTINGS = Settings(zone=ZONE)
NOW = datetime(2026, 12, 27, 11, tzinfo=ZONE)
COURSE_WORDS = 5000  # 001
MOST_FOUND = 30
BANDS = [(1, 500), (501, 1000), (1001, 2000), (2001, 5000)]
# The owner's 1,415 words are 772 of the first 993, 406 of the next thousand and 237 past them
# (docs/words.md); how they lie within each is made up.
LEARNED = {(1, 500): 425, (501, 1000): 347, (1001, 2000): 406, (2001, 5000): 237}
RENAMED = {"Later, needed by the library": "A few more for reading"}
# Names proposed in docs/dictionary.md for those that are grammarians' words.
PLAIN = {
    "da": "is", "desu": "is (polite)", "wa.topic": "what it's about", "no.link": "of, 's", "nai": "not",
    "ga.subject": "who or what does it", "o.object": "what it's done to", "ga.object": "what you like, want or can do",
    "ni.target": "to (someone)", "ni.agent": "by (whoever did it)", "to.quote": "what was said or thought",
    "no.nominalizer": "makes a verb a noun", "koto": "makes a verb a noun",
}
FEWEST_MISSES, LAST_ANSWERS, NEXT_WORDS = 3, 10, 10

library = load_library(Path(sys.argv[1]), SETTINGS, read_word_pages())
pages = library.word_pages.by_word
db = library.db()

# The course: grammar in its authored order with its sections, words by how common they are.
folder = CONTENT / "grammar"
lessons = read_lessons(folder)
order = read_seed_order(folder)
sections: list[tuple[str, list[str]]] = []
for line in (folder / "seed-order.txt").read_text().splitlines()[1:]:
    if line.startswith("#"):
        title = line[2:].strip()
        sections.append((RENAMED.get(title, title), []))
    elif line.strip():
        sections[-1][1].append(line.split("\t")[0].strip())
by_name: dict[tuple[str, str], list[str]] = defaultdict(list)
for id, p in pages.items():
    by_name[p.word, p.reading].append(id)
common = []
for line in (HERE.parent.parent / "2026-12-26/lean/common.md").read_text().splitlines():
    m = re.match(r"\d+ (\S+?)(?: (\S+?))?: ([^\[]*)", line)
    if m is None:
        continue
    # Two words may be written and read alike; the list's own meaning says which it has.
    meant = set(re.findall(r"\w+", m[3])) - {"to", "a", "the", "of", "or"}
    alike = {id: len(meant & set(re.findall(r"\w+", pages[id].means))) for id in by_name[m[1], m[2] or m[1]]}
    if any(alike.values()):
        common.append(max(alike, key=lambda id: alike[id]))
known_ids = set(common)
rest = sorted((w for w in library.ranking.teachable if w not in library.pack.grammar and w not in known_ids), key=lambda w: (-library.ranking.frequency[w], w))
words = list(dict.fromkeys(common + rest))


def history_like_the_owners(seed: int) -> list[Event]:
    rng = random.Random(f"dictionary{seed}")
    first, last = date(2024, 6, 1), date(2026, 5, 5)
    growth, passing, _ = compare.OWNER
    noon = lambda d: datetime(d.year, d.month, d.day, 12, tzinfo=UTC)
    events = []
    def brought(item, card, ease, begin, end):
        events.append(Event(f"i/{item}", noon(begin), "renshuu", Introduced(item, "import")))
        for d, ok in compare.history(card, rng, begin, end, growth, ease, SETTINGS):
            events.append(Event(f"r/{card}/{d}", noon(d), "renshuu", Reviewed(card, ok, "import")))
    # Mostly the common words, as anybody's are, and none much harder than a coin toss.
    brought_words = [w for (low, high), many in LEARNED.items() for w in rng.sample(words[low - 1 : high], many)]
    for w in brought_words:
        ease = min(0.99, max(0.5, passing + 0.02 + rng.uniform(-compare.EASE_SPREAD, compare.EASE_SPREAD)))
        brought(w, f"{w}/recognize", ease, first + timedelta(days=int(rng.random() * 680)), last)
    for g in compare.IMPORTED:
        brought(g, f"{g}/sentence", passing, first + timedelta(days=rng.randrange(150)), date(2025, 1, 31))
    ticked = datetime(2026, 12, 13, 20, tzinfo=ZONE)
    events += [Event(f"t/{g}", ticked, "hand", Marked(g, "known", "hand")) for g in {*compare.TICKS, "i-adjective-forms"}]
    return events


def beginner(met: int) -> list[Event]:
    """Three days in, all of it met here."""
    events = []
    for n, item in enumerate([*words[:met], "da"]):
        at = NOW - timedelta(days=2 - n % 3)
        rung = "sentence" if item == "da" else "recognize"
        events.append(Event(f"i/{item}", at, "app", Introduced(item, "new")))
        events.append(Event(f"r/{item}", at + timedelta(minutes=5), "app", Reviewed(f"{item}/{rung}", True, "self")))
    return events


class Learner:
    def __init__(self, events: list[Event]):
        self.state = derive(events, SETTINGS)
        self.asked, self.missed, self.last, self.answers = Counter(), Counter(), {}, defaultdict(list)
        for e in sorted(events, key=lambda e: e.at):
            if isinstance(e.payload, Reviewed):
                item = Card.parse(e.payload.card).items[0]
                self.asked[item] += 1
                self.missed[item] += not e.payload.passed
                self.last[item] = (e.at, e.payload.passed)
                self.answers[item].append(e.payload.passed)
        self.cards = {Card.parse(c).items[0]: h for c, h in self.state.cards.items() if Card.parse(c).rung in FIRST_RUNGS}

    def worth(self, item: str) -> float | None:
        held, mark = self.cards.get(item), self.state.marks.get(item)
        if held is None and mark is None:
            return None
        return value(held if held is not None else starting(item, mark, SETTINGS), NOW, SETTINGS)

    def status(self, item: str) -> str | None:
        if item in lessons and lessons[item].header.kind == "system":
            return None
        worth = self.worth(item)
        if worth is None:
            return "to come"
        return "held" if worth == 1 else "fading" if worth > 0 else "missed"

    def misses(self, item: str) -> int:
        """Of its last ten answers."""
        return self.answers[item][-LAST_ANSWERS:].count(False)

    def most_missed(self) -> list[str]:
        often = [i for i in self.answers if self.misses(i) >= FEWEST_MISSES]
        return sorted(often, key=lambda i: (-self.misses(i), -self.missed[i], i))[:50]

    def counts(self) -> dict:
        def tally(items, total):
            n = Counter(self.status(i) for i in items)
            met = n["held"] + n["fading"] + n["missed"]
            return {"held": n["held"], "fading": n["fading"], "missed": n["missed"], "to come": total - met}
        asked = [g for g in order if self.status(g) is not None]
        return {"words": tally(words, COURSE_WORDS), "grammar": tally(asked, len(asked)), "often": len(self.most_missed())}


def grammar_row(who: Learner, id: str) -> dict:
    head = lessons[id].header
    form = lessons.get(head.form) if head.form else None
    written = head.written or (form.header.written if form else None)
    return {"kind": "grammar", "id": id, "status": who.status(id), "written": written, "name": PLAIN.get(id, head.name)}


def word_row(who: Learner, id: str) -> dict:
    page, row = pages.get(id), word_view(library, id)
    written = page.word if page else (row.spellings or row.readings)[0]
    reading = page.reading if page else row.readings[0]
    return {"kind": "word", "id": id, "status": who.status(id), "written": written,
            "reading": None if reading == written else reading,
            "means": page.means if page else "; ".join(row.meaning[:2])}


def banded(who: Learner, *shown: str) -> list[dict]:
    out = []
    for low, high in BANDS:
        found = [w for w in words[low - 1 : high] if who.status(w) in shown]
        if shown == ("fading",):
            found.sort(key=lambda w: who.worth(w))
        rows = [word_row(who, w) for w in found]
        out.append({"from": low, "to": high, "rows": rows})
    return [b for b in out if b["rows"]]


def next_lessons(who: Learner, count: int = 3) -> list[str]:
    out: list[str] = []
    def wants(id):
        if id in out or lessons[id].header.kind == "system" or id in who.state.taught: return
        for p in lessons[id].header.after:
            if who.status(p) == "to come": wants(p)
        out.append(id)
    for id in order:
        if who.status(id) != "to come" and id not in who.state.taught: wants(id)
        if len(out) >= count: break
    return out[:count]


analyser, rules = Analyser(), Grammar(read_rules(folder / "rules.tsv"))
by_spelling: dict[str, list[str]] = defaultdict(list)
for w in words:
    page, row = pages.get(w), word_view(library, w)
    names = {page.word, page.reading} if page else set()
    names |= set(row.spellings) | set(row.readings) if row else set()
    for s in names: by_spelling[s].append(w)


def parts_of(who: Learner, typed: str) -> list[dict]:
    """What an inflected form is made of: the word, then the grammar on it."""
    tokens, found = analyser.tokens(typed), []
    taken = {i for f in rules.find(tokens) for i in f.tokens}
    for i, t in enumerate(tokens):
        if i in taken: continue
        for form in (t.base, t.lemma):
            if by_spelling.get(form):
                found.append((t.start, word_row(who, by_spelling[form][0]))); break
    for f in rules.find(tokens):
        found += [(f.start, grammar_row(who, u)) for u in f.uses]
    return [r for _, r in sorted(found, key=lambda x: x[0])]


def in_english(who: Learner, typed: str) -> list[dict]:
    exact, near = [], []
    for w in words:
        page, row = pages.get(w), word_view(library, w)
        senses = [page.means] if page else list(row.meaning)
        whole = {re.sub(r"\(.*?\)", "", p).strip().removeprefix("to ") for s in senses for p in re.split("[;,]", s)}
        if typed in whole: exact.append(w)
        elif any(re.search(rf"\b{typed}\b", s) for s in senses): near.append(w)
    hits = [i for i in order if re.search(rf"\b{typed}\b", lessons[i].header.name)]
    return [word_row(who, w) for w in (exact + near)] + [grammar_row(who, g) for g in hits]


def with_kanji(who: Learner, typed: str) -> list[dict]:
    return [r for w in words if typed in (r := word_row(who, w))["written"]]


def coming(who: Learner, item: str) -> dict:
    held = who.cards.get(item)
    if item in lessons and who.status(item) != "to come" and item not in who.state.taught: return {"when": "lesson"}
    if held is None: return {"when": "new"}
    days = (study_day(held.memory.due, SETTINGS) - study_day(NOW, SETTINGS)).days
    return {"when": "reviews"} if days <= 0 else {"when": "days", "days": days}


def viewer(who: Learner) -> Viewer:
    return Viewer(who.state, values(who.state, library.pack, SETTINGS, NOW, "reading"), "unknown", SETTINGS)


def sentences(who: Learner, item: str, most: int = 3) -> list[dict]:
    rows = db.execute("select o.passage, min(o.start), max(o.end), length(p.text) from occurrences o join passages p on p.id = o.passage join translations t on t.passage = p.id where o.item = ? and o.probability >= 0.9 group by o.passage having length(p.text) between 7 and 24 order by length(p.text)", [item]).fetchall()
    out = []
    for id, *_ in rows[:most]:
        view = passage_view(library, id, viewer(who), None)
        out.append({"passage": view.model_dump(mode="json", by_alias=True), "marks": [{"start": s.start, "end": s.end} for s in view.spans if item in s.items]})
    return out


def word_page(who: Learner, id: str) -> dict:
    at = who.last.get(id)
    return {"kind": "word", "row": word_row(who, id), "item": word_view(library, id).model_dump(mode="json"), "asked": who.asked[id], "missed": who.missed[id],
            "last": at and at[0].date().isoformat(), "next": coming(who, id), "unmet": None if who.status(id) != "to come" else "learnable", "examples": sentences(who, id)}


def joined(tokens):
    """Tokens that make one listed word together, as one: 自転車 is not 自転 and 車."""
    out = []
    for t in tokens:
        if out and by_spelling.get(out[-1].surface + t.surface):
            t = replace(t, surface=out[-1].surface + t.surface, base=out[-1].surface + t.surface, surface_reading=out[-1].surface_reading + t.surface_reading, start=out[-1].start)
            out.pop()
        out.append(t)
    return out


def readings(who: Learner, text: str) -> list[Ruby]:
    """The readings over a lesson's kanji, but for the words the learner knows. The test pack has
    older lessons, so they are read here from the lesson's own file."""
    out = []
    for start, end in japanese(text):
        for t in joined(analyser.tokens(text[start:end])):
            item = next(iter(by_spelling.get(t.base) or by_spelling.get(t.lemma) or []), None)
            if item is None or who.status(item) not in ("held", "fading"):
                out += [Ruby(start=start + t.start + r.start, end=start + t.start + r.end, kana=r.kana) for r in _over(t.surface, hiragana(t.surface_reading), 0, None)]
    return out


def lesson(who: Learner, id: str) -> dict:
    head, form = lessons[id].header, lessons.get(lessons[id].header.form or "")
    over = lambda text: readings(who, text)
    printed = lambda text: None if text is None else {"text": text, "ruby": [r.model_dump() for r in over(text)]}
    said = lambda text: [b.model_dump() for b in taught(blocks(text, over))]
    return {"kind": "grammar", "id": id, "grammar": head.kind, "name": printed(PLAIN.get(id, head.name)), "written": printed(grammar_row(who, id)["written"]),
            "key": printed(head.key), "lesson": said(lessons[id].text), "form": form and {"name": form.header.name, "body": said(form.text)}}


def grammar_page(who: Learner, id: str) -> dict:
    head = lessons[id].header
    same = [g for g in order if g != id and head.form and lessons[g].header.form == head.form]
    met = [g for g in same if who.status(g) != "to come"]
    at = who.last.get(id)
    return {"kind": "grammar", "row": grammar_row(who, id), "item": lesson(who, id), "asked": who.asked[id], "missed": who.missed[id],
            "last": at and at[0].date().isoformat(), "next": coming(who, id), "examples": sentences(who, id),
            "after": [grammar_row(who, g) for g in lessons[id].prerequisites],
            "before": [grammar_row(who, g) for g in order if id in lessons[g].prerequisites],
            "same": [grammar_row(who, g) for g in met], "same_to_come": len(same) - len(met)}


if __name__ == "__main__":
    owner, new = Learner(history_like_the_owners(int(sys.argv[3]) if len(sys.argv) > 3 else 21)), Learner(beginner(9))
    print(owner.counts(), new.counts())
    print("next", next_lessons(owner), "reviews", sum(owner.asked.values()))
    out = {
        "counts": owner.counts(), "beginner": new.counts(), "next": next_lessons(owner),
        "course": [{"title": t, "rows": [grammar_row(owner, i) for i in ids]} for t, ids in sections],
        "fading": banded(owner, "fading"), "to come": banded(owner, "to come"), "learned": banded(owner, "held", "fading", "missed"),
        "often": [{**(grammar_row if i in lessons else word_row)(owner, i), "missed": owner.misses(i)} for i in owner.most_missed()],
        "search": {
            "手伝ってもらった": parts_of(owner, "手伝ってもらった"), "帰ってしまった": parts_of(owner, "帰ってしまった"),
            "eat": in_english(owner, "eat"), "want": in_english(owner, "want"), "食": with_kanji(owner, "食"),
        },
    }
    folder_out = Path(sys.argv[2])
    by_word = {word_row(owner, w)["written"]: w for w in reversed(words)}
    # The test pack has fewer than 5,000 words, so the last band, drawn closed, is filled up to its number.
    missing = COURSE_WORDS - len(words)
    out["to come"][-1]["rows"] += [{**out["to come"][-1]["rows"][-1], "id": f"unknown-{n}"} for n in range(missing)]
    course = {"course": out["course"], "next": out["next"], "overview": out["counts"], "show": "all"}
    soon = [r["id"] for b in out["to come"] for r in b["rows"]][:NEXT_WORDS]
    listed = lambda show: {**course, "part": "words", "show": show, "bands": out[show], "next": soon}
    found = lambda typed, parts: {"typed": typed, "found": {"rows": out["search"][typed][:MOST_FOUND], "parts": parts}}
    screens = [
        {"name": "front", "part": "front", **course},
        {"name": "front-beginner", "part": "front", **course, "overview": out["beginner"]},
        {"name": "grammar", "part": "grammar", **course},
        {"name": "grammar-laptop", "part": "grammar", **course, "current": "/dictionary/grammar", "phone": False},
        {"name": "fading", **listed("fading")},
        {"name": "to-come", **listed("to come")},
        {"name": "learned", **listed("learned")},
        {"name": "often", "part": "often", **course, "often": out["often"]},
        {"name": "search-form", "part": "front", **course, **found("手伝ってもらった", True)},
        {"name": "search-english", "part": "front", **course, **found("want", False)},
        {"name": "search-kanji", "part": "front", **course, **found("食", False)},
        {"name": "lesson", "part": "item", "item": grammar_page(owner, "te-morau")},
        {"name": "word", "part": "item", "item": word_page(owner, by_word["手伝う"])},
        {"name": "word-laptop", "part": "item", "item": word_page(owner, by_word["手伝う"]), "phone": False},
    ]
    (folder_out / "screens.json").write_text(json.dumps([{"phone": True, **s} for s in screens], ensure_ascii=False))
    for q, rows in out["search"].items(): print(q, len(rows), [(r["status"], r["written"], r.get("means") or r.get("name")) for r in rows][:5])
    for s in screens[-3:-1]: print(s["name"], s["item"]["row"], [e["passage"]["text"] for e in s["item"]["examples"]], s["item"]["asked"], s["item"]["missed"], s["item"]["last"], s["item"]["next"], [r["name"] for k in ("after", "before", "same") for r in s["item"].get(k, [])])
