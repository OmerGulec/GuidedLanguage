"""Checks what was written for a batch of words (written.json) against what the script chose for it
(words.json), and makes the app's pages from it.

From `server/`, with this file's path: `... build.py BATCH` names the faults a script can find and
writes what the checker reads: questions.md, the gap questions without their answers (key.json), and
review.md, all else a learner would see. What the checker corrected (corrections.json) is taken in,
and its blind answers (blind.json) are held against the key. `... build.py BATCH keep` writes the pages
into `content/ja/`, if nothing is wrong, but for a word whose correction says why it is `left_out`."""

import json
import random
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

import fugashi
import material

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from to_app import CONTENT, analysed_accent, keep_kanji, mixed_up, write  # noqa: E402

KANJI = material.KANJI
LONGEST_HOOK = 26
FEWEST_WRONG, MOST_WRONG = 2, 3


class Dictionary:
    """The words a wrong choice may be, by spelling, the commonest first."""

    def __init__(self) -> None:
        self.by_spelling: dict[str, material.Word] = {}
        self.readings: dict[str, set[str]] = {}
        self.writings: dict[str, set[str]] = {}
        common = material.library().common
        for word in common:
            self.by_spelling.setdefault(word.spelling, word)
        for word in common:
            for reading in word.readings:
                self.by_spelling.setdefault(reading, word)
        pack = sqlite3.connect(f"file:{material.PACK.as_posix()}?mode=ro", uri=True)
        for id, *fields, role, listed_common in pack.execute(
            "select id, spellings, readings, glosses, role, common from words"
        ):
            spellings, readings, glosses = map(json.loads, fields)
            self.writings[id] = {*spellings, *readings}
            for spelling in self.writings[id]:
                self.readings.setdefault(spelling, set()).update(readings)
                if listed_common and glosses and spelling not in self.by_spelling:
                    word = material.Word(id, spelling, readings, glosses, role, material.COMMON)
                    self.by_spelling[spelling] = word


def corrected(folder: Path, chosen: list[Any]) -> dict[str, Any]:
    """What was written, each word with its id, and what the checker corrected in it. A
    correction gives the id where two words of the batch are written alike."""
    written = json.loads((folder / "written.json").read_text(encoding="utf-8"))
    if [word["word"] for word in written["words"]] != [word["word"] for word in chosen]:
        sys.exit("written.json does not have the words of words.json, in their order")
    for mine, word in zip(written["words"], chosen, strict=True):
        mine["id"] = word["id"]
    path = folder / "corrections.json"
    if path.exists():
        corrections = json.loads(path.read_text(encoding="utf-8"))
        written["kanji"] |= corrections.get("kanji", {})
        for correction in corrections["words"]:
            key = "id" if "id" in correction else "word"
            named = [w for w in written["words"] if w[key] == correction[key]]
            if len(named) != 1:
                sys.exit(f"{len(named)} words are {correction[key]}: a correction needs its id")
            named[0].update({k: v for k, v in correction.items() if k != "fault"})
    return written


def gap(
    word: dict[str, Any], mine: dict[str, Any], own: set[str], faults: list[str]
) -> dict[str, Any] | None:
    """The gap question: its sentence, what is taken out of it, and the words to choose from."""
    sentences = word["sentences"]
    asked = mine.get("asked", 2 if len(sentences) > 1 else None)
    if asked is None:
        return None
    if asked == mine.get("shown", 1):
        faults.append("the same sentence is shown and asked")
    sentence = sentences[asked - 1]
    text, start, end = sentence["text"], sentence["start"], sentence["end"]
    answer = mine.get("answer")
    if answer is None:
        answer = word["word"]
        if text[start:end] not in own:
            faults.append(f"it stands as {text[start:end]} in the gap: give answer and forms")
    else:
        found = [m.start() for m in re.finditer(re.escape(answer), text)]
        covering = [at for at in found if at <= start and end <= at + len(answer)]
        if not covering:
            faults.append(f"its answer {answer} does not take in {text[start:end]} in {text}")
            return None
        start, end = covering[0], covering[0] + len(answer)
        if answer not in own and "forms" not in mine:
            faults.append("an answer with endings needs forms")

    forms = mine.get("forms", mine["wrong"])
    if len(forms) != len(mine["wrong"]):
        faults.append("forms and wrong differ in number")
    if len({answer, *forms}) != len(forms) + 1:
        faults.append("a choice is offered twice in the gap")
    why = mine.get("why", {})
    if stray := why.keys() - {*forms}:
        faults.append(f"why speaks of a form not offered: {'、'.join(stray)}")
    return {
        "passage": sentence["passage"],
        "start": start,
        "end": end,
        "answer": answer,
        "others": [{"form": form, "why": why.get(form)} for form in forms],
    }


def page(
    word: dict[str, Any], mine: dict[str, Any], dictionary: Dictionary, tagger: fugashi.Tagger
) -> tuple[dict[str, Any], list[str]]:
    """The word's page, and what is wrong with it."""
    faults: list[str] = []
    name, means, mixed = word["word"], mine.get("means", word["means"]), mine.get("mixed", [])
    # A word in kana is read as it is written, whichever reading the dictionary puts first.
    reading = word["reading"] if KANJI.search(name) else name
    if mine["hook"] and len(re.findall(r"[A-Za-z']+", mine["hook"])) > LONGEST_HOOK:
        faults.append("its hook is long")
    for other in mixed:
        if other["reading"] not in dictionary.readings.get(other["word"], set()):
            faults.append(f"{other['word']} is not listed as read {other['reading']}")

    if not FEWEST_WRONG <= len(mine["wrong"]) <= MOST_WRONG:
        faults.append(f"{len(mine['wrong'])} wrong words")
    stated = {m["word"]: m["means"] for m in mixed} | mine.get("wrong_means", {})
    wrong_meanings = []
    for other in mine["wrong"]:
        found = dictionary.by_spelling.get(other)
        if other in stated:
            wrong_meanings.append(stated[other])
        elif found is None:
            faults.append(f"{other} is not a common word as written: take another")
        elif found.id == word["id"]:
            faults.append(f"{other} is the word itself")
        else:
            wrong_meanings.append(found.means)
    faults += [f"a meaning is cut short: {m}" for m in (means, *wrong_meanings) if m.count("(") != m.count(")")]
    if len({means, *wrong_meanings}) != len(wrong_meanings) + 1:
        faults.append(f"two choices mean the same: {means} / {' / '.join(wrong_meanings)}")

    wrong_readings = mine.get("wrong_readings", word["wrong_readings"])
    if name != reading and not wrong_readings:
        faults.append("it needs wrong_readings")
    if real := {*wrong_readings} & dictionary.readings.get(name, set()):
        faults.append(f"a wrong reading is a real one: {'、'.join(real)}")

    made = {
        "id": word["id"],
        "word": name,
        "reading": reading,
        "accent": analysed_accent(tagger, name, reading),
        "means": means,
        "hook": mine["hook"],
        "passage": word["sentences"][mine.get("shown", 1) - 1]["passage"],
        "wrong_readings": wrong_readings,
        "wrong_meanings": wrong_meanings,
        "mixed": [mixed_up(m) for m in mixed],
        "gap": gap(word, mine, dictionary.writings[word["id"]], faults),
    }
    return made, faults


def review(words: list[Any], written: dict[str, Any], pages: list[Any]) -> str:
    """All a learner would see but the gap questions, in few words, for whoever checks it."""
    lines = ["# Kanji cards", ""]
    for kanji, card in written["kanji"].items():
        example = f"{card['word']} {card['reading']}, {card['word_means']}"
        lines.append(f"{kanji} {card['means']}: {example}")
    lines += ["", "# Words", ""]
    for word, mine, made in zip(words, written["words"], pages, strict=True):
        shown = word["sentences"][mine.get("shown", 1) - 1]
        text, start, end = shown["text"], shown["start"], shown["end"]
        marked = f"{text[:start]}[{text[start:end]}]{text[end:]}"
        wrong = zip(mine["wrong"], made["wrong_meanings"], strict=False)
        lines.append(f"## {made['word']} ({made['reading']}): {made['means']}")
        lines += [f"hook: {made['hook']}"] if made["hook"] else []
        lines.append(f"sentence: {marked} | {shown['english']}")
        if made["wrong_readings"]:
            lines.append(f"wrong readings: {'、'.join(made['wrong_readings'])}")
        lines.append("wrong: " + "; ".join(f"{other} = {meaning}" for other, meaning in wrong))
        lines += [
            f"mixed: {m['word']} ({m['reading']}) {m['means']}: {m['apart']}" for m in made["mixed"]
        ]
        lines += [f"not {form}: {why}" for form, why in mine.get("why", {}).items()]
        lines.append("")
    return "\n".join(lines)


def write_questions(folder: Path, words: list[Any], pages: list[Any]) -> int:
    """The gap questions in no order, and their answers apart."""
    chance = random.Random(folder.name)
    questions = []
    for word, made in zip(words, pages, strict=True):
        asked = made["gap"]
        if asked is None:
            continue
        sentence = next(s for s in word["sentences"] if s["passage"] == asked["passage"])
        text = sentence["text"]
        forms = [asked["answer"], *(o["form"] for o in asked["others"])]
        chance.shuffle(forms)
        blank = f"{text[: asked['start']]}＿＿{text[asked['end'] :]}"
        questions.append(
            (f"{blank} | {sentence['english']} | {' / '.join(forms)}", asked["answer"])
        )
    chance.shuffle(questions)
    lines = [f"{n}. {question}" for n, (question, _) in enumerate(questions, 1)]
    key = {str(n): answer for n, (_, answer) in enumerate(questions, 1)}
    material.write(folder / "questions.md", "\n".join(lines))
    material.write(folder / "key.json", json.dumps(key, ensure_ascii=False))
    return len(questions)


def keep(folder: Path, written: dict[str, Any], pages: list[Any]) -> None:
    left_out = [word for word in written["words"] if "left_out" in word]
    pages = [made for made in pages if made["id"] not in {word["id"] for word in left_out}]
    cards = json.loads((CONTENT / "kanji.json").read_text(encoding="utf-8"))
    for kanji, card in written["kanji"].items():
        keep_kanji(cards, kanji, card)
    write(CONTENT / "words" / f"{folder.name}.json", pages)
    write(CONTENT / "kanji.json", cards)
    print(f"{folder.name}: kept {len(pages)} pages; {len(cards)} kanji in all")
    for word in left_out:
        print(f"  left out {word['word']}: {word['left_out']}")


def main(folder: Path, keeping: bool) -> None:
    chosen = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    written = corrected(folder, chosen["words"])

    dictionary, tagger = Dictionary(), fugashi.Tagger()
    cards = {*json.loads((CONTENT / "kanji.json").read_text(encoding="utf-8"))}
    cards |= {kanji for batch in material.batches("words.json") for kanji in batch["kanji"]}
    faults = [
        f"{kanji}: it has no card" for kanji in chosen["kanji"] if kanji not in written["kanji"]
    ]
    for kanji, card in written["kanji"].items():
        if kanji not in card["word"]:
            faults.append(f"{kanji}: its word {card['word']} does not hold it")
        if card["reading"] not in dictionary.readings.get(card["word"], set()):
            faults.append(f"{kanji}: {card['word']} is not listed as read {card['reading']}")
    pages = []
    for word, mine in zip(chosen["words"], written["words"], strict=True):
        made, found = page(word, mine, dictionary, tagger)
        found += [
            f"no card for {kanji}" for kanji in KANJI.findall(word["word"]) if kanji not in cards
        ]
        if "left_out" not in mine:
            faults += [f"{word['word']}: {fault}" for fault in found]
        pages.append(made)

    if keeping:
        if faults:
            sys.exit("\n".join(["not kept:", *faults]))
        keep(folder, written, pages)
        return
    material.write(folder / "review.md", review(chosen["words"], written, pages))
    blind = folder / "blind.json"
    if blind.exists():
        # The questions stay as they were answered.
        key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
        answers = json.loads(blind.read_text(encoding="utf-8"))
        missed = {n: answers.get(n) for n, right in key.items() if answers.get(n) != [right]}
        print(f"blind: {len(key) - len(missed)} of {len(key)} as meant")
        for n, answer in missed.items():
            print(f"  {n}: meant {key[n]}, answered {answer}")
    else:
        print(write_questions(folder, chosen["words"], pages), "gap questions")
    hooks = sum(bool(made["hook"]) for made in pages)
    print("\n".join([f"{len(pages)} words, {hooks} hooks, {len(faults)} faults", *faults]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case [batch]:
            main(HERE / batch, keeping=False)
        case [batch, "keep"]:
            main(HERE / batch, keeping=True)
        case _:
            sys.exit("usage: build.py BATCH [keep]")
