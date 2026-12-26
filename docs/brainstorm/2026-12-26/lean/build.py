"""Joins what the script chose (words.json) with what was written (written.json): names the faults a
script can find, writes questions.md, the gap questions without answers, with key.json, and lean.html
to play.

`uv run python .../lean/build.py` from `server/`."""

import json
import random
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

import fugashi

HERE = Path(__file__).parent
FIRST_TRIAL = HERE.parent / "trial"
PACK = HERE.parents[3] / "data" / "packs" / "test" / "pack.sqlite"
KANJI = re.compile(r"[一-鿿]")
LONGEST_HOOK = 26
BLANK = '<span class="gap">&nbsp;</span>'

sys.path.insert(0, str(FIRST_TRIAL))
from page import printed, write_page  # noqa: E402


def katakana(kana: str) -> str:
    return "".join(chr(ord(c) + 96) if "ぁ" <= c <= "ゖ" else c for c in kana)


def bare(marked: str) -> str:
    """A sentence without its readings and tags; the word stands in brackets."""
    marked = re.sub(r"<rt>.*?</rt>", "", marked).replace("<mark>", "[").replace("</mark>", "]")
    return re.sub(r"<[^>]+>", "", marked)


def review(shown: list[dict[str, Any]], cards: dict[str, dict[str, str]]) -> str:
    """All a learner would see, in few words, for whoever checks it."""
    used = dict.fromkeys(k["kanji"] for item in shown for k in item["kanji"])
    lines = ["# Kanji cards", ""]
    for kanji in used:
        card = cards[kanji]
        lines.append(f"{kanji} {card['means']}: {card['word']} {card['reading']}, {card['word_means']}")
    lines += ["", "# Words", ""]
    for item in shown:
        lines.append(f"## {item['word']} ({item['reading']}): {item['means']}")
        lines.append(f"hook: {item['hook']}")
        lines.append(f"sentence: {bare(item['sentence'][0])} | {item['sentence'][1]}")
        lines.append(f"wrong: {'、'.join(item['wrongReadings'])} | {'; '.join(item['wrongMeanings'])}")
        lines += [
            f"mixed: {m['word']} ({m['reading']}) {m['means']}: {m['apart']}" for m in item["mixed"]
        ]
        if item["mixed"] and item["gap"]:
            lines += [f"gap, not {o['form']}: {o['not']}" for o in item["gap"]["options"]]
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    words = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
    written = json.loads((HERE / "written.json").read_text(encoding="utf-8"))
    pack = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
    listed: dict[str, set[str]] = {}
    for spellings, readings in pack.execute("select spellings, readings from words"):
        for spelling in (*json.loads(spellings), *json.loads(readings)):
            listed.setdefault(spelling, set()).update(json.loads(readings))
    cards = {
        part["kanji"]: {k: part[k] for k in ("means", "word", "reading", "word_means")}
        for entry in json.loads((FIRST_TRIAL / "entries.json").read_text(encoding="utf-8"))
        for part in entry["kanji"]
    } | written["kanji"]

    faults: list[str] = []
    if [w["word"] for w in written["words"]] != [w["word"] for w in words]:
        sys.exit("written.json does not have the words of words.json, in their order")

    def known(name: str, spelling: str, reading: str) -> None:
        if reading not in listed.get(spelling, set()):
            faults.append(f"{name}: {spelling} is not listed as read {reading}")

    for kanji, card in written["kanji"].items():
        if kanji not in card["word"]:
            faults.append(f"{kanji}: its word {card['word']} does not hold it")
        known(kanji, card["word"], card["reading"])

    tagger = fugashi.Tagger()

    def drop(word: dict[str, object]) -> int | None:
        """The accent, where the analyser reads the word alone as we do. A verb in kana may be
        another verb."""
        tokens = tagger(str(word["word"]))
        if len(tokens) != 1 or (tokens[0].feature.pos1 == "動詞" and not KANJI.search(str(word["word"]))):
            return None
        found = tokens[0].feature
        same = found.kana == katakana(str(word["readings"][0]))  # type: ignore[index]
        return int(found.aType.split(",")[0]) if same and found.aType not in (None, "*", "") else None

    def rubies(passage: str) -> list[tuple[int, int, str]]:
        return pack.execute("select start, end, kana from ruby where passage = ?", (passage,)).fetchall()

    chance = random.Random(27)
    shown, questions = [], []
    for word, mine in zip(words, written["words"], strict=True):
        name, sentences = word["word"], word["sentences"]
        slippery, plain = word["kind"] == "slippery", word["kind"] == "plain"
        missing = [k for k in KANJI.findall(name) if k not in cards]
        if missing:
            faults.append(f"{name}: no card for {'、'.join(missing)}")
        if mine["hook"] and len(re.findall(r"[A-Za-z']+", mine["hook"])) > LONGEST_HOOK:
            faults.append(f"{name}: its hook is long")
        for other in mine.get("mixed", []):
            known(name, other["word"], other["reading"])

        passage = word["sentence"] if plain else mine.get("sentence")
        if plain and mine.get("sentence") == "bad":
            passage = word["spare"]
        if passage not in sentences:
            faults.append(f"{name}: its sentence is not listed")
            continue
        text, english, start, end = sentences[passage]
        item = {
            "word": name,
            "means": mine.get("means", word["means"]),
            "hook": mine["hook"],
            "kanji": [{"kanji": k, **cards[k]} for k in KANJI.findall(name) if k in cards],
            "mixed": mine.get("mixed", []),
            "picture": None,
            "reading": word["readings"][0],
            "drop": drop(word),
            "wrongReadings": word["wrong_readings"],
            "wrongMeanings": mine.get("wrong_meanings", word["wrong_meanings"]),
            "sentence": [
                printed(text, rubies(passage), start, end, f"<mark>{text[start:end]}</mark>"),
                english,
            ],
            "gap": None,
        }

        if slippery and mine.get("gap"):
            gap = mine["gap"]
            text, english, *_ = sentences.get(gap["sentence"], ("", ""))
            if text.count(gap["answer"]) != 1:
                faults.append(f"{name}: {gap['answer']} is not once in its gap sentence")
                continue
            if any(o["word"] not in {m["word"] for m in mine["mixed"]} for o in gap["options"]):
                faults.append(f"{name}: a gap option is not among its mixed-up words")
            start = text.index(gap["answer"])
            end, answer, options = start + len(gap["answer"]), gap["answer"], gap["options"]
            passage = gap["sentence"]
        elif not slippery and (word["asked"] or mine.get("asked")) != passage:
            passage = word["asked"] or mine["asked"]
            text, english, start, end = sentences[passage]
            answer, options = name, [{"form": o, "not": ""} for o in word["options"]]
        else:
            # No fair question, or only the sentence just shown, which would give the answer away.
            shown.append(item)
            continue
        marked = f"<mark>{text[start:end]}</mark>"
        item["gap"] = {
            "sentence": printed(text, rubies(passage), start, end, BLANK),
            "whole": printed(text, rubies(passage), start, end, marked),
            "english": english,
            "answer": answer,
            "options": options,
        }
        forms = [answer, *(o["form"] for o in options)]
        if len({*forms}) != len(forms):
            faults.append(f"{name}: the same option twice")
        chance.shuffle(forms)
        questions.append((f"{text[:start]}＿＿{text[end:]}\n{english}\n{' / '.join(forms)}", answer))
        shown.append(item)

    chance.shuffle(questions)
    (HERE / "questions.md").write_text(
        "\n".join(f"{n}. {question}\n" for n, (question, _) in enumerate(questions, 1)),
        encoding="utf-8",
        newline="\n",
    )
    (HERE / "key.json").write_text(
        json.dumps({n: answer for n, (_, answer) in enumerate(questions, 1)}, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    write_page(shown, HERE / "lean.html")
    (HERE / "review.md").write_text(review(shown, cards), encoding="utf-8", newline="\n")
    print(f"{len(shown)} words, {len(questions)} gap questions, {len(faults)} faults")
    print("\n".join(faults))
    bad = [w["word"] for w in written["words"] if w.get("sentence") == "bad"]
    print("hooks", sum(bool(w["hook"]) for w in written["words"]), "| sentences called bad:", bad)
    print("no accent:", [w["word"] for w in shown if w["drop"] is None])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
