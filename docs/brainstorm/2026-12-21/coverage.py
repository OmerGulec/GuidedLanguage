"""How many real passages a learner can read in full knowing only the commonest N items.

Items are the pack's words and grammar forms, ranked by how many distinct passages hold them. At each
span where grammar forms compete (the three readings of に), only the likeliest counts. A passage is
fully known when every item in it is in the top N and no Japanese character is left unanalysed
(names count as read). "One new" means exactly one item outside the top N.

Usage: uv run python coverage.py PACK
"""

import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict

SIZES = (50, 100, 200, 300, 500, 1000, 2000, 4000)
SAMPLE_SIZES = (100, 300, 1000)
SAMPLES = 12
MIN_CHARACTERS = 8
JAPANESE = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u30fc\u4e00-\u9fff々]")

pack = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
random.seed(1)

strings = dict(pack.execute("SELECT id, text FROM passages"))
source = dict(pack.execute("SELECT id, source FROM passages"))
english: dict[str, str] = dict(pack.execute("SELECT passage, text FROM translations"))
for passage, text in pack.execute(
    "SELECT l.passage, t.english FROM line_translations t JOIN lines l USING (text, number)"
):
    english.setdefault(passage, text)

covered: dict[str, set[int]] = defaultdict(set)
for passage, start, end in pack.execute("SELECT passage, start, end FROM names"):
    covered[passage].update(range(start, end))

words: dict[str, set[str]] = defaultdict(set)
grammar_spans: dict[tuple[str, int, int], tuple[float, str]] = {}
for passage, item, start, end, probability in pack.execute(
    "SELECT passage, item, start, end, probability FROM occurrences"
):
    covered[passage].update(range(start, end))
    if item.startswith("w:"):
        words[passage].add(item)
        continue
    key = (passage, start, end)
    if key not in grammar_spans or probability > grammar_spans[key][0]:
        grammar_spans[key] = (probability, item)

items: dict[str, set[str]] = {p: set(w) for p, w in words.items()}
for (passage, _, _), (_, item) in grammar_spans.items():
    items.setdefault(passage, set()).add(item)

seen_strings: set[str] = set()
passages: list[str] = []
unanalysed = 0
for passage, string in strings.items():
    if string in seen_strings or passage not in items:
        continue
    seen_strings.add(string)
    gaps = [i for i, c in enumerate(string) if JAPANESE.match(c) and i not in covered[passage]]
    if gaps:
        unanalysed += 1
        continue
    passages.append(passage)

print(f"distinct passages: {len(seen_strings):,}; left out with unanalysed Japanese: {unanalysed:,}")
print(f"counted: {len(passages):,}\n")

frequency = Counter(item for p in passages for item in items[p])
rank = {item: i for i, (item, _) in enumerate(frequency.most_common())}
print("commonest 30:", [item for item, _ in frequency.most_common(30)], "\n")

hardest = {p: max(rank[i] for i in items[p]) for p in passages}
second = {
    p: sorted((rank[i] for i in items[p]), reverse=True)[1] if len(items[p]) > 1 else -1
    for p in passages
}

print(f"{'top N':>6} {'fully known':>12} {'of them >=8 chars':>18} {'with English':>13} {'one new':>9}   by source (fully known)")
for size in SIZES:
    known = [p for p in passages if hardest[p] < size]
    long = [p for p in known if len(strings[p]) >= MIN_CHARACTERS]
    translated = [p for p in long if p in english]
    one_new = sum(1 for p in passages if hardest[p] >= size and second[p] < size)
    by_source = Counter(source[p] for p in long)
    print(f"{size:>6} {len(known):>12,} {len(long):>18,} {len(translated):>13,} {one_new:>9,}   {dict(by_source)}")

for size in SAMPLE_SIZES:
    long = [p for p in passages if hardest[p] < size and len(strings[p]) >= MIN_CHARACTERS]
    print(f"\n--- {SAMPLES} random fully known passages of 8+ characters, top {size} ---")
    for p in random.sample(long, min(SAMPLES, len(long))):
        print(f"[{source[p]}] {strings[p]}  |  {english.get(p, '-')}")
