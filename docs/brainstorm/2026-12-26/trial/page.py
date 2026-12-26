"""Makes trial.html from words.json and entries.json: the 50 words asked and shown as in
word-round.html, whose styles it borrows. The page itself is page.template.html.

`uv run python .../trial/page.py` from `server/`."""

import html
import json
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
PACK = HERE.parents[3] / "data" / "packs" / "test" / "pack.sqlite"
# Read alone in kana, かける is taken for another verb, so its accent here would be a guess.
ACCENT_UNKNOWN = {"かける"}


def printed(text: str, ruby: list[tuple[int, int, str]], start: int, end: int, marked: str) -> str:
    """The text with readings over its kanji, but none over the word itself, which `marked` holds."""

    def run(first: int, last: int) -> str:
        out, at = "", first
        for r_start, r_end, kana in sorted(ruby):
            if at <= r_start and r_end <= last:
                out += html.escape(text[at:r_start])
                out += f"<ruby>{text[r_start:r_end]}<rt>{kana}</rt></ruby>"
                at = r_end
        return out + html.escape(text[at:last])

    return run(0, start) + marked + run(end, len(text))


def write_page(shown: list[dict[str, object]], path: Path) -> None:
    drawing = (HERE.parent / "word-round.html").read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", drawing, re.DOTALL)
    if style is None:
        raise ValueError("word-round.html has lost its style")
    page = (
        (HERE / "page.template.html")
        .read_text(encoding="utf-8")
        .replace("/*STYLE*/", style[0].removeprefix("<style>").removesuffix("</style>"))
        .replace("/*WORDS*/", json.dumps(shown, ensure_ascii=False).replace("</", "<\\/"))
    )
    path.write_text(page, encoding="utf-8", newline="\n")


def main() -> None:
    words = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
    entries = json.loads((HERE / "entries.json").read_text(encoding="utf-8"))
    pack = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)

    shown = []
    for word, entry in zip(words, entries, strict=True):

        def rubies(passage: str) -> list[tuple[int, int, str]]:
            return pack.execute(
                "select start, end, kana from ruby where passage = ?", (passage,)
            ).fetchall()

        passage = entry["sentence"]
        text, english = word["sentences"][passage]
        span = pack.execute(
            "select min(start), min(end) from occurrences where passage = ? and item = ?",
            (passage, word["id"]),
        ).fetchone()
        start, end = span if span[0] is not None else (0, len(word["word"]))
        item = {
            **{k: entry[k] for k in ("word", "means", "hook", "kanji", "mixed", "picture")},
            "reading": word["readings"][0],
            "drop": None
            if word["accent"] is None or word["word"] in ACCENT_UNKNOWN
            else int(word["accent"].split(",")[0]),
            "missed": word["missed"],
            "asked": word["asked"],
            "wrongReadings": entry["wrong_readings"],
            "wrongMeanings": entry["wrong_meanings"],
            "sentence": [
                printed(text, rubies(passage), start, end, f"<mark>{text[start:end]}</mark>"),
                english,
            ],
            "gap": None,
        }
        if gap := entry["gap"]:
            text, english = word["sentences"][gap["sentence"]]
            start = text.index(gap["answer"])
            end = start + len(gap["answer"])
            blank = '<span class="gap">&nbsp;</span>'
            item["gap"] = {
                "sentence": printed(text, rubies(gap["sentence"]), start, end, blank),
                "whole": printed(
                    text, rubies(gap["sentence"]), start, end, f"<mark>{gap['answer']}</mark>"
                ),
                "english": english,
                "answer": gap["answer"],
                "options": gap["options"],
            }
        shown.append(item)

    write_page(shown, HERE / "trial.html")
    print(len(shown), "words,", sum(w["gap"] is not None for w in shown), "with a gap question")


if __name__ == "__main__":
    main()
