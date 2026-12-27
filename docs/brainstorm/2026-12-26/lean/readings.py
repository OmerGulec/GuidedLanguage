"""Holds the wrong readings of the word pages against the dictionary and against each other, and
puts them to a judge.

From `server/`, with this file's path:
`... readings.py check BATCH...` names, on the pages of those batches, each wrong reading that a
script can tell is no good, and counts the questions whose right one is the most like the others;
`... readings.py ask BATCH...` writes the questions without their answers (readings/questions.md,
the answers in key.json) for an agent that follows readings.md."""

import collections
import json
import random
import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "server"))
from langs.ja.dictionary import read_jmdict  # noqa: E402
from pipeline.build import JMDICT_URL, fetch  # noqa: E402

ASKED = HERE / "readings"
KANJI = re.compile(r"[一-鿿々]")
SMALL_TSU = re.compile(r"っ(?![かきくけこさしすせそたちつてとぱぴぷぺぽ])")
CHINESE_VERB = re.compile(r"ん[るすむぶくぐつぬう]")


def pages(batches: Iterable[str]) -> Iterator[dict[str, Any]]:
    """The pages that ask a reading."""
    for batch in batches:
        path = ROOT / "content" / "ja" / "words" / f"{batch}.json"
        for page in json.loads(path.read_text(encoding="utf-8")):
            if page["word"] != page["reading"]:
                yield page


def distance(one: str, other: str) -> int:
    """The kana to change, add or drop to make one of the other."""
    row = [*range(len(other) + 1)]
    for n, kana in enumerate(one, 1):
        above, row[0] = row[0], n
        for m, facing in enumerate(other, 1):
            above, row[m] = row[m], min(row[m] + 1, row[m - 1] + 1, above + (kana != facing))
    return row[-1]


def in_the_middle(page: dict[str, Any]) -> bool:
    """Whether the right reading is more like the others than any of them is."""
    choices = [page["reading"], *page["wrong_readings"]]
    right, *wrong = (sum(distance(one, other) for other in choices) for one in choices)
    return right < min(wrong)


def drawn_out(right: str, wrong: str) -> bool:
    """Whether it is the right one with a vowel made long where no word has it, as くるうま."""
    after = (n for n, kana in enumerate(right, 1) if kana not in "ゅょ")
    return any(right[:n] + "う" + right[n:] == wrong for n in after)


def faults(page: dict[str, Any], real: set[str]) -> list[str]:
    word, right = page["word"], page["reading"]
    ending = KANJI.split(word)[-1]
    found = []
    for wrong in page["wrong_readings"]:
        if wrong in real:
            found.append(f"{wrong} is a real reading")
        if not wrong.endswith(ending):
            found.append(f"{wrong} does not end in {ending}")
        chinese_verb = len(ending) == 1 and CHINESE_VERB.fullmatch(wrong[-2:])
        if drawn_out(right, wrong) or chinese_verb or SMALL_TSU.search(wrong):
            found.append(f"{wrong} sounds like no word")
    return found


def check(batches: list[str]) -> None:
    real: dict[str, set[str]] = collections.defaultdict(set)
    for entry in read_jmdict(fetch(JMDICT_URL)):
        for spelling in entry.spellings:
            real[spelling].update(entry.readings)
    asked = [*pages(batches)]
    for page in asked:
        if found := faults(page, real[page["word"]]):
            print(f"{page['word']} ({page['reading']}): {'; '.join(found)}")
    middle = sum(map(in_the_middle, asked))
    print(f"{len(asked)} questions; the right reading is the one in the middle in {middle}")


def ask(batches: list[str]) -> None:
    chance = random.Random(" ".join(batches))
    asked = [*pages(batches)]
    chance.shuffle(asked)
    lines, key = [], []
    for n, page in enumerate(asked, 1):
        choices = [page["reading"], *page["wrong_readings"]]
        chance.shuffle(choices)
        lettered = dict(zip("abcd", choices, strict=False))
        lines.append(f"{n}. {page['word']} | {' '.join(map(' '.join, lettered.items()))}")
        right = next(letter for letter, choice in lettered.items() if choice == page["reading"])
        key.append({"id": page["id"], "word": page["word"], "right": right})
    ASKED.mkdir(exist_ok=True)
    for name, text in (
        ("questions.md", "\n".join(lines)),
        ("key.json", json.dumps(key, ensure_ascii=False)),
    ):
        (ASKED / name).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(f"{len(asked)} questions in {ASKED / 'questions.md'}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case ["check", *batches] if batches:
            check(batches)
        case ["ask", *batches] if batches:
            ask(batches)
        case _:
            sys.exit("usage: readings.py check BATCH... | ask BATCH...")
