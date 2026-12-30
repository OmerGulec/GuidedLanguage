"""What can be read at each day's end, worked out again from a history: writes days.json.
From server/: uv run python ../docs/brainstorm/2026-12-30/you/measure.py [NAME...]"""

import json
import sys
import time
from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

sys.path[:0] = [str(Path.cwd()), str(Path(__file__).resolve().parent)]

import learners  # noqa: E402
from api.library import gaps, other_spellings  # noqa: E402
from api.word_pages import read_word_pages  # noqa: E402
from core.candidates import ranking  # noqa: E402
from core.days import end_of, study_day  # noqa: E402
from core.events import Introduced, Read, Reviewed  # noqa: E402
from core.settings import Settings  # noqa: E402
from core.state import EMPTY, advance  # noqa: E402
from core.stretches import FEWEST_WORDS, MOST_UNKNOWNS  # noqa: E402
from core.unknowns import unknowns  # noqa: E402
from core.values import values  # noqa: E402
from store.pack import read_eligible, read_pack  # noqa: E402
from store.paths import PACK  # noqa: E402

OUT = Path(__file__).resolve().parent / "days.json"
SETTINGS = Settings(zone=ZoneInfo("Europe/Istanbul"))
KINDS = {"Chats": ("rpc", "mpc"), "Manga": ("manga",), "Talk at work": ("bsd",), "Visual novels": ("vn",), "Stories": ("scp",)}
SAMPLE = 2000
NOTHING_UNKNOWN = 0.5


def lines_by_kind(pack) -> dict[str, np.ndarray]:
    """Every line of texts of each kind that counts, in the order of its id."""
    source = np.repeat(pack.text_sources, np.diff(pack.text_starts))
    found = {}
    for kind, names in KINDS.items():
        lines = np.unique(pack.text_lines[np.isin(source, [pack.sources.index(name) for name in names])])
        lines = lines[pack.passage_words[lines] >= FEWEST_WORDS]
        found[kind] = np.array(sorted(lines.tolist(), key=lambda line: pack.passages[line]))
    return found


def cut(pack, lines: np.ndarray):
    """The pack with these lines alone, as far as values and unknowns read it."""
    place = np.full(len(pack.passages), -1)
    place[lines] = np.arange(len(lines))
    at = place[pack.appearance_passages]
    kept = at >= 0
    columns, renumbered = np.unique(pack.appearance_columns[kept], return_inverse=True)
    return replace(
        pack,
        passages=tuple(pack.passages[line] for line in lines),
        columns=tuple(pack.columns[column] for column in columns),
        appearance_passages=at[kept].astype(np.int32),
        appearance_columns=renumbered.astype(np.int32),
        appearance_probabilities=pack.appearance_probabilities[kept],
    )


class Measure:
    def __init__(self, pack, order, by_kind: dict[str, np.ndarray]) -> None:
        lines = np.unique(np.concatenate(list(by_kind.values())))
        self.pack, self.order = cut(pack, lines), order
        self.at = {kind: np.searchsorted(lines, found) for kind, found in by_kind.items()}
        word = np.array([column.item not in pack.grammar for column in self.pack.columns])
        self.is_word = word[self.pack.appearance_columns].astype(float)

    def of(self, state, day) -> dict[str, dict[str, float]]:
        small = self.pack
        held = values(state, small, self.order.spellings, SETTINGS, end_of(day, SETTINGS), "reading").counted
        unknown = unknowns(held, small)
        count = len(small.passages)
        words = np.bincount(small.appearance_passages, weights=self.is_word, minlength=count)
        missed = self.is_word * (1 - held[small.appearance_columns])
        missing = np.bincount(small.appearance_passages, weights=missed, minlength=count)

        def share(true: np.ndarray) -> float:
            return round(float(true.mean()), 4)

        return {
            kind: {
                "all": share(unknown[at] < NOTHING_UNKNOWN),
                "one": share((unknown[at] >= NOTHING_UNKNOWN) & (unknown[at] < MOST_UNKNOWNS)),
                "words": share(missing[at] < NOTHING_UNKNOWN),
                "token": round(float(1 - missing[at].sum() / words[at].sum()), 4),
            }
            for kind, at in self.at.items()
        }


def imported(event) -> bool:
    payload = event.payload
    return "import" in (getattr(payload, "method", None), getattr(payload, "reason", None))


def work(events, before, pack) -> dict[str, int]:
    """A day's reviews by the first answer to each card, and what was new and read."""
    first: dict[str, bool] = {}
    new, read, answers = set(), set(), 0
    for event in events:
        match event.payload:
            case Reviewed(card=card, passed=passed) if not imported(event):
                answers += 1
                if card in before.cards:
                    first.setdefault(card, passed)
            case Introduced(item=item, reason="new"):
                new.add(item)
            case Read(passage=passage):
                read.add(pack.passage_index[passage])
            case _:
                pass
    words = int(sum(pack.passage_words[line] for line in read))
    return {"answers": answers, "reviews": len(first), "right": sum(first.values()), "new": len(new), "read": words}


def days(events, measure: Measure, pack, gap_words) -> tuple[list[dict], object]:
    by_day = defaultdict(list)
    for event in events:
        by_day[study_day(event.at, SETTINGS)].append(event)
    first = min(study_day(event.at, SETTINGS) for event in events if not imported(event))
    began = time.time()
    state = advance(EMPTY, [e for day in sorted(by_day) if day < first for e in by_day[day]], SETTINGS, gap_words)
    eve = first - timedelta(days=1)
    out = [{"day": eve.isoformat(), **measure.of(state, eve)}]
    day = first
    while day <= max(by_day):
        done = work(by_day.get(day, []), state, pack)
        state = advance(state, by_day.get(day, []), SETTINGS, gap_words)
        out.append({"day": day.isoformat(), **done, **measure.of(state, day)})
        day += timedelta(days=1)
    print(f"  {len(events)} events, {len(out)} days in {time.time() - began:.1f} s", flush=True)
    return out, state


def main(names: list[str]) -> None:
    pack, eligible, pages = read_pack(PACK), read_eligible(PACK), read_word_pages()
    order = ranking(pack, SETTINGS, eligible, gaps(pages, pack), other_spellings(pages))
    lines = lines_by_kind(pack)
    sample = Measure(pack, order, {kind: np.sort(found[:SAMPLE]) for kind, found in lines.items()})
    whole = Measure(pack, order, {kind: np.sort(found) for kind, found in lines.items()})
    made = {
        "owner size": lambda: learners.owner_size(pack, order, eligible, SETTINGS, 95),
        "beginner": lambda: learners.beginner(pack, order, eligible, SETTINGS, 60),
        "after a break": lambda: learners.after_a_break(pack, order, eligible, SETTINGS),
        "twice a week": lambda: learners.twice_a_week(pack, order, eligible, SETTINGS, 13),
    }
    kept = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for name in names or made:
        print(name, flush=True)
        kept[name], state = days(made[name]().events, sample, pack, order.gaps)
        last = kept[name][-1]
        began = time.time()
        every = whole.of(state, date.fromisoformat(last["day"]))
        took = time.time() - began
        off = max(abs(every[k][of] - last[k][of]) for k in KINDS for of in ("all", "one"))
        print(f"  from the whole library in {took:.2f} s; the sample is {100 * off:.1f} of 100 off at most", flush=True)
    rows = (f"{json.dumps(n)}: [\n" + ",\n".join(json.dumps(d, separators=(",", ":")) for d in v) + "\n]" for n, v in kept.items())
    OUT.write_text("{\n" + ",\n".join(rows) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
