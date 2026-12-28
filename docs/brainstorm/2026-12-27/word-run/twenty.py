"""Twenty gap questions drawn at random from the finished ones of some batches, to be read by the
owner: twenty.py WORDS BATCH... writes data/dev/random-20-WORDS.md; WORDS says which they are, as
in "words 4,001 to 5,000"."""

import json
import random
import sqlite3
import sys

from places import DEV, ROOT

# isort: split
# What places.py has made importable.
import material

HOW_MANY = 20
words, *names = sys.argv[1:]
pages = [
    page
    for name in names
    for page in json.loads((ROOT / f"content/ja/words/{name}.json").read_text(encoding="utf-8"))
    if page["gap"]
]
chance = random.Random(words)
pack = sqlite3.connect(f"file:{material.PACK.as_posix()}?mode=ro", uri=True)

asked, answers = [], []
for number, page in enumerate(chance.sample(pages, HOW_MANY), 1):
    gap = page["gap"]
    text, english = pack.execute(
        "select p.text, t.text from passages p join translations t on t.passage = p.id where p.id = ?",
        (gap["passage"],),
    ).fetchone()
    choices = [gap["answer"], *(other["form"] for other in gap["others"])]
    chance.shuffle(choices)
    blank = f"{text[: gap['start']]}＿＿{text[gap['end'] :]}"
    asked.append(f"{number}. {blank}\n   {english}\n   {' / '.join(choices)}\n")
    reading = "" if page["word"] == page["reading"] else f", {page['reading']}"
    answers.append(f"{number}. {gap['answer']} ({page['word']}{reading}: {page['means']})")

title = f"# {HOW_MANY} random trick questions from {words}"
said = f"Drawn by a script from the {len(pages)} finished questions, none swapped. The answers are at the end."
written = "\n".join([title, "", said, "", *asked, "## Answers", "", *answers]) + "\n"
(DEV / f"random-20-{words.replace(' ', '-')}.md").write_text(written, encoding="utf-8", newline="\n")
print(len(pages), "questions to draw from")
