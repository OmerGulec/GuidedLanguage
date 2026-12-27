"""Checks what was written for a batch of words (written.json, or written-1.json, written-2.json and
so on, joined) against what the script chose for it
(words.json), and makes the app's pages from it.

From `server/`, with this file's path: `... build.py BATCH` names the faults a script can find and
writes what the others read: questions.md, the gap questions without their answers (key.json),
review.md, all else a learner would see, and judge.md, the same questions with their answers and
meanings. What the checker corrected (corrections.json) is taken in, its blind answers (blind.json)
are held against the key, and what either judge sends back (fair.json, fair-b.json) is named. A
question that is changed after that (corrections-2.json) is asked and judged again, in questions-2.md,
judge-2.md and so on.
`... build.py mend BATCH...` lists what was sent back in those batches in mend.md, each with its
faults and all the sentences there are for it, for whoever changes them.
`... build.py BATCH keep` writes the pages into `content/ja/`, if nothing is wrong and every
question was answered blind as meant and judged fair by both as it now stands, but for a word whose
correction says why it is `left_out`."""

import json
import random
import re
import sqlite3
import sys
from dataclasses import dataclass
from itertools import zip_longest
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
# Two agents judge every question, each by itself: either finds some that the other passes.
JUDGES = ("fair.json", "fair-b.json")
# A wrong word all in katakana is ruled out by sounding it out, where the English doesn't have it; but
# not one that doubles itself, as ゴロゴロ, which comes from no English.
SOUNDED_OUT = re.compile(r"(?!(..)\1$)[ァ-ヶー]+")
# What was written for each word, with its page, by the word's id.
Words = dict[str, tuple[dict[str, Any], dict[str, Any]]]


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


def joined(folder: Path) -> dict[str, Any]:
    """What was written, from one file or from several that follow on each other."""
    written: dict[str, Any] = {"kanji": {}, "words": []}
    for path in sorted(folder.glob("written*.json")):
        part = json.loads(path.read_text(encoding="utf-8"))
        written["kanji"] |= part.get("kanji", {})
        written["words"] += part["words"]
    return written


def corrected(folder: Path, chosen: list[Any]) -> dict[str, Any]:
    """What was written, each word with its id, and what was corrected in it since, round after
    round. A correction gives the id where two words of the batch are written alike."""
    written = joined(folder)
    names = [word["word"] for word in written["words"]]
    expected = [word["word"] for word in chosen]
    if names != expected:
        pairs = zip_longest(names, expected)
        first = next((was, wanted) for was, wanted in pairs if was != wanted)
        sys.exit(f"the words written are not those of words.md in their order: {first}")
    for mine, word in zip(written["words"], chosen, strict=True):
        mine["id"] = word["id"]
    number = 1
    while corrections := read(folder / in_round("corrections.json", number)):
        number += 1
        written["kanji"] |= corrections.get("kanji", {})
        for correction in corrections["words"]:
            key = "id" if "id" in correction else "word"
            named = [w for w in written["words"] if w[key] == correction[key]]
            if len(named) != 1:
                sys.exit(f"{len(named)} words are {correction[key]}: a correction needs its id")
            named[0].update({k: v for k, v in correction.items() if k != "fault"})
            if "why" not in correction and "why" in named[0]:
                offered = named[0].get("forms", named[0]["wrong"])
                why = named[0]["why"].items()
                named[0]["why"] = {form: line for form, line in why if form in offered}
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
    if len([form for form in forms if not SOUNDED_OUT.fullmatch(form)]) < FEWEST_WRONG:
        faults.append(f"fewer than {FEWEST_WRONG} wrong words that can't be sounded out")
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
    for other in mine["wrong"]:
        found = dictionary.by_spelling.get(other)
        if other in stated:
            continue
        if found is None:
            faults.append(f"{other} is not a common word as written: take another")
        elif found.id == word["id"]:
            faults.append(f"{other} is the word itself")
        else:
            stated[other] = found.means
    mine["wrong_means"] = {other: stated.get(other, "") for other in mine["wrong"]}
    # The first trial chose its wrong meanings apart from the wrong words of the gap.
    wrong_meanings = mine.get("wrong_meanings", [*mine["wrong_means"].values()])
    faults += [
        f"a meaning is cut short: {m}"
        for m in (means, *wrong_meanings)
        if m.count("(") != m.count(")")
    ]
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


def gap_line(word: dict[str, Any], mine: dict[str, Any], asked: dict[str, Any] | None) -> str:
    if asked is None:
        return "asked: null"
    number = mine.get("asked", 2)
    text = next(s["text"] for s in word["sentences"] if s["passage"] == asked["passage"])
    marked = f"{text[: asked['start']]}[{asked['answer']}]{text[asked['end'] :]}"
    return f"asked {number}: {marked} | forms: {'、'.join(o['form'] for o in asked['others'])}"


def review(words: list[Any], written: dict[str, Any], pages: list[Any]) -> str:
    """All a learner would see, in few words, for whoever checks it."""
    lines = ["# Kanji cards", ""]
    for kanji, card in written["kanji"].items():
        example = f"{card['word']} {card['reading']}, {card['word_means']}"
        lines.append(f"{kanji} {card['means']}: {example}")
    lines += ["", "# Words", ""]
    for word, mine, made in zip(words, written["words"], pages, strict=True):
        shown = word["sentences"][mine.get("shown", 1) - 1]
        text, start, end = shown["text"], shown["start"], shown["end"]
        marked = f"{text[:start]}[{text[start:end]}]{text[end:]}"
        lines.append(f"## {made['word']} ({made['reading']}): {made['means']}")
        lines += [f"hook: {made['hook']}"] if made["hook"] else []
        lines.append(f"shown {mine.get('shown', 1)}: {marked} | {shown['english']}")
        lines.append(gap_line(word, mine, made["gap"]))
        if made["wrong_readings"]:
            lines.append(f"wrong readings: {'、'.join(made['wrong_readings'])}")
        lines.append(
            "wrong: "
            + "; ".join(f"{other} = {meaning}" for other, meaning in mine["wrong_means"].items())
        )
        lines += [
            f"mixed: {m['word']} ({m['reading']}) {m['means']}: {m['apart']}" for m in made["mixed"]
        ]
        lines += [f"not {form}: {why}" for form, why in mine.get("why", {}).items()]
        lines.append("")
    return "\n".join(lines)


@dataclass(frozen=True)
class Question:
    """A gap question as it is put: a change of its sentence or of a choice makes it another."""

    line: str
    choices: frozenset[str]
    answer: str


@dataclass
class Round:
    """Questions that were put together, by their numbers, with what came back."""

    number: int
    questions: dict[str, Question]
    blind: dict[str, list[str]] | None
    # From each of the two judges, by the name of the file.
    fair: dict[str, dict[str, Any] | None]


def in_round(name: str, number: int) -> str:
    """The name of a file of that round: blind.json, then blind-2.json."""
    stem, ending = name.split(".")
    return name if number == 1 else f"{stem}-{number}.{ending}"


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def verdicts(judged: dict[str, Any] | None) -> dict[str, Any] | None:
    """A judge's verdicts by number, without what they noted before each."""
    if judged is None:
        return None
    return {n: said[-1] if isinstance(said, list) else said for n, said in judged.items()}


def rounds(folder: Path) -> list[Round]:
    found = []
    while (asked := folder / in_round("questions.md", len(found) + 1)).exists():
        number = len(found) + 1
        key = read(folder / in_round("key.json", number))
        questions = {}
        for row in asked.read_text(encoding="utf-8").splitlines():
            n, rest = row.split(". ", 1)
            line, choices = rest.rsplit(" | ", 1)
            questions[n] = Question(line, frozenset(choices.split(" / ")), key[n])
        blind = read(folder / in_round("blind.json", number))
        fair = {name: verdicts(read(folder / in_round(name, number))) for name in JUDGES}
        found.append(Round(number, questions, blind, fair))
    return found


def questions_now(words: list[Any], written: dict[str, Any], pages: list[Any]) -> dict[str, Any]:
    """The gap question of each word that has one, by the word's id."""
    now = {}
    for word, mine, made in zip(words, written["words"], pages, strict=True):
        asked = made["gap"]
        if asked is None or "left_out" in mine:
            continue
        sentence = next(s for s in word["sentences"] if s["passage"] == asked["passage"])
        text = sentence["text"]
        blank = f"{text[: asked['start']]}＿＿{text[asked['end'] :]}"
        choices = frozenset([asked["answer"], *(o["form"] for o in asked["others"])])
        now[made["id"]] = Question(f"{blank} | {sentence['english']}", choices, asked["answer"])
    return now


def standing(question: Question, asked: list[Round]) -> list[str]:
    """What is still wrong with a question as it now stands: nothing, once it was answered blind
    as meant and both judges found it fair. The last time each was done counts."""
    wrong = {"blind": "not answered", **{judge: "not judged" for judge in JUDGES}}
    for one in asked:
        for n in (n for n, put in one.questions.items() if put == question):
            if one.blind is not None:
                answered = one.blind.get(n)
                wrong["blind"] = "" if answered == [question.answer] else f"answered {answered}"
            for judge, judged in one.fair.items():
                if judged is not None and n in judged:
                    said = judged[n]
                    faults = {} if said == "fair" else said
                    wrong[judge] = "; ".join(f"{fault}: {why}" for fault, why in faults.items())
    return [f"{who}: {what}" for who, what in wrong.items() if what]


def put(folder: Path, number: int, ids: list[str], now: dict[str, Any]) -> None:
    """Writes the questions of a round, in no order, and their answers apart."""
    chance = random.Random(folder.name if number == 1 else f"{folder.name} {number}")
    ids = [*ids]
    chance.shuffle(ids)
    lines, key = [], {}
    for n, question in enumerate((now[id] for id in ids), 1):
        choices = sorted(question.choices)
        chance.shuffle(choices)
        lines.append(f"{n}. {question.line} | {' / '.join(choices)}")
        key[str(n)] = question.answer
    material.write(folder / in_round("questions.md", number), "\n".join(lines))
    material.write(folder / in_round("key.json", number), json.dumps(key, ensure_ascii=False))


def for_judge(folder: Path, one: Round, now: dict[str, Any], words: Words) -> None:
    """The questions of a round by the same numbers, with their answers and all meanings."""
    by_question = {question: id for id, question in now.items()}
    lines = []
    for n, question in one.questions.items():
        if question not in by_question:
            continue
        mine, made = words[by_question[question]]
        reading = f" ({made['reading']})" if made["reading"] != made["word"] else ""
        mixed = {m["word"] for m in made["mixed"]}
        wrong = [
            f"{'⇄ ' if other in mixed else ''}{offered['form']} = {mine['wrong_means'][other]}"
            for other, offered in zip(mine["wrong"], made["gap"]["others"], strict=False)
        ]
        lines += [
            f"## {n}. {question.line}",
            f"right: {question.answer}, from {made['word']}{reading}: {made['means']}",
            f"wrong: {'; '.join(wrong)}",
            "",
        ]
    material.write(folder / in_round("judge.md", one.number), "\n".join(lines))


def ask(folder: Path, now: dict[str, Any], words: Words) -> list[str]:
    """Puts the questions that nobody has seen as they now stand, and says what is left to do."""
    asked = rounds(folder)
    if asked and asked[-1].blind is None and not any(asked[-1].fair.values()):
        asked.pop()
    new = [id for id, q in now.items() if not any(q in one.questions.values() for one in asked)]
    if new:
        put(folder, len(asked) + 1, new, now)
        print(f"{len(new)} gap questions put in {in_round('questions.md', len(asked) + 1)}")
    asked = rounds(folder)
    for one in asked:
        if None in one.fair.values():
            for_judge(folder, one, now, words)
        for name, came_back in {"blind.json": one.blind, **one.fair}.items():
            if came_back is None:
                print(f"round {one.number}: no {in_round(name, one.number)} yet")
    left = []
    for id, question in now.items():
        if wrong := standing(question, asked):
            left.append(f"{words[id][1]['word']}: {' / '.join(wrong)}")
    print(f"{len(now) - len(left)} of {len(now)} gap questions answered blind as meant and fair")
    return left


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


@dataclass
class Batch:
    folder: Path
    words: list[Any]
    written: dict[str, Any]
    pages: list[Any]
    faults: list[str]

    @property
    def now(self) -> dict[str, Any]:
        return questions_now(self.words, self.written, self.pages)

    @property
    def by_id(self) -> Words:
        both = zip(self.written["words"], self.pages, strict=True)
        return {made["id"]: (mine, made) for mine, made in both}


def load(folder: Path, dictionary: Dictionary, tagger: fugashi.Tagger) -> Batch:
    chosen = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    written = corrected(folder, chosen["words"])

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
    return Batch(folder, chosen["words"], written, pages, faults)


def check(batch: Batch, keeping: bool) -> None:
    left = ask(batch.folder, batch.now, batch.by_id)
    if keeping:
        if batch.faults or left:
            sys.exit("\n".join(["not kept:", *batch.faults, *left]))
        keep(batch.folder, batch.written, batch.pages)
        return
    material.write(batch.folder / "review.md", review(batch.words, batch.written, batch.pages))
    print("\n".join(left))
    hooks = sum(bool(made["hook"]) for made in batch.pages)
    counts = f"{len(batch.pages)} words, {hooks} hooks, {len(batch.faults)} faults"
    print("\n".join([counts, *batch.faults]))


def mend(batches: list[Batch]) -> None:
    """What was sent back, with its faults and every sentence there is for the word."""
    lines = []
    for batch in batches:
        asked = rounds(batch.folder)
        back = {id: wrong for id, q in batch.now.items() if (wrong := standing(q, asked))}
        material.further(material.library(), batch.folder, {*back})
        words = json.loads((batch.folder / "words.json").read_text(encoding="utf-8"))["words"]
        lines += [f"# {batch.folder.name}", ""]
        for word in (word for word in words if word["id"] in back):
            mine, made = batch.by_id[word["id"]]
            lines += [
                f"## {word['word']} ({made['reading']}): {made['means']}",
                f"shown {mine.get('shown', 1)}; {gap_line(word, mine, made['gap'])}",
                f"wrong: {'、'.join(mine['wrong'])}",
                *(f"- {fault}" for fault in back[word["id"]]),
                *(material.as_line(n, s) for n, s in enumerate(word["sentences"], 1)),
                "",
            ]
    material.write(HERE / "mend.md", "\n".join(lines))
    print(sum(line.startswith("## ") for line in lines), "questions to mend in mend.md")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    dictionary, tagger = Dictionary(), fugashi.Tagger()
    match sys.argv[1:]:
        case ["mend", *names] if names:
            mend([load(HERE / name, dictionary, tagger) for name in names])
        case [name]:
            check(load(HERE / name, dictionary, tagger), keeping=False)
        case [name, "keep"]:
            check(load(HERE / name, dictionary, tagger), keeping=True)
        case _:
            sys.exit("usage: build.py BATCH [keep] | mend BATCH...")
