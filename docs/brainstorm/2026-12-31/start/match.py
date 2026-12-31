"""What becomes of a pasted list, tried on the real dictionary: see README.md."""

import json
import pickle
import re
import sys
import time
import unicodedata
from pathlib import Path

from langs.ja.analyser import Analyser, hiragana, is_kana
from langs.ja.homographs import read_homographs
from langs.ja.grammar import Grammar, read_rules
from langs.ja.lookup import Lookup
from langs.ja.romaji import kana
from api.word_pages import read_word_pages
from integrations.wordlist import match
from store.paths import GRAMMAR_RULES, HOMOGRAPHS

HERE = Path(__file__).resolve().parent
JAPANESE = re.compile(r"[\u3005\u3006\u3041-\u3096\u30a1-\u30fa\u30fc\u3400-\u4dbf\u4e00-\u9fff]+")
# How Anki keeps a reading: 食[た]べる.
FURIGANA = re.compile(r"([\u3005\u3400-\u4dbf\u4e00-\u9fff]+)\[([\u3041-\u3096]+)\]")
# What stands beside a word and is no part of it: きれい[な], お(さけ).
ASIDE = re.compile(r"[\[(].*?[\])]")
KATAKANA = re.compile(r"[\u30a1-\u30fa\u30fc]+")
LATIN = re.compile(r"[a-z]{3,}")
# Another word is worth showing where it is at least so common beside the first, and a common word.
WORTH_SHOWING = 0.1
COMMON = 6_000
EMPTY_WORDS = {"the", "and", "for", "with", "one", "something", "someone", "etc", "sth", "from", "out"}


def is_reading(first: str) -> bool:
    """Whether what stands in brackets says how the word before them is read: 行く(いく)."""
    before, _, after = first.partition("(")
    inside = after.partition(")")[0]
    kanji = "".join(JAPANESE.findall(before))
    return bool(inside) and is_kana(inside) and bool(kanji) and not is_kana(kanji)


def pieces_of(text: str) -> list[tuple[list[str], str | None, str, bool]]:
    """Of each line its Japanese, piece by piece, the reading where brackets give it, and its English;
    and whether only its first piece is a word, as in a line parted by tabs."""
    out: list[tuple[list[str], str | None, str, bool]] = []
    for line in unicodedata.normalize("NFKC", text).splitlines():
        cells = line.split("\t")
        first, reading = cells[0] if JAPANESE.search(cells[0]) else line, None
        if FURIGANA.search(first):
            reading = "".join(JAPANESE.findall(FURIGANA.sub(r"\2", first)))
            first = FURIGANA.sub(r"\1", first)
        elif is_reading(first):
            before, _, after = first.partition("(")
            first, reading = before, after.partition(")")[0]
        else:
            first = ASIDE.sub(" ", first)
        english = " ".join(LATIN.findall(line.lower()))
        found = JAPANESE.findall(first)
        if len(cells) > 1:
            found = [*found[:1], *JAPANESE.findall(cells[1])[:1]]
        if found or line.strip():
            out.append((found, reading, english if found else line.strip(), len(cells) > 1 or english != ""))
    return out


class Lists:
    def __init__(self, kept: Path) -> None:
        every, _, self.frequency, _ = pickle.loads(kept.read_bytes())
        self.words = [word for word in every if word.glosses]
        self.pages = read_word_pages().by_word
        by_use = sorted(self.words, key=lambda w: -self.frequency.get(w.id, 0))
        self.word = {w.id: w for w in self.words}
        self.place = {w.id: n for n, w in enumerate(by_use)}
        used = sum(self.frequency.get(w.id, 0) > 0 for w in by_use)
        self.analyser = Analyser(read_homographs(HOMOGRAPHS))
        self.lookup = Lookup(
            by_use, used, {}, self.analyser, Grammar(read_rules(GRAMMAR_RULES))
        )

    def find(self, text: str) -> dict:
        lines = self.lines_of(text)
        found = match([(s, r) for s, r, _ in lines], self.words, self.frequency)
        taken: dict[str, str] = {}
        sure, doubtful, missing, again = [], [], [], 0
        for spelling, reading, english in lines:
            line = spelling if reading is None else f"{spelling} ({reading})"
            ids = [found.known[line]] if line in found.known else list(found.guessed.get(line, ()))
            if not ids and reading is not None:
                other = match([(spelling, None)], self.words, self.frequency) if len(lines) < 500 else None
                ids = [] if other is None else [*other.known.values(), *(i for g in other.guessed.values() for i in g)]
            if not any(self.frequency.get(i, 0) for i in ids):
                # Textbooks list たべます; かいます is 買う before it is a word our library never has.
                ids = sorted(self.lookup.may_be(spelling), key=self.place.__getitem__) or ids
            if KATAKANA.fullmatch(spelling) and self.is_name(spelling, ids):
                ids = []
            if not ids:
                missing.append(spelling)
                continue
            said = set(english.split()) - EMPTY_WORDS
            meant = [i for i in ids if said & set(re.findall(r"[a-z]{3,}", " ".join(self.word[i].glosses).lower()))]
            others = [] if meant else [
                i
                for i in ids[1:]
                if self.word[i].common
                and self.place[i] < COMMON
                and self.is_mainly(i, spelling)
                and self.frequency.get(i, 0) >= WORTH_SHOWING * self.frequency.get(ids[0], 0)
            ]
            pick = (meant or ids)[0]
            if pick in taken:
                again += 1
                continue
            taken[pick] = spelling
            (doubtful if others else sure).append((spelling, [pick, *others]))
        return {"lines": len(lines), "sure": sure, "doubtful": doubtful, "missing": missing, "again": again, "marked": list(taken)}

    def lines_of(self, text: str) -> list[tuple[str, str | None, str]]:
        """Each word pasted, how it is read where the line says so, and the line's English. A second piece is
        a reading only where the dictionary reads the first so: 水 みず, but not 水、おちゃ."""
        out: list[tuple[str, str | None, str]] = []
        lines = pieces_of(text)
        if not any(found for found, *_ in lines):
            # Nothing but Latin letters: Japanese written so, neko, where most of it is; else no Japanese.
            spelled = [kana(line.lower().strip()) for _, _, line, _ in lines]
            words = [s for s in spelled if s is not None and self.lookup.may_be(s)]
            return [(s or line, None, "") for s, (_, _, line, _) in zip(spelled, lines)] if 2 * len(words) > len(lines) else []
        for found, reading, english, one in lines:
            if not found:
                out.append((english, None, ""))
                continue
            word, *rest = found
            if reading is None and rest and self.reads(word, rest[0]):
                reading = rest.pop(0)
            out.append((word, reading, english))
            if reading is None and not one:
                out += [(piece, None, "") for piece in rest]
        return out

    def reads(self, word: str, piece: str) -> bool:
        said = hiragana(piece)
        return is_kana(piece) and not is_kana(word) and any(
            said in map(hiragana, one.readings) for one in self.lookup.words_written(word)
        )

    def is_mainly(self, id: str, spelling: str) -> bool:
        """Whether this is how the word is first of all written or read: 机 may be つき, and nobody means it."""
        word = self.word[id]
        return hiragana(spelling) in map(hiragana, (*word.spellings[:1], *word.readings[:1]))

    def is_name(self, spelling: str, ids: list[str]) -> bool:
        written = {form for i in ids for form in (*self.word[i].spellings, *self.word[i].readings)}
        return spelling not in written and self.analyser.tokens(spelling)[0].is_name

    def said(self, id: str) -> tuple[str, str, str]:
        w = self.word[id]
        return (w.spellings or w.readings)[0], w.readings[0] if w.spellings else "", page.means if (page := self.pages.get(id)) else w.glosses[0]


if __name__ == "__main__":
    lists, kept = Lists(Path(sys.argv[1])), {}
    for file in map(Path, sys.argv[2:]):
        start = time.time()
        got = lists.find(file.read_text(encoding="utf-8"))
        print(f"== {file.name}: {got['lines']} words, {len(got['sure'])} sure, {len(got['doubtful'])} doubtful, "
              f"{got['again']} twice, {len(got['missing'])} missing, {time.time() - start:.1f} s")
        for line, ids in got["doubtful"][:25]:
            print("  ", line, "|", " · ".join(" ".join(lists.said(i)) for i in ids))
        print("   missing:", "、".join(got["missing"][:40]))
        kept[file.stem] = {
            **{k: got[k] for k in ("lines", "missing", "again")},
            "sure": len(got["sure"]),
            "doubtful": [(line, [lists.said(i) for i in ids]) for line, ids in got["doubtful"]],
        }
    (HERE / "found.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
