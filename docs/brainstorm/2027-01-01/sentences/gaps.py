"""Other sentences for the gap questions that wait past the last word with a page, since two or more
words of theirs have none: `gaps.py`, from `server/`. Writes `data/beginner/gaps.json`: for each,
its question and up to CHOICES sentences that hold the word in the very form its answer has, so
that its wrong choices fit as they are, with at most one word without a page."""

import json
import re
import sqlite3
from collections import defaultdict

import numpy as np

from api.word_pages import read_word_pages
from store.pack import read_eligible, read_pack
from store.paths import DATA, PACK

CHOICES = 5
SHORTEST, LONGEST = 8, 40
SENTENCES = "tatoeba"
OUT_OF_PLACE = re.compile(r"[@＠（）()「」『』…♪☆★～〜＜＞<>]|笑")
STOP = set("to be a an the of in on at for with and or it is as by from".split())
WAITING = 2


def main():
    pack, eligible, pages = read_pack(PACK), read_eligible(PACK), read_word_pages().by_word
    db = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
    texts = {
        passage: (source, text, english)
        for passage, source, text, english in db.execute(
            "select p.id, p.source, p.text, t.text from passages p"
            " join translations t on t.passage = p.id"
        )
    }
    by_passage = np.argsort(pack.appearance_passages, kind="stable")
    starts = np.searchsorted(
        pack.appearance_passages[by_passage], np.arange(len(pack.passages) + 1)
    )

    def without_a_page(passage, item):
        number = pack.passage_index[passage]
        missing = set()
        for row in by_passage[starts[number] : starts[number + 1]].tolist():
            column = pack.columns[pack.appearance_columns[row]]
            ignored = column.item in pack.grammar or column.item in pack.unlisted
            if column.item == item or ignored or column in pack.latin:
                continue
            if column.item not in pages:
                missing.add(column.item)
        return missing

    waiting = {
        item: page
        for item, page in pages.items()
        if page.gap is not None
        and page.gap.passage in pack.passage_index
        and len(without_a_page(page.gap.passage, item)) >= WAITING
    }
    places = defaultdict(list)
    for passage, item, start, end in db.execute(
        "select passage, item, start, end from occurrences where item in (%s)"
        % ",".join("?" * len(waiting)),
        list(waiting),
    ):
        places[item].append((passage, start, end))

    found = []
    for item, page in waiting.items():
        gap = page.gap
        meaning = set(re.findall(r"[a-z']+", page.means.lower())) - STOP
        choices = []
        for passage, start, end in places[item]:
            if passage not in texts or not eligible[pack.passage_index[passage]]:
                continue
            source, text, english = texts[passage]
            if text[start:end] != gap.answer or text.count(gap.answer) != 1:
                continue
            if not SHORTEST <= len(text) <= LONGEST or passage == gap.passage:
                continue
            if source != SENTENCES and OUT_OF_PLACE.search(text):
                continue
            if not meaning & set(re.findall(r"[a-z']+", english.lower())):
                continue
            missing = without_a_page(passage, item)
            if len(missing) >= WAITING:
                continue
            choices.append(
                {
                    "passage": passage,
                    "start": start,
                    "end": end,
                    "text": text,
                    "english": english,
                    "without_a_page": len(missing),
                    "source": source,
                }
            )
        choices.sort(key=lambda c: (c["without_a_page"], c["source"] != SENTENCES, len(c["text"])))
        source, text, english = texts.get(gap.passage, ("", "", ""))
        found.append(
            {
                "item": item,
                "word": page.word,
                "reading": page.reading,
                "means": page.means,
                "answer": gap.answer,
                "wrong": [other.form for other in gap.others],
                "now": {"text": text, "english": english},
                "choices": choices[:CHOICES],
            }
        )

    (DATA / "beginner" / "gaps.json").write_text(json.dumps(found, ensure_ascii=False, indent=1))
    print(len(found), "waiting,", sum(bool(f["choices"]) for f in found), "with another sentence")


main()
