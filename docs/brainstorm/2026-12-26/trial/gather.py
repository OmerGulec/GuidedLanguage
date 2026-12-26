"""The raw material for the trial: the words the owner missed most in Renshuu, each with the words a
computer finds near it, the common words its kanji are in, and real translated sentences.

`uv run python ../docs/brainstorm/2026-12-26/trial/gather.py` from `server/`; writes words.md for
the writer and words.json for the scripts."""

import collections
import json
import re
import sqlite3
from pathlib import Path

import fugashi

HERE = Path(__file__).parent
DATA = HERE.parents[3] / "data"
WORDS = 50
COMMON = 6000
SENTENCES = 14
KANJI = re.compile(r"[一-鿿]")
STOP = set(
    "to be a an the of in on at for with and or one's oneself something someone not very it is as "
    "by from up out so do get make have way thing person time".split()
)


def opened(name: str) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{(DATA / name).as_posix()}?mode=ro", uri=True)


def distance(a: str, b: str) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        row = new
    return row[-1]


def main() -> None:
    history, pack = opened("users.sqlite"), opened("packs/test/pack.sqlite")
    asked: collections.Counter[str] = collections.Counter()
    missed: collections.Counter[str] = collections.Counter()
    for (payload,) in history.execute(
        "select payload from events where kind='Reviewed' and origin='renshuu'"
    ):
        review = json.loads(payload)
        if found := re.match(r"w:\d+", review["card"]):
            asked[found[0]] += 1
            missed[found[0]] += not review["passed"]
    chosen = [word for word, _ in missed.most_common(WORDS)]

    entries = {
        word: (json.loads(spellings), json.loads(readings), json.loads(glosses))
        for word, spellings, readings, glosses in pack.execute(
            "select id, spellings, readings, glosses from words"
        )
    }
    translated = {
        passage: (text, english)
        for passage, text, english in pack.execute(
            "select p.id, p.text, t.text from passages p join translations t on t.passage = p.id"
            " where p.source = 'tatoeba' and length(p.text) between 7 and 30"
        )
    }
    # Read once from end to end: looking words up one by one is slow on the stick.
    counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    holds: dict[str, set[str]] = collections.defaultdict(set)
    for word, spelling, passage in pack.execute("select item, spelling, passage from occurrences"):
        if word.startswith("w:"):
            counts[word][spelling] += 1
            if passage in translated:
                holds[passage].add(word)
    found_in: dict[str, list[str]] = collections.defaultdict(list)
    for passage, words in holds.items():
        for word in words.intersection(chosen):
            found_in[word].append(passage)
    # それに and それで: the analyser never finds them whole, so they are found by how they open a line.
    for word in chosen:
        if word not in found_in:
            opening = f"{entries[word][1][0]}、"
            found_in[word] = [p for p, (text, _) in translated.items() if text.startswith(opening)]
    common = sorted(counts, key=lambda w: -sum(counts[w].values()))[:COMMON]
    rank = {word: n for n, word in enumerate(common)}

    def shown(word: str) -> str:
        spellings, readings, _ = entries[word]
        known = [s for s, _ in counts[word].most_common() if s in {*spellings, *readings}]
        return known[0] if known else readings[0]

    spelt = {word: shown(word) for word in {*common, *chosen}}
    meant = {
        word: set(re.findall(r"[a-z']+", " ".join(entries[word][2][:3]).lower())) - STOP
        for word in spelt
    }

    def nearness(a: str, b: str) -> int:
        points = 2 * bool(set(KANJI.findall(spelt[a])) & set(KANJI.findall(spelt[b])))
        one, other = entries[a][1][0], entries[b][1][0]
        if min(len(one), len(other)) >= 3 and abs(len(one) - len(other)) <= 1:
            points += max(0, 3 - distance(one, other)) if distance(one, other) <= 1 else 0
        shared = len(meant[a] & meant[b])
        return points + (1 + shared if shared else 0)

    tagger = fugashi.Tagger()
    result, page = [], []
    for word in chosen:
        _, readings, glosses = entries[word]
        near = sorted(
            ((nearness(word, other), rank[other], other) for other in common if other != word),
            key=lambda found: (-found[0], found[1]),
        )
        near = [other for points, _, other in near[:10] if points >= 2]
        token = tagger(spelt[word])
        accent = token[0].feature.aType if len(token) == 1 else None

        def difficulty(passage: str, word: str = word) -> tuple[int, int]:
            others = (rank.get(other, COMMON) for other in holds[passage] - {word})
            return max(others, default=0), len(translated[passage][0])

        easiest = sorted(found_in[word], key=difficulty)[:SENTENCES]
        passages = [(passage, *translated[passage]) for passage in easiest]

        parts = {
            kanji: [
                f"{spelt[o]} ({entries[o][1][0]}, {entries[o][2][0]})"
                for o in common
                if o != word and kanji in spelt[o]
            ][:7]
            for kanji in KANJI.findall(spelt[word])
        }
        result.append(
            {
                "id": word,
                "word": spelt[word],
                "readings": readings,
                "glosses": glosses,
                "accent": accent,
                "asked": asked[word],
                "missed": missed[word],
                "sentences": {p: [text, english] for p, text, english in passages},
            }
        )
        page.append(
            f"## {word} {spelt[word]} ({'、'.join(readings[:2])})\n"
            f"Means: {'; '.join(glosses)}. Missed {missed[word]} of {asked[word]}.\n"
            f"A computer finds near it: "
            + "; ".join(f"{spelt[o]} ({entries[o][1][0]}, {entries[o][2][0]})" for o in near)
            + "\n"
            + "".join(f"{kanji} is in: {'; '.join(found)}\n" for kanji, found in parts.items())
            + "".join(f"- {p} {text} | {english}\n" for p, text, english in passages)
        )

    (HERE / "words.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"
    )
    (HERE / "words.md").write_text("\n".join(page), encoding="utf-8", newline="\n")
    print(len(result), "words;", len("\n".join(page)), "characters; fewest sentences:")
    print(sorted((len(w["sentences"]), w["word"]) for w in result)[:8])
    print([(w["word"], w["accent"]) for w in result])


if __name__ == "__main__":
    main()
