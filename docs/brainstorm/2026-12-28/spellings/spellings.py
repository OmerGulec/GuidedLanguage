"""Makes the questions for words' other spellings, a batch at a time (docs/words.md).

From `server/`, with this file's path:
`... spellings.py cut BATCH NUMBER` puts the next spellings of chosen.tsv that are in no batch into the
folder BATCH: words.md for the writer, who follows brief.md and writes written.json;
`... spellings.py ask BATCH` names what a script can fault there, and writes what a checker who
follows check.md reads: questions.md, without its answers, and review.md;
`... spellings.py keep` takes in every batch's corrections and writes content/ja/spellings.json,
the most used first, and the kanji cards that were missing."""

import collections
import csv
import json
import random
import re
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
sys.path += [str(ROOT / "server"), str(ROOT / "docs" / "brainstorm" / "2026-12-26" / "lean")]
from api.word_pages import tell_meanings_apart  # noqa: E402
from material import library as kept_library  # noqa: E402
from material import parsed  # noqa: E402
from readings import faults  # noqa: E402
from store.pack import read_words  # noqa: E402
from store.paths import PACK  # noqa: E402

CONTENT = ROOT / "content" / "ja"
KANJI = re.compile(r"[㐀-䶿一-鿿]")
SENTENCES = 6
CHOICES = "abcd"


def chosen() -> list[dict[str, str]]:
    with (HERE / "chosen.tsv").open(encoding="utf-8", newline="") as file:
        return [*csv.DictReader(file, delimiter="\t")]


def by_use(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """The most used first: by the mean of a spelling's places in the library and in old works, or
    by its place in the library where old works were not counted."""

    def places(count: str) -> dict[str, float]:
        counted = sorted((row for row in rows if row[count]), key=lambda row: -int(row[count]))
        return {row["id"]: n / len(counted) for n, row in enumerate(counted)}

    here, old = places("library"), places("old works")
    return sorted(rows, key=lambda row: here[row["id"]] + old.get(row["id"], here[row["id"]]))


def pages() -> dict[str, Any]:
    return {page["id"]: page for path in (CONTENT / "words").glob("*.json") for page in parsed(path)}


def cut(batch: Path, number: int) -> None:
    held = {row["id"] for path in HERE.glob("*/batch.json") for row in parsed(path)}
    rows = [row for row in chosen() if row["id"] not in held][:number]
    library, written, kanji = kept_library(), pages(), parsed(CONTENT / "kanji.json")
    real: dict[str, set[str]] = collections.defaultdict(set)
    for entry in read_words(PACK):
        for spelling in entry.spellings:
            real[spelling].update(entry.readings)
    missing = {k for row in rows for k in KANJI.findall(row["spelling"]) if k not in kanji}

    lines = [f"Kanji without a card: {'、'.join(sorted(missing)) or 'none'}"]
    for n, row in enumerate(rows, 1):
        word, page = library.words[row["id"]], written.get(row["id"])
        means = word.means if page is None else page["means"]
        usual = row["reading"] if row["first"] == "1" else word.spelling
        lines += ["", f"## {n} {row['spelling']}（{row['reading']}）: {means}. Usually {usual}."]
        others = sorted(real[row["spelling"]] - {row["reading"]})
        if others:
            lines.append(f"Also read, so never wrong: {'、'.join(others)}")
        if page is not None and page["word"] != page["reading"]:
            lines.append(f"Wrong readings of {page['word']}: {'、'.join(page['wrong_readings'])}")
        sentences = []
        if row["first"] == "1":
            spelled = [p for p in word.sentences if p.spelling == row["spelling"]]
            this = replace(word, spelling=row["spelling"], sentences=spelled)
            easiest = library.varied(this, sorted(spelled, key=lambda p: library.order(this, p)))
            places = dict.fromkeys(p.passage for p in (*library.by_rule(this), *easiest))
            sentences = [
                {"passage": passage, "says": " | ".join(library.texts[passage])}
                for passage in [*places][:SENTENCES]
            ]
            lines += [f"{m}. {sentence['says']}" for m, sentence in enumerate(sentences, 1)]
        row |= {"sentences": sentences, "means": means, "usual": usual, "others": others}

    batch.mkdir()
    write(batch / "words.md", "\n".join(lines))
    write(batch / "batch.json", dumped(rows))
    print(len(rows), "spellings,", sum(map(len, lines)), "characters")


def finished(batch: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The batch's rows with what was written for each, corrected, and its kanji cards."""
    written: dict[str, Any] = {}
    kanji: dict[str, Any] = {}
    for name in ("written.json", "corrections.json", "corrections-2.json"):
        if (batch / name).exists():
            found = parsed(batch / name)
            kanji |= found.get("kanji", {})
            for one in found["spellings"]:
                written[one["spelling"]] = written.get(one["spelling"], {}) | one
    rows = parsed(batch / "batch.json")
    times = collections.Counter(row["spelling"] for row in rows)

    def answer(row: dict[str, Any]) -> dict[str, Any]:
        """What was written for it, under its spelling, with its reading where two words share it."""
        spelling, reading = row["spelling"], row["reading"]
        name = spelling if times[spelling] == 1 else f"{spelling}（{reading}）"
        return written[name] | {"spelling": spelling}

    rows = [row | answer(row) for row in rows]
    return [row for row in rows if "left_out" not in row], kanji


def named_faults(row: dict[str, Any]) -> list[str]:
    asked = {"word": row["spelling"], "reading": row["reading"], "wrong_readings": row["wrong"]}
    found = faults(asked, {row["reading"], *row["others"]})
    if len({*row["wrong"]}) != 3:
        found.append("not three wrong readings")
    if row["sentences"] and row.get("sentence") is None:
        found.append("no sentence chosen")
    narrower = row.get("narrower")
    if narrower is not None:
        if len(narrower["wrong"]) != 3:
            found.append("not three wrong meanings")
        try:
            tell_meanings_apart(row["spelling"], narrower["means"], narrower["wrong"])
        except ValueError as fault:
            found.append(str(fault))
    return found


def ask(batch: Path) -> None:
    chance = random.Random(batch.name)
    rows, kanji = finished(batch)
    for row in rows:
        if found := named_faults(row):
            print(f"{row['spelling']} ({row['reading']}): {'; '.join(found)}")

    chance.shuffle(rows)
    questions, review, key = [], [], {}
    for n, row in enumerate(rows, 1):
        narrower = row.get("narrower")
        asked = [("read", row["reading"], row["wrong"])]
        if narrower is not None:
            asked.append(("means", narrower["means"], narrower["wrong"]))
        for kind, right, wrong in asked:
            choices = [right, *wrong]
            chance.shuffle(choices)
            lettered = " | ".join(f"{a} {c}" for a, c in zip(CHOICES, choices, strict=False))
            questions.append(f"{n} {row['spelling']}, {kind}: {lettered}")
            key[f"{n} {kind}"] = CHOICES[choices.index(right)]
        review.append(f"{row['spelling']}（{row['reading']}）: {row['means']}. Usually {row['usual']}.")
        if narrower is not None:
            review.append(f"  narrower: {narrower['means']}. {narrower['apart']}")
        if (number := row.get("sentence")) is not None:
            review.append(f"  {row['sentences'][number - 1]['says']}")
    review += [f"{k}: {c['means']}, as in {c['word']}（{c['reading']}）, {c['word_means']}" for k, c in kanji.items()]
    write(batch / "questions.md", "\n".join(questions))
    write(batch / "review.md", "\n".join(review))
    write(batch / "key.json", json.dumps(key, ensure_ascii=False))
    print(len(questions), "questions")


def keep() -> None:
    batches = [finished(path.parent) for path in sorted(HERE.glob("*/batch.json"))]
    cards = parsed(CONTENT / "kanji.json")
    for _, kanji in batches:
        for character, card in kanji.items():
            seen = {"word": card["word"], "reading": card["reading"], "means": card["word_means"]}
            cards.setdefault(character, {"means": card["means"], "seen_in": [seen]})
    kept = []
    for row in by_use([row for rows, _ in batches for row in rows]):
        narrower, number = row.get("narrower"), row.get("sentence")
        kept.append(
            {
                "id": row["id"],
                "spelling": row["spelling"],
                "reading": row["reading"],
                "first": row["first"] == "1",
                "wrong_readings": row["wrong"],
                "narrower": narrower
                and {
                    "means": narrower["means"],
                    "wrong_meanings": narrower["wrong"],
                    "apart": narrower["apart"],
                },
                "passage": None if number is None else row["sentences"][number - 1]["passage"],
            }
        )
    write(CONTENT / "spellings.json", dumped(kept))
    write(CONTENT / "kanji.json", json.dumps(cards, ensure_ascii=False, indent=1))
    print(len(kept), "spellings,", len(cards), "kanji")


def dumped(rows: list[dict[str, Any]]) -> str:
    return "[\n" + ",\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n]"


def write(path: Path, text: str) -> None:
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case ["cut", batch, number]:
            cut(HERE / batch, int(number))
        case ["ask", batch]:
            ask(HERE / batch)
        case ["keep"]:
            keep()
        case _:
            sys.exit("usage: spellings.py cut BATCH NUMBER | ask BATCH | keep")
