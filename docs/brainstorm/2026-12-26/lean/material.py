"""The lean trial: a script does what a script can, so that Claude writes only what needs a person.

From `server/`, with this file's path:
`... material.py list` writes common.md, the 1,000 commonest words, for the sorting;
`... material.py words` reads the sorting (slippery.tsv) and writes words.md and words.json: 50 of
them taken evenly, with sentences, wrong answers and gap questions chosen by rule."""

import collections
import json
import pickle
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent
FIRST_TRIAL = HERE.parent / "trial"
DATA = HERE.parents[3] / "data"
PACK = DATA / "packs" / "test" / "pack.sqlite"
KEPT = DATA / "dev" / "lean-library.pickle"
LISTED = 1000
# Words that wrong answers and kanji examples may come from.
COMMON = 6000
# As many slippery words among the 50 as among the 1,000: one in five.
PLAIN_SAMPLE, SLIPPERY_SAMPLE = 40, 10
CHOICES = 8
LONG_MEANING = 24
KANJI = re.compile(r"[一-鿿]")
STOP = set(
    "to be a an the of in on at for with and or it is as by from up out so do get one one's "
    "someone something not very who which that this way thing".split()
)

O_AND_U = "おこそとのほもよろごぞどぼぽょうくすつぬふむゆるぐずづぶぷゅ"
VOICED = dict(zip("かきくけこさしすせそたちつてとはひふへほ", "がぎぐげござじずぜぞだぢづでどばびぶべぼ", strict=True))
PLAIN = {voiced: plain for plain, voiced in VOICED.items()}


def shortened(gloss: str) -> str:
    """A long meaning without its remarks in brackets, up to its first comma."""
    if len(gloss) <= LONG_MEANING:
        return gloss
    bare = re.sub(r" ?\([^)]*\)", "", gloss).strip(" ,") or gloss
    return bare if len(bare) <= LONG_MEANING else bare.split(",")[0]


@dataclass
class Word:
    id: str
    spelling: str
    readings: list[str]
    glosses: list[str]
    role: str
    rank: int
    sentences: list[tuple[str, int, int]] = field(default_factory=list)

    @property
    def meaning(self) -> set[str]:
        return set(re.findall(r"[a-z']+", " ".join(self.glosses[:4]).lower())) - STOP

    @property
    def tail(self) -> str:
        """The kana it ends in after its last kanji, as べる in 食べる."""
        return re.split(KANJI, self.spelling)[-1] if KANJI.search(self.spelling) else ""

    @property
    def means(self) -> str:
        first, *more = (shortened(gloss) for gloss in self.glosses[:2])
        return f"{first}, {more[0]}" if more and len(first) < 14 and len(more[0]) < 24 else first


class Library:
    def __init__(self) -> None:
        pack = sqlite3.connect(f"file:{PACK.as_posix()}?mode=ro", uri=True)
        self.texts = {
            passage: (text, english)
            for passage, text, english in pack.execute(
                "select p.id, p.text, t.text from passages p join translations t on t.passage = p.id"
                " where p.source = 'tatoeba' and length(p.text) between 7 and 26"
            )
        }
        counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
        self.holds: dict[str, set[str]] = collections.defaultdict(set)
        places: dict[str, list[tuple[str, int, int]]] = collections.defaultdict(list)
        for item, spelling, passage, start, end in pack.execute(
            "select item, spelling, passage, start, end from occurrences"
        ):
            if item.startswith("w:"):
                counts[item][spelling] += 1
                if passage in self.texts:
                    self.holds[passage].add(item)
                    places[item].append((passage, start, end))
        entries = {
            row[0]: (json.loads(row[1]), json.loads(row[2]), json.loads(row[3]), row[4])
            for row in pack.execute("select id, spellings, readings, glosses, role from words")
        }
        found = sorted(
            (item for item in counts if item in entries and entries[item][2]),
            key=lambda item: -counts[item].total(),
        )
        self.words: dict[str, Word] = {}
        for rank, item in enumerate(found[:COMMON]):
            spellings, readings, glosses, role = entries[item]
            known = [s for s, _ in counts[item].most_common() if s in {*spellings, *readings}]
            spelling = known[0] if known else (spellings or readings)[0]
            self.words[item] = Word(item, spelling, readings, glosses, role, rank, places[item])
        self.common = list(self.words.values())

    def difficulty(self, passage: str, word: Word) -> tuple[int, int]:
        others = self.holds[passage] - {word.id}
        hardest = max((self.words[o].rank if o in self.words else COMMON for o in others), default=0)
        return hardest, len(self.texts[passage][0])

    def by_rule(self, word: Word) -> list[tuple[str, int, int]]:
        """Its sentences that hold it once and say its meaning in English, the easiest first."""
        times = collections.Counter(passage for passage, _, _ in word.sentences)
        telling = [
            place
            for place in word.sentences
            if times[place[0]] == 1
            and len(self.texts[place[0]][0]) >= 8
            and word.meaning & set(re.findall(r"[a-z']+", self.texts[place[0]][1].lower()))
        ]
        in_kanji = bool(KANJI.search(word.spelling))

        def order(place: tuple[str, int, int]) -> tuple[bool, tuple[int, int]]:
            passage, start, end = place
            other_spelling = in_kanji and not KANJI.search(self.texts[passage][0][start:end])
            return other_spelling, self.difficulty(passage, word)

        return sorted(telling, key=order)


def altered(stem: str) -> list[str]:
    """Slips a learner makes in a reading: a vowel too short or too long, a sound voiced or not, a
    small っ lost."""
    slips, unlikely = [], []
    for n, kana in enumerate(stem):
        before, after = stem[:n], stem[n + 1 :]
        if n and kana == "う" and stem[n - 1] in O_AND_U:
            slips.append(before + after)
        elif kana in O_AND_U and kana != "う" and after[:1] not in ("う", "ゃ", "ゅ", "ょ") and n:
            (slips if after else unlikely).append(before + kana + "う" + after)
        if kana == "っ":
            slips.append(before + after)
        if other := VOICED.get(kana) or PLAIN.get(kana):
            (slips if n else unlikely).append(before + other + after)
    return slips + unlikely


def relatives(word: Word, common: list[Word]) -> list[Word]:
    """Common words like it on the page: a shared kanji first, then the same ending; of another
    meaning, and not the same writing with another reading, which would be right too."""
    kanji = set(KANJI.findall(word.spelling))

    def likeness(other: Word) -> int:
        shared = len(kanji & set(KANJI.findall(other.spelling)))
        same_shape = len(KANJI.findall(other.spelling)) == len(KANJI.findall(word.spelling))
        return 4 * bool(shared) + 2 * (same_shape and other.tail == word.tail)

    unlike = [
        o
        for o in common
        if o.spelling != word.spelling and o.role == word.role and not o.meaning & word.meaning
    ]
    return sorted(unlike, key=lambda o: (-likeness(o), abs(o.rank - word.rank)))


def wrong_readings(word: Word, near: list[Word], right_too: set[str]) -> list[str]:
    if not KANJI.search(word.spelling):
        return []
    right = word.readings[0]
    stem = right.removesuffix(word.tail) if word.tail else right
    slips = [slip + right[len(stem) :] for slip in altered(stem)]
    # One is what a word like it is read, the rest are slips; more of the first where slips run out.
    like = [o.readings[0] for o in near if KANJI.search(o.spelling) and o.tail == word.tail]
    like = [reading for reading in like if abs(len(reading) - len(right)) <= 1]
    chosen = []
    for reading in (*like[:1], *slips, *like[1:]):
        if reading not in {*right_too, *chosen}:
            chosen.append(reading)
    # With one or none, the kana in the word already give its reading away: no question.
    return chosen[:3] if len(chosen) > 1 else []


def write_list(library: Library) -> None:
    listed = library.common[:LISTED]
    first_gloss = collections.defaultdict(list)
    for word in listed:
        for gloss in word.glosses[:2]:
            first_gloss[gloss.lower()].append(word)
    lines = []
    for number, word in enumerate(listed, 1):
        twins = {
            o.spelling
            for gloss in word.glosses[:2]
            for o in first_gloss[gloss.lower()]
            if o.id != word.id
        }
        signs = [f"same English as {'、'.join(sorted(twins))}"] if twins else []
        if word.role == "other":
            signs.append("adverb or the like")
        if not library.by_rule(word):
            signs.append("no clear sentence")
        reading = "" if word.spelling == word.readings[0] else f" {word.readings[0]}"
        lines.append(
            f"{number} {word.spelling}{reading}: {'; '.join(word.glosses[:3])}"
            + (f" [{'; '.join(signs)}]" if signs else "")
        )
    (HERE / "common.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(len(lines), "words,", sum("[" in line for line in lines), "with a sign,", sum(map(len, lines)), "characters")


def write_words(library: Library) -> None:
    slippery = {}
    for line in (HERE / "slippery.tsv").read_text(encoding="utf-8").splitlines():
        number, _, twins = line.split("\t")
        slippery[int(number) - 1] = twins
    tried = {w["id"] for w in json.loads((FIRST_TRIAL / "words.json").read_text(encoding="utf-8"))}
    left = [w for w in library.common[:LISTED] if w.id not in tried and w.sentences]

    def evenly(words: list[Word], number: int) -> list[Word]:
        step = len(words) // number
        return words[step // 2 :: step][:number]

    plain = evenly([w for w in left if w.rank not in slippery], PLAIN_SAMPLE)
    hard = evenly([w for w in left if w.rank in slippery], SLIPPERY_SAMPLE)
    sample = sorted([*plain, *hard], key=lambda w: w.rank)

    cards = {
        part["kanji"]: part
        for entry in json.loads((FIRST_TRIAL / "entries.json").read_text(encoding="utf-8"))
        for part in entry["kanji"]
    }
    result, page, new_kanji = [], [], []
    for word in sample:
        near = relatives(word, library.common[:3000])
        ruled = library.by_rule(word)
        twins = slippery.get(word.rank)
        new_kanji += [k for k in KANJI.findall(word.spelling) if k not in {*cards, *new_kanji}]
        kind = "slippery" if twins is not None else "plain" if ruled else "no clear sentence"
        meanings = {o.means.split(", ")[0]: o.means for o in reversed(near[:40])}
        others = [m for m in reversed(meanings.values()) if m != word.means]
        writings = [o for o in library.common if o.spelling == word.spelling]
        item = {
            "id": word.id,
            "word": word.spelling,
            "readings": word.readings,
            "glosses": word.glosses,
            "means": word.means,
            "kind": kind,
            "wrong_readings": wrong_readings(
                word, near, {r for o in [word, *writings] for r in o.readings}
            ),
            "wrong_meanings": others[:3],
            "options": list(dict.fromkeys(o.spelling for o in near))[:3],
        }
        reading = "" if word.spelling == word.readings[0] else f" ({word.readings[0]})"
        head = f"## {word.spelling}{reading}: {'; '.join(word.glosses[:4])}\n"
        if kind == "plain":
            shown, asked = ruled[0], ruled[1] if len(ruled) > 1 else ruled[0]
            item["sentence"] = shown[0]
            item["asked"] = asked[0]
            item["spare"] = ruled[2][0] if len(ruled) > 2 else asked[0]
            places = [shown, asked, *ruled[2:3]]
            page.append(f"{head}Shown: {' | '.join(library.texts[shown[0]])}\n")
        else:
            easiest = sorted(word.sentences, key=lambda p: library.difficulty(p[0], word))
            places = [*ruled[:CHOICES], *(p for p in easiest if p not in ruled)][:CHOICES]
            item["sentence"] = item["asked"] = None
            mark = f"SLIPPERY, with {twins}." if kind == "slippery" else "CHOOSE A SENTENCE."
            page.append(
                f"{head}{mark}\n"
                + "".join(f"- {p[0]} {' | '.join(library.texts[p[0]])}\n" for p in places)
            )
        item["sentences"] = {p[0]: [*library.texts[p[0]], p[1], p[2]] for p in places}
        result.append(item)

    kanji = [
        f"{k}: {'; '.join(f'{o.spelling} ({o.readings[0]}, {o.glosses[0]})' for o in library.common if k in o.spelling and o not in sample)[:260]}"
        for k in new_kanji
    ]
    (HERE / "words.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    (HERE / "words.md").write_text(
        "# Kanji without a card yet, and common words they are in\n\n"
        + "\n".join(kanji)
        + "\n\n# Words\n\n"
        + "\n".join(page),
        encoding="utf-8",
        newline="\n",
    )
    print(len(result), "words,", len(new_kanji), "new kanji cards;", end=" ")
    print(collections.Counter(w["kind"] for w in result))
    for w in result:
        print(w["word"], w["means"], w["wrong_readings"], w["wrong_meanings"], sep=" | ")


def library() -> Library:
    """Read from the pack once and kept, since reading it takes minutes on the stick."""
    if KEPT.exists() and KEPT.stat().st_mtime > PACK.stat().st_mtime:
        return pickle.loads(KEPT.read_bytes())
    read = Library()
    KEPT.write_bytes(pickle.dumps(read))
    return read


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case ["list"]:
            write_list(library())
        case ["words"]:
            write_words(library())
        case _:
            sys.exit("usage: material.py list|words")
