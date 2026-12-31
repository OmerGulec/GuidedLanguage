"""The words of the study lists as items of the library.

The lists are not in the repository. `data/beginner/lists/` holds one file a level, `n5.txt` to
`n2.txt`: words split by white space, each as `word` or `word/reading` (README.md)."""

import json
import re
import sqlite3
from collections import defaultdict

from common import OUT, PACK

from langs.ja.analyser import hiragana, is_kana

LISTS = OUT / "lists"
DIGIT = "一二三四五六七八九"
# What the library keeps as a number and not a word, so no card can teach it.
NUMBER = re.compile(rf"[零〇{DIGIT}十百千万]+|[{DIGIT}]つ|(?:[{DIGIT}]|十|二十)日|二十歳|一時")
GRAMMAR_WORDS = (
    "の に を だ も か が は と や で へ から まで より でも ので のに など 等 だけ しか くらい"
    " ぐらい ずつ ながら ございます です ます ～ がる たり"  # noqa: RUF001
)
GRAMMAR = set(GRAMMAR_WORDS.split())


def entries(level):
    words = dict.fromkeys((LISTS / f"n{level}.txt").read_text(encoding="utf8").split())
    return [(word, reading or None) for word, _, reading in (w.partition("/") for w in words)]


class Dictionary:
    def __init__(self, frequency):
        self.frequency = frequency
        self.readings, self.items_of = {}, defaultdict(set)
        db = sqlite3.connect(f"file:{PACK}?mode=ro", uri=True)
        for item, spellings, readings in db.execute("SELECT id, spellings, readings FROM words"):
            sounds = [hiragana(reading) for reading in json.loads(readings)]
            self.readings[item] = sounds
            for form in {*json.loads(spellings), *json.loads(readings), *sounds}:
                self.items_of[form].add(item)

    def find(self, word, reading):
        """The most frequent word so written, and so read where a word written so has it."""
        found = self.items_of.get(word) or self.items_of.get(hiragana(word)) or set()
        if reading and not is_kana(word):
            found = {i for i in found if hiragana(reading) in self.readings[i]} or found
        return min(found, key=lambda i: (-self.frequency.get(i, 0), i), default=None)


def items(ranking):
    """Each level's words with the item each is, and `word`, `grammar`, `number` or `no entry`. A
    word on two lists counts for the easier."""
    dictionary, levels, seen = Dictionary(ranking.frequency), {}, set()
    for level in "5432":
        rows = levels[f"N{level}"] = []
        for word, reading in entries(level):
            if NUMBER.fullmatch(word):
                rows.append((word, None, "number"))
                continue
            item = dictionary.find(word, reading)
            if item is None:
                rows.append((word, None, "no entry"))
            elif item not in seen:
                kind = "grammar" if word in GRAMMAR else "word"
                rows.append((word, item, kind))
                if kind == "word":
                    seen.add(item)
    return levels
