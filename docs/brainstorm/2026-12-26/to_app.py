"""Turns the first trial into word pages the app reads, `content/ja/words/trial-1.json`, with a card
for each of its kanji in `content/ja/kanji.json`. What only the trial needs stays here: how often the
owner missed a word, notes for pictures. The pages of the batches are made by `lean/build.py`.

`uv run python .../2026-12-26/to_app.py` from `server/`."""

import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import fugashi

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
CONTENT = ROOT / "content" / "ja"
KANJI = re.compile(r"[一-鿿]")
# Read alone in kana, かける is taken for another verb, so its accent here would be a guess.
ACCENT_UNKNOWN = {"かける"}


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


def gap(passage: str, start: int, answer: str, others: Iterable[tuple[str, str]]) -> dict[str, Any]:
    return {
        "passage": passage,
        "start": start,
        "end": start + len(answer),
        "answer": answer,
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
            start = word["sentences"][written["sentence"]][0].index(written["answer"])
            others = [(o["form"], o["not"]) for o in written["options"]]
            question = gap(written["sentence"], start, written["answer"], others)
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
    kanji = json.loads((CONTENT / "kanji.json").read_text(encoding="utf-8"))
    pages = first_trial(kanji)
    write(CONTENT / "words" / "trial-1.json", pages)
    write(CONTENT / "kanji.json", kanji)
    print(len(pages), "words,", sum(p["gap"] is not None for p in pages), "with a gap")


if __name__ == "__main__":
    main()
