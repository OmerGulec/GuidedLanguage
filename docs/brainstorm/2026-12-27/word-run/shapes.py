"""How often the shape of a choice alone gives the right one away, a guess being right one time in four: shapes.py [BATCH...], all pages without one. Questions with fewer than four choices are left out, and those of a word's other spelling.

For each kind of question first what a learner could go by, as "the longest": how many questions have one such choice, and in how many of those it is the right one.
Then one figure for all of it at once: how often somebody picks right who learned from four fifths of the questions which shapes the right ones have, and sees nothing else of the last fifth."""

import collections
import json
import re
import sys

import numpy as np
from places import ROOT

# isort: split
# What places.py has made importable.
from readings import distance

from api.study import picks
from api.word_pages import read_word_pages
from core.cards import GAP, Card

KANJI = re.compile(r"[一-鿿々]")
KATAKANA = re.compile(r"[ァ-ヶー]")
SMALL = re.compile(r"[ゃゅょっャュョッ]")
VOICED = re.compile(r"[がぎぐげござじずぜぞだぢづでどばびぶべぼ]")
LITTLE_WORDS = """a an the and or not no something someone one's oneself of in on at for with by
    from as up out off down so that this it be get make""".split()
CHOICES = 4
FOLDS = 5
# Enough for the weights to settle.
STEPS = 6
# Holds the weights down where a shape is rare.
CAUTION = 1.0


def meaning(choice, others):
    parts = re.split("[,;] ", choice)
    words = re.findall(r"[A-Za-z'-]+", choice)
    return {
        "length": len(choice),
        "parts": len(parts),
        "words": len(words),
        "first part": len(parts[0]),
        "last part": len(parts[-1]),
        "longest word": max(map(len, words), default=0),
        "verbs": sum(part.startswith("to ") for part in parts),
        "ing": sum(part.split()[0].endswith("ing") for part in parts),
        "semicolon": ";" in choice,
        "hyphen": "-" in choice,
        "mark": bool(re.search(r"[!?…:]", choice)),
        "capital": bool(re.search(r"[A-Z]", choice)),
        **{f"'{word}'": word in words for word in LITTLE_WORDS},
    }


def word(choice, others):
    kanji = KANJI.findall(choice)
    return {
        "length": len(choice),
        "kanji": len(kanji),
        "katakana": len(KATAKANA.findall(choice)),
        "begins in kana": choice[0] not in kanji,
        "ends in kana": choice[-1] not in kanji,
        "kanji in common": sum(len({*kanji} & {*KANJI.findall(other)}) for other in others),
        **likeness(choice, others),
    }


def reading(choice, others):
    return {
        "length": len(choice),
        "small kana": len(SMALL.findall(choice)),
        "small っ": "っ" in choice,
        "voiced": len(VOICED.findall(choice)),
        "long vowels": len(re.findall("[うー]", choice)),
        "ん": "ん" in choice,
        "kana in common": sum(len({*choice} & {*other}) for other in others),
        **likeness(choice, others),
    }


def likeness(choice, others):
    apart = [distance(choice, other) for other in others]
    return {
        "likeness": -sum(apart),
        "nearest": -min(apart),
        "farthest": -max(apart),
        "same start": sum(choice[0] == other[0] for other in others),
        "same end": sum(choice[-1] == other[-1] for other in others),
    }


# What of each kind a learner could go by.
KINDS = {
    "meaning": (meaning, ("length", "parts")),
    "word": (word, ("length", "kanji", "likeness")),
    "reading": (reading, ("length", "likeness")),
}


def questions(batches):
    """The choices of each question by its kind, the right one first."""
    pages = read_word_pages()
    ids = [*pages.by_word]
    if batches:
        folder = ROOT / "content" / "ja" / "words"
        texts = [(folder / f"{batch}.json").read_text(encoding="utf-8") for batch in batches]
        ids = [page["id"] for text in texts for page in json.loads(text)]
    found = collections.defaultdict(list)
    for id in ids:
        page = pages.by_word[id]
        spelling = None if page.word == page.reading else page.word
        cards = [Card((id,), spelling, "recognize")]
        cards += [Card((id,), None, GAP)] if page.gap is not None else []
        for pick in (pick for card in cards for pick in picks(card, page)):
            choices = [pick.right, *(wrong.text for wrong in pick.wrong)]
            if len(choices) == CHOICES:
                found[pick.asks].append(choices)
    return found


def alone(values):
    """Which choice of each question has more of it than any other."""
    most = values == values.max(1, keepdims=True)
    return most & (most.sum(1, keepdims=True) == 1)


def learned(shapes):
    """How much each shape speaks for a choice: a logistic fit, by Newton's steps."""
    weights = np.zeros(shapes.shape[2])
    for _ in range(STEPS):
        chance = np.exp(shapes @ weights)
        chance /= chance.sum(1, keepdims=True)
        expected = np.einsum("qc,qcs->qs", chance, shapes)
        slope = (shapes[:, 0] - expected).sum(0) - CAUTION * weights
        flat = shapes.reshape(-1, len(weights))
        bend = (flat * chance.reshape(-1, 1)).T @ flat - expected.T @ expected
        weights += np.linalg.solve(bend + CAUTION * np.eye(len(weights)), slope)
    return weights


def picked_right(values):
    """How often the right one is picked by its shape, in questions not learned from."""
    shapes = np.concatenate(
        [values, np.log1p(np.abs(values)), alone(values), alone(-values)], 2
    ).astype(float)
    shapes -= shapes.mean((0, 1))
    shapes /= np.where(shapes.std((0, 1)) > 0, shapes.std((0, 1)), 1)
    fold = np.random.default_rng(0).permutation(len(shapes)) % FOLDS
    right = 0.0
    for n in range(FOLDS):
        score = shapes[fold == n] @ learned(shapes[fold != n])
        best = np.isclose(score, score.max(1, keepdims=True))
        right += (best[:, 0] / best.sum(1)).sum()
    return right / len(shapes)


def main(batches):
    for kind, asked in questions(batches).items():
        shape_of, telling = KINDS[kind]
        rows = [
            [shape_of(one, [*choices[:n], *choices[n + 1 :]]) for n, one in enumerate(choices)]
            for choices in asked
        ]
        names = [*rows[0][0]]
        values = np.array([[[float(s[name]) for name in names] for s in row] for row in rows])
        print(f"{kind}: {len(asked)} questions, right by shape alone {picked_right(values):.0%}")
        for name in telling:
            of_it = values[..., [names.index(name)]]
            for most, only in (("most", alone(of_it)), ("least", alone(-of_it))):
                count = int(only.any(1).sum())
                share = f"{only[:, 0].sum() / count:.0%}" if count else "none"
                print(f"  {most} {name}: {count}, right in {share}")


if __name__ == "__main__":
    main(sys.argv[1:])
