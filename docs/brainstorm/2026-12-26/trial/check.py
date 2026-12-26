"""Holds entries.json to what a script can know, and writes questions.md, the gap questions without
their answers, for somebody who has not seen them.

`uv run python .../trial/check.py` from `server/`."""

import json
import random
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
PACK = HERE.parents[3] / "data" / "packs" / "test" / "pack.sqlite"
KANJI = re.compile(r"[一-鿿]")
KANA = re.compile(r"^[ぁ-ゖァ-ヺー]+$")
LONGEST_HOOK = 24


def main() -> None:
    words = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
    entries = json.loads((HERE / "entries.json").read_text(encoding="utf-8"))
    pack = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
    listed: dict[str, set[str]] = {}
    for spellings, readings in pack.execute("select spellings, readings from words"):
        for spelling in (*json.loads(spellings), *json.loads(readings)):
            listed.setdefault(spelling, set()).update(json.loads(readings))

    faults: list[str] = []
    if [e["id"] for e in entries] != [w["id"] for w in words]:
        faults.append("the words are not those of words.json, in their order")

    questions, key = [], {}
    chance = random.Random(26)
    for word, entry in zip(words, entries, strict=False):
        name, sentences = word["word"], word["sentences"]

        def fault(what: str, name: str = name) -> None:
            faults.append(f"{name}: {what}")

        def known(spelling: str, reading: str) -> None:
            if spelling not in listed:
                fault(f"{spelling} is not in the dictionary")
            elif reading not in listed[spelling]:
                fault(f"{spelling} is not read {reading}")

        if entry["word"] != name:
            fault(f"written {entry['word']}")
        if entry["hook"] and len(re.findall(r"[A-Za-z']+", entry["hook"])) > LONGEST_HOOK:
            fault("its hook is long")
        if entry["sentence"] not in sentences:
            fault("its sentence is not listed")
        if [k["kanji"] for k in entry["kanji"]] != KANJI.findall(name):
            fault("its kanji are not those of the word")
        for part in entry["kanji"]:
            if part["kanji"] not in part["word"]:
                fault(f"{part['word']} does not hold {part['kanji']}")
            known(part["word"], part["reading"])

        wrong = entry["wrong_readings"]
        if KANJI.search(name) and len({*wrong}) != 3 or not KANJI.search(name) and wrong:
            fault(f"{len(wrong)} wrong readings")
        for reading in wrong:
            if reading in word["readings"]:
                fault(f"{reading} is right")
            if not KANA.match(reading):
                fault(f"{reading} is not kana")
        if len({*entry["wrong_meanings"], entry["means"]}) != 4:
            fault("not three wrong meanings")

        mixed = {m["word"] for m in entry["mixed"]}
        for other in entry["mixed"]:
            known(other["word"], other["reading"])
        if name in mixed or len(mixed) > 3:
            fault("mixed up with itself, or with too many")

        gap = entry["gap"]
        if gap is None:
            continue
        if gap["sentence"] not in sentences:
            fault("its gap sentence is not listed")
            continue
        text, english = sentences[gap["sentence"]]
        if text.count(gap["answer"]) != 1:
            fault(f"{gap['answer']} is not once in {text}")
        if any(o["word"] not in mixed for o in gap["options"]):
            fault("a gap option is not among the words it is mixed up with")
        forms = [gap["answer"], *(o["form"] for o in gap["options"])]
        if len({*forms}) != len(forms) or len(forms) < 2:
            fault("the gap needs different options")
        chance.shuffle(forms)
        questions.append((f"{text.replace(gap['answer'], '＿＿')}\n{english}\n{' / '.join(forms)}", gap["answer"]))

    chance.shuffle(questions)
    lines = []
    for number, (question, answer) in enumerate(questions, 1):
        lines.append(f"{number}. {question}\n")
        key[number] = answer
    (HERE / "questions.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (HERE / "key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8", newline="\n")

    print(f"{len(entries)} entries, {len(faults)} faults")
    print("\n".join(faults))
    print(
        f"hooks {sum(bool(e['hook']) for e in entries)}, mixed up {sum(bool(e['mixed']) for e in entries)},"
        f" gap questions {len(questions)}, drawable {sum(bool(e['picture']) for e in entries)}"
    )


if __name__ == "__main__":
    main()
