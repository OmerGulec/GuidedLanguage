"""What a script can do for the word pages, so that Claude writes only what needs a person.

From `server/`, with this file's path:
`... material.py list` writes common.md, the 5,000 commonest words, for the sorting;
`... material.py cut BATCH NUMBER` reads the sorting (slippery.tsv) and writes words.md and words.json
in the folder BATCH: the next words of those without a page, with sentences and wrong readings
chosen by rule. Batches may be cut ahead: a word or a kanji in one is left out of the next;
`... material.py cut BATCH NUMBER LIST` takes them from a list instead, however common they are: a
file with a word's id first on each line;
`... material.py more BATCH WORD...` adds further sentences for those words, where none of theirs
makes a fair question;
`... material.py stale` names the pages whose sentences no longer hold their word in this pack."""

import collections
import json
import pickle
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent
DATA = HERE.parents[3] / "data"
CONTENT = HERE.parents[3] / "content" / "ja"
PACK = DATA / "packs" / "ja" / "pack.sqlite"
KEPT = DATA / "dev" / "lean-library.pickle"
LISTED = 5000
# Words that wrong answers and kanji examples may come from.
COMMON = 6000
# Sentences to choose from: where the script's own choice should do, and where it may not.
FEW, CHOICES = 5, 8
# How long a sentence may be, and how long for a word that has fewer than two of those.
SHORTEST, LONGEST, LONGEST_FOR_RARE = 7, 26, 45
ENOUGH = 2
READINGS = 3
# Where a sentence stands by itself, taken before a line out of a chat or a story.
SENTENCES = "tatoeba"
# Texts that repeat their own words, 魔王 or 静音, a name: a word met nearly only there is left for
# later, however often.
STORIES = {"vn", "scp", "manga"}
NEARLY_ONLY = 0.9
# A stammered そ and what is taught as grammar.
NOT_TAUGHT = {"ソ", "が", "て"}
# Marks of a line that needs what was said around it, or that names somebody in a chat.
OUT_OF_PLACE = re.compile(r"[@＠（）()「」『』…♪☆★～〜＜＞<>]|笑")
# Two sentences are alike when they share this much of their other words.
ALIKE = 0.5
LONG_MEANING = 24
KANJI = re.compile(r"[一-鿿]")
STOP = set(
    "to be a an the of in on at for with and or it is as by from up out so do get one one's "
    "someone something not very who which that this way thing".split()
)

O_AND_U = "おこそとのほもよろごぞどぼぽょうくすつぬふむゆるぐずづぶぷゅ"
VOICED = dict(
    zip(
        "かきくけこさしすせそたちつてとはひふへほ",
        "がぎぐげござじずぜぞだぢづでどばびぶべぼ",
        strict=True,
    )
)
PLAIN = {voiced: plain for plain, voiced in VOICED.items()}


def shortened(gloss: str) -> str:
    """A long meaning without its remarks in brackets, up to its first comma."""
    if len(gloss) <= LONG_MEANING:
        return gloss
    bare = gloss
    while (outer := re.sub(r" ?\([^()]*\)", "", bare)) != bare:
        bare = outer
    bare = bare.strip(" ,") or gloss
    return bare if len(bare) <= LONG_MEANING else bare.split(",")[0]


@dataclass(frozen=True)
class Place:
    """Where a passage has a word, and in which of its spellings."""

    passage: str
    start: int
    end: int
    spelling: str


@dataclass
class Word:
    id: str
    spelling: str
    readings: list[str]
    glosses: list[str]
    role: str
    rank: int
    # The share of its places that are in stories.
    told: float = 0
    sentences: list[Place] = field(default_factory=list)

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
        self.texts: dict[str, tuple[str, str]] = {}
        self.sources: dict[str, str] = {}
        for passage, source, text, english in pack.execute(
            "select p.id, p.source, p.text, t.text from passages p"
            " join translations t on t.passage = p.id where length(p.text) between ? and ?",
            (SHORTEST, LONGEST_FOR_RARE),
        ):
            if source == SENTENCES or not OUT_OF_PLACE.search(text):
                self.texts[passage] = (text, english)
                self.sources[passage] = source
        counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
        self.holds: dict[str, set[str]] = collections.defaultdict(set)
        places: dict[str, list[Place]] = collections.defaultdict(list)
        told: collections.Counter[str] = collections.Counter()
        for item, spelling, passage, start, end, source in pack.execute(
            "select o.item, o.spelling, o.passage, o.start, o.end, p.source"
            " from occurrences o join passages p on p.id = o.passage"
        ):
            if item.startswith("w:"):
                counts[item][spelling] += 1
                told[item] += source in STORIES
                if passage in self.texts:
                    self.holds[passage].add(item)
                    places[item].append(Place(passage, start, end, spelling))
        entries = {
            row[0]: (json.loads(row[1]), json.loads(row[2]), json.loads(row[3]), row[4])
            for row in pack.execute("select id, spellings, readings, glosses, role from words")
        }
        found = sorted(
            (item for item in counts if item in entries and entries[item][2]),
            key=lambda item: -counts[item].total(),
        )
        self.words: dict[str, Word] = {}
        for rank, item in enumerate(found):
            spellings, readings, glosses, role = entries[item]
            known = [s for s, _ in counts[item].most_common() if s in {*spellings, *readings}]
            spelling = known[0] if known else (spellings or readings)[0]
            # A word written in kana is shown as the dictionary first has it: いいえ, not いえ.
            if spelling not in spellings:
                spelling = readings[0]
            share = told[item] / counts[item].total()
            short = [p for p in places[item] if len(self.texts[p.passage][0]) <= LONGEST]
            sentences = short if len(short) >= ENOUGH else places[item]
            self.words[item] = Word(item, spelling, readings, glosses, role, rank, share, sentences)
        self.common = [*self.words.values()][:COMMON]

    def difficulty(self, passage: str, word: Word) -> tuple[int, int]:
        others = self.holds[passage] - {word.id}
        ranks = (self.words[o].rank if o in self.words else COMMON for o in others)
        hardest = min(max(ranks, default=0), COMMON)
        return hardest, len(self.texts[passage][0])

    def by_rule(self, word: Word, had: frozenset[str] = frozenset()) -> list[Place]:
        """Its sentences that hold it once and say its meaning in English, the best first; none
        that it had before."""
        times = collections.Counter(place.passage for place in word.sentences)
        telling = [
            place
            for place in word.sentences
            if times[place.passage] == 1
            and place.passage not in had
            and len(self.texts[place.passage][0]) >= 8
            and word.meaning & set(re.findall(r"[a-z']+", self.texts[place.passage][1].lower()))
        ]
        return self.varied(word, sorted(telling, key=lambda place: self.order(word, place)))

    def order(self, word: Word, place: Place) -> tuple[bool, bool, tuple[int, int]]:
        """In the spelling the word is taught in first, then a sentence that stands by itself, then
        the easiest."""
        return (
            place.spelling != word.spelling,
            self.sources[place.passage] != SENTENCES,
            self.difficulty(place.passage, word),
        )

    def varied(self, word: Word, places: list[Place]) -> list[Place]:
        """The places in their order, but for those that say much what an earlier one says."""
        kept: list[Place] = []
        said: list[set[str]] = []
        for place in places:
            others = self.holds[place.passage] - {word.id}
            if len(kept) == CHOICES:
                break
            if all(not _alike(others, earlier) for earlier in said):
                kept.append(place)
                said.append(others)
        return kept


def _alike(some: set[str], others: set[str]) -> bool:
    either = some | others
    return not either or len(some & others) / len(either) >= ALIKE


def altered(stem: str) -> list[str]:
    """Slips a learner makes in a reading: a vowel too short or too long, a sound voiced or not, a
    small っ lost."""
    slips, unlikely = [], []
    for n, kana in enumerate(stem):
        before, after = stem[:n], stem[n + 1 :]
        if n and kana == "う" and stem[n - 1] in O_AND_U:
            slips.append(before + after)
        elif kana in "ゅょ" and after[:1] != "う":
            # Drawn out anywhere else it makes what no word sounds like (くるま: くるうま).
            slips.append(before + kana + "う" + after)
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
    # One is what a word with a kanji of its own is read, the rest are slips; more of the first
    # where slips run out. Any other word's reading would give itself away (毎年: じゆう).
    kanji = set(KANJI.findall(word.spelling))
    like = [
        o.readings[0]
        for o in near
        if kanji & set(KANJI.findall(o.spelling)) and o.tail == word.tail
    ]
    like = [reading for reading in like if abs(len(reading) - len(right)) <= 1]
    chosen = []
    for reading in (*like[:1], *slips, *like[1:]):
        if reading not in {*right_too, *chosen}:
            chosen.append(reading)
    return chosen[:READINGS]


def described(library: Library, words: list[Word]) -> list[str]:
    """A line for each word: its place, its meanings, and signs that it may be slippery."""
    first_gloss = collections.defaultdict(list)
    among = {word.id: word for word in (*library.common[:LISTED], *words)}
    for word in among.values():
        for gloss in word.glosses[:2]:
            first_gloss[gloss.lower()].append(word)
    lines = []
    for word in words:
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
            f"{word.rank + 1} {word.spelling}{reading}: {'; '.join(word.glosses[:3])}"
            + (f" [{'; '.join(signs)}]" if signs else "")
        )
    return lines


def write_list(library: Library) -> None:
    lines = described(library, library.common[:LISTED])
    (HERE / "common.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(
        len(lines),
        "words,",
        sum("[" in line for line in lines),
        "with a sign,",
        sum(map(len, lines)),
        "characters",
    )


def batches(name: str) -> list[Any]:
    """That file of every batch cut so far."""
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(HERE.glob(f"*/{name}"))]


def asked_for(library: Library, path: Path) -> list[Word]:
    """The words of a list that have no page and are in no batch that keeps them, the commonest
    first. Whoever made the list has chosen them, so no other rule holds one back."""
    ids = [line.split("\t")[0] for line in path.read_text(encoding="utf-8").splitlines()]
    if unknown := [id for id in ids if id not in library.words]:
        sys.exit(f"not in the library: {'、'.join(unknown)}")
    held = {page["id"] for path in (CONTENT / "words").glob("*.json") for page in parsed(path)}
    for path in HERE.glob("*/words.json"):
        left_out = left_out_of(path.parent)
        held |= {word["id"] for word in parsed(path)["words"] if word["word"] not in left_out}
    words = [library.words[id] for id in dict.fromkeys(ids) if id not in held]
    return sorted(words, key=lambda word: word.rank)


def parsed(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def left_out_of(folder: Path) -> set[str]:
    checked = folder / "corrections.json"
    corrections = parsed(checked) if checked.exists() else {}
    return {word["word"] for word in corrections.get("words", []) if "left_out" in word}


def refiled(library: Library) -> set[str]:
    """Words left out of a batch, since the library had another word's sentences under them, that
    have lost most of those sentences now, or are taught in another spelling or meaning; but for
    those that a batch has taken up since."""
    found, held = set(), set()
    for path in HERE.glob("*/words.json"):
        left_out = left_out_of(path.parent)
        for word in parsed(path)["words"]:
            if word["word"] not in left_out:
                held.add(word["id"])
                continue
            now = library.words.get(word["id"])
            if now is None:
                continue
            had = {sentence["passage"] for sentence in word["sentences"]}
            still = had & {place.passage for place in now.sentences}
            as_before = (now.spelling, now.means) == (word["word"], word["means"])
            if 2 * len(still) < len(had) or not as_before:
                found.add(word["id"])
    return found - held


def listed(library: Library, places: list[Place]) -> list[dict[str, Any]]:
    return [
        {
            "passage": place.passage,
            "text": library.texts[place.passage][0],
            "english": library.texts[place.passage][1],
            "start": place.start,
            "end": place.end,
        }
        for place in places
    ]


def as_line(number: int, sentence: dict[str, Any]) -> str:
    text, start, end = sentence["text"], sentence["start"], sentence["end"]
    return f"{number} {text[:start]}[{text[start:end]}]{text[end:]} | {sentence['english']}"


def further(library: Library, folder: Path, ids: set[str]) -> dict[str, list[dict[str, Any]]]:
    """Adds further sentences for these words of a batch, after those they have; none for a word that
    isn't among the common ones of this pack."""
    path = folder / "words.json"
    batch = json.loads(path.read_text(encoding="utf-8"))
    added = {}
    for word in (word for word in batch["words"] if word["id"] in ids & library.words.keys()):
        had = frozenset(sentence["passage"] for sentence in word["sentences"])
        added[word["id"]] = listed(library, library.by_rule(library.words[word["id"]], had))
        word["sentences"] += added[word["id"]]
    write(path, json.dumps(batch, ensure_ascii=False, indent=1))
    return added


def more(library: Library, folder: Path, spellings: list[str]) -> None:
    batch = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    chosen = [word for word in batch["words"] if word["word"] in spellings]
    added = further(library, folder, {word["id"] for word in chosen})
    for word in chosen:
        print(f"## {word['word']} ({word['reading']}): {word['means']}")
        for n, sentence in enumerate(added[word["id"]], len(word["sentences"]) + 1):
            print(as_line(n, sentence))


def uncut(library: Library) -> list[Word]:
    """The words among the commonest that are still to be cut."""
    pages = [parsed(path) for path in (CONTENT / "words").glob("*.json")]
    cut_before = {word["id"] for batch in batches("words.json") for word in batch["words"]}
    taken = {page["id"] for batch in pages for page in batch} | cut_before - refiled(library)
    return [
        word
        for word in library.common[:LISTED]
        if word.id not in taken
        and word.sentences
        and word.told < NEARLY_ONLY
        and word.spelling not in NOT_TAUGHT
    ]


def cut(library: Library, folder: Path, left: list[Word], number: int) -> None:
    slippery = {}
    for line in (HERE / "slippery.tsv").read_text(encoding="utf-8").splitlines():
        _, spelling, twins = line.split("\t")
        slippery[spelling] = twins
    carded = {*parsed(CONTENT / "kanji.json")}
    carded |= {kanji for batch in batches("words.json") for kanji in batch["kanji"]}

    words, page = [], []
    for word in left[:number]:
        writings = [o for o in library.common if o.spelling == word.spelling]
        real = {reading for o in (word, *writings) for reading in o.readings}
        readings = wrong_readings(word, relatives(word, library.common[:3000]), real)
        ruled = library.by_rule(word)
        plain = word.spelling not in slippery and len(ruled) > 1
        rest = sorted(word.sentences, key=lambda place: library.order(word, place))
        places = ruled[:FEW] if plain else library.varied(word, [*ruled, *rest])
        sentences = listed(library, places)
        words.append(
            {
                "id": word.id,
                "word": word.spelling,
                "reading": word.readings[0],
                "means": word.means,
                "wrong_readings": readings,
                "sentences": sentences,
            }
        )

        twins = slippery.get(word.spelling)
        marks = [f"SLIPPERY, with {twins}."] if twins else []
        marks += ["CHOOSE."] if not plain and not marks else []
        if KANJI.search(word.spelling):
            marks.append(f"READINGS by rule: {'、'.join(readings) or 'none'}.")
        read = "" if word.spelling == word.readings[0] else f" ({word.readings[0]})"
        page.append(f"## {word.spelling}{read}: {'; '.join(word.glosses[:4])}")
        page += [" ".join(marks)] if marks else []
        page += [as_line(n, sentence) for n, sentence in enumerate(sentences, 1)]
        page.append("")

    kanji = [
        k
        for k in dict.fromkeys(KANJI.findall("".join(w["word"] for w in words)))
        if k not in carded
    ]
    shown_in = [
        f"{k}: "
        + "; ".join(
            f"{o.spelling} ({o.readings[0]}, {o.glosses[0]})"
            for o in library.common
            if k in o.spelling
        )[:260]
        for k in kanji
    ]
    folder.mkdir()
    write(
        folder / "words.json",
        json.dumps({"kanji": kanji, "words": words}, ensure_ascii=False, indent=1),
    )
    heads = [
        "# Kanji without a card yet, and common words they are in",
        "",
        *shown_in,
        "",
        "# Words",
        "",
    ]
    write(folder / "words.md", "\n".join([*heads, *page]))
    hard = sum("SLIPPERY" in line for line in page)
    print(
        f"{folder.name}: {len(words)} words, {hard} slippery, {len(kanji)} new kanji; {len(left) - len(words)} left"
    )


def stale(library: Library) -> None:
    """Pages whose sentence, shown or asked, is filed under another word in this pack."""
    for path in sorted((CONTENT / "words").glob("*.json")):
        for page in json.loads(path.read_text(encoding="utf-8")):
            word = library.words.get(page["id"])
            if word is None:
                print(f"{path.stem} {page['word']}: not among the {COMMON} commonest")
                continue
            holding = {place.passage for place in word.sentences}
            if page["word"] != word.spelling:
                print(f"{path.stem} {page['word']}: now mostly {word.spelling}")
            asked = [("asked", page["gap"]["passage"])] if page["gap"] else []
            for use, passage in [("shown", page["passage"]), *asked]:
                if passage not in holding:
                    text = library.texts.get(passage, ("not in the pack", ""))[0]
                    print(f"{path.stem} {page['word']}: {use} {passage} {text}")


def write(path: Path, text: str) -> None:
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def library() -> Library:
    """Read from the pack once and kept, since reading it takes minutes on the stick."""
    if KEPT.exists() and KEPT.stat().st_mtime > PACK.stat().st_mtime:
        return pickle.loads(KEPT.read_bytes())
    read = Library()
    KEPT.write_bytes(pickle.dumps(read))
    return read


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case ["list"]:
            write_list(library())
        case ["cut", batch, number] if number.isdigit():
            words = library()
            cut(words, HERE / batch, uncut(words), int(number))
        case ["cut", batch, number, names] if number.isdigit():
            words = library()
            cut(words, HERE / batch, asked_for(words, Path(names)), int(number))
        case ["more", batch, *spellings] if spellings:
            more(library(), HERE / batch, spellings)
        case ["stale"]:
            stale(library())
        case _:
            sys.exit(
                "usage: material.py list | cut BATCH NUMBER [LIST] | more BATCH WORD... | stale"
            )


if __name__ == "__main__":
    # Run as the module others import, so that the library is kept under a name they can read.
    import material

    material.main()
