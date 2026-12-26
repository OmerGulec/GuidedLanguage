"""Turns the two trials into the word pages the app reads: `content/ja/words/trial-1.json` and
`trial-2.json`, with a card for each of their kanji in `content/ja/kanji.json`. What only the
trials need stays here: how often the owner missed a word, notes for pictures.

`uv run python .../2026-12-26/to_app.py` from `server/`."""

import json
import re
import sqlite3
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import fugashi

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
PACK = ROOT / "data" / "packs" / "test" / "pack.sqlite"
CONTENT = ROOT / "content" / "ja"
KANJI = re.compile(r"[一-鿿]")
# す is common only through how the library is cut (すべき), and is not to be taught.
NOT_TAUGHT = {"す"}
# Read alone in kana, かける is taken for another verb, so its accent here would be a guess.
ACCENT_UNKNOWN = {"かける"}
# The rule that picks wrong readings found none for these, and a word in kanji is asked its reading.
WRONG_READINGS = {
    "過ごす": ["かごす", "すぎす", "すこす"],
    "聞こえる": ["ききえる", "きごえる", "きこれる"],
    "見つめる": ["みつける", "みとめる", "みづめる"],
}


def katakana(kana: str) -> str:
    return "".join(chr(ord(c) + 96) if "ぁ" <= c <= "ゖ" else c for c in kana)


def analysed_accent(tagger: fugashi.Tagger, word: str, reading: str) -> int | None:
    """The last high mora, 0 where the voice never drops, where the analyser reads the word alone
    as we do. A verb in kana may be another verb."""
    tokens = tagger(word)
    if len(tokens) != 1 or (tokens[0].feature.pos1 == "動詞" and not KANJI.search(word)):
        return None
    found = tokens[0].feature
    if found.kana != katakana(reading) or found.aType in (None, "*", ""):
        return None
    return int(found.aType.split(",")[0])


def gap(
    passage: str, text: str, start: int, end: int, answer: str, others: Iterable[tuple[str, str]]
) -> dict[str, Any]:
    return {
        "passage": passage,
        "start": start,
        "end": end,
        "answer": answer,
        # A choice in dictionary form does not read on into the words after the gap.
        "listed": text[start:end] != answer and text[start] == answer[0],
        "others": [{"form": form, "why": why or None} for form, why in others],
    }


def first_trial(kanji: dict[str, Any]) -> list[dict[str, Any]]:
    words = json.loads((HERE / "trial" / "words.json").read_text(encoding="utf-8"))
    entries = json.loads((HERE / "trial" / "entries.json").read_text(encoding="utf-8"))
    pages: list[dict[str, Any]] = []
    for word, entry in zip(words, entries, strict=True):
        for part in entry["kanji"]:
            keep_kanji(kanji, part["kanji"], part)
        accent = None if word["word"] in ACCENT_UNKNOWN else word["accent"]
        written = entry["gap"]
        question = None
        if written is not None:
            text = word["sentences"][written["sentence"]][0]
            start = text.index(written["answer"])
            question = gap(
                written["sentence"],
                text,
                start,
                start + len(written["answer"]),
                written["answer"],
                [(o["form"], o["not"]) for o in written["options"]],
            )
        pages.append(
            {
                "id": word["id"],
                "word": word["word"],
                "reading": word["readings"][0],
                "accent": None if accent is None else int(accent.split(",")[0]),
                "means": entry["means"],
                "hook": entry["hook"],
                "passage": entry["sentence"],
                "wrong_readings": entry["wrong_readings"],
                "wrong_meanings": entry["wrong_meanings"],
                "mixed": [mixed_up(m) for m in entry["mixed"]],
                "gap": question,
            }
        )
    return pages


def second_trial(kanji: dict[str, Any]) -> list[dict[str, Any]]:
    words = json.loads((HERE / "lean" / "words.json").read_text(encoding="utf-8"))
    written = json.loads((HERE / "lean" / "written.json").read_text(encoding="utf-8"))
    for character, card in written["kanji"].items():
        keep_kanji(kanji, character, card)

    tagger = fugashi.Tagger()
    pages: list[dict[str, Any]] = []
    for word, mine in zip(words, written["words"], strict=True):
        name, sentences = word["word"], word["sentences"]
        if name in NOT_TAUGHT:
            continue
        plain = word["kind"] == "plain"
        shown = word["sentence"] if plain else mine["sentence"]
        if plain and mine.get("sentence") == "bad":
            shown = word["spare"]

        question = None
        if not plain and mine.get("gap"):
            asked = mine["gap"]
            text = sentences[asked["sentence"]][0]
            start = text.index(asked["answer"])
            others = [(o["form"], o["not"]) for o in asked["options"]]
            end = start + len(asked["answer"])
            question = gap(asked["sentence"], text, start, end, asked["answer"], others)
        elif plain and word["asked"] != shown:
            text, _, start, end = sentences[word["asked"]]
            others = [(form, "") for form in word["options"]]
            question = gap(word["asked"], text, start, end, name, others)

        pages.append(
            {
                "id": word["id"],
                "word": name,
                "reading": word["readings"][0],
                "accent": analysed_accent(tagger, name, word["readings"][0]),
                "means": mine.get("means", word["means"]),
                "hook": mine["hook"],
                "passage": shown,
                "wrong_readings": word["wrong_readings"] or WRONG_READINGS.get(name, []),
                "wrong_meanings": mine.get("wrong_meanings", word["wrong_meanings"]),
                "mixed": [mixed_up(m) for m in mine.get("mixed", [])],
                "gap": question,
            }
        )
    return pages


def mixed_up(written: dict[str, str]) -> dict[str, str]:
    return {k: written[k] for k in ("word", "reading", "means", "apart")}


def keep_kanji(cards: dict[str, Any], character: str, card: dict[str, str]) -> None:
    """One card a kanji, the first meaning written for it, with every word it was shown in."""
    kept = cards.setdefault(character, {"means": card["means"], "seen_in": []})
    seen = {"word": card["word"], "reading": card["reading"], "means": card["word_means"]}
    if seen["word"] not in {s["word"] for s in kept["seen_in"]}:
        kept["seen_in"].append(seen)


def write(path: Path, content: object) -> None:
    path.parent.mkdir(exist_ok=True)
    text = json.dumps(content, ensure_ascii=False, indent=1) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    kanji: dict[str, Any] = {}
    batches = {"trial-1": first_trial(kanji), "trial-2": second_trial(kanji)}

    pack = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
    for name, pages in batches.items():
        for page in pages:
            for passage in (page["passage"], *([page["gap"]["passage"]] if page["gap"] else [])):
                if not pack.execute("select 1 from passages where id = ?", (passage,)).fetchone():
                    raise SystemExit(f"{page['word']}: {passage} is not in the pack")
            missing = [k for k in KANJI.findall(page["word"]) if k not in kanji]
            if missing:
                raise SystemExit(f"{page['word']}: no card for {missing}")
        write(CONTENT / "words" / f"{name}.json", pages)
        print(name, len(pages), "words,", sum(p["gap"] is not None for p in pages), "with a gap")
    write(CONTENT / "kanji.json", kanji)
    print(len(kanji), "kanji")


if __name__ == "__main__":
    main()
