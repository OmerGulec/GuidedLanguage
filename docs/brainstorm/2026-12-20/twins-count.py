"""Count twin pairs: passages with the same content words but different grammar and different English.

The content key is what the owner's gleaning sees: the dictionary forms of the words, no particles or
endings. A twin differs only in grammar forms and means something else (different English).
"""

import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from itertools import combinations

pack = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)

grammar = dict(pack.execute("SELECT id, position FROM grammar"))
print("grammar ids:", sorted(grammar, key=lambda g: grammar[g] if grammar[g] is not None else 999))

# Forms whose presence changes register or tone, not who did what or whether it happened.
STYLE = {"da", "desu", "masu", "ne", "yo", "copula-forms", "sentence-shape", "masu-stem", "yone", "na", "wa", "kana", "sa", "zo", "ze", "no"}

english: dict[str, str] = dict(pack.execute("SELECT passage, text FROM translations"))
for passage, text in pack.execute(
    "SELECT l.passage, t.english FROM line_translations t JOIN lines l USING (text, number)"
):
    english.setdefault(passage, text)
source = dict(pack.execute("SELECT id, source FROM passages"))
jp = {}
common = {w: c for w, c in pack.execute("SELECT id, common FROM words")}
print("passages with English:", len(english))


def form(item: str) -> str:
    return item.split(".")[0]


groups: dict[tuple, list] = defaultdict(list)
current, words, forms, all_common = None, [], set(), True


def flush() -> None:
    if current is not None and current in english and words:
        groups[tuple(sorted(words))].append((current, frozenset(forms), all_common))


for passage, item in pack.execute(
    "SELECT passage, item FROM occurrences ORDER BY passage"
):
    if passage != current:
        flush()
        current, words, forms, all_common = passage, [], set(), True
    if item.startswith("w:"):
        words.append(item)
        all_common = all_common and bool(common.get(item))
    elif item in grammar:
        forms.add(form(item))
flush()


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


twins = []
paraphrases = 0
for key, members in groups.items():
    if len(members) < 2:
        continue
    for (a, fa, ca), (b, fb, cb) in combinations(members[:40], 2):
        if fa == fb:
            continue
        diff = (fa ^ fb) - STYLE
        if not diff or norm(english[a]) == norm(english[b]):
            paraphrases += 1
            continue
        twins.append((key, a, b, diff, ca and cb))

print("content keys with 2+ translated passages:", sum(1 for m in groups.values() if len(m) >= 2))
print("form-only paraphrase pairs (style diff or same English):", paraphrases)
print("twin pairs:", len(twins))
print("  minimal (exactly one meaning form differs):", sum(1 for t in twins if len(t[3]) == 1))
print("  all words common:", sum(1 for t in twins if t[4]))
print("  by content-key size:", sorted(Counter(min(len(t[0]), 6) for t in twins).items()))
print("  by source pair:", Counter(tuple(sorted((source[t[1]], source[t[2]]))) for t in twins).most_common())

per_form_pairs = Counter()
per_form_passages = defaultdict(set)
per_form_minimal = Counter()
for key, a, b, diff, c in twins:
    for f in diff:
        per_form_pairs[f] += 1
        per_form_passages[f] |= {a, b}
        if len(diff) == 1:
            per_form_minimal[f] += 1

position = {}
for g, p in grammar.items():
    f = form(g)
    if p is not None:
        position[f] = min(position.get(f, 999), p)

print("\nper form, in curriculum order: form, position, twin pairs, minimal pairs, distinct passages")
for f in sorted(per_form_pairs, key=lambda f: position.get(f, 999)):
    print(f"  {f:28} {position.get(f, '-'):>4} {per_form_pairs[f]:>8} {per_form_minimal[f]:>8} {len(per_form_passages[f]):>8}")

forms_without = sorted({form(g) for g in grammar} - set(per_form_pairs) - STYLE, key=lambda f: position.get(f, 999))
print("\nforms with no twin at all:", forms_without)

random.seed(1)
text = dict(pack.execute("SELECT id, text FROM passages"))
print("\nsamples (minimal twins, short content keys):")
for f in ["nai", "ta", "tai", "passive", "causative", "kureru", "ageru", "morau", "tara", "te-iru", "te-shimau", "nakereba-naranai", "kamoshirenai", "ba"]:
    pool = [t for t in twins if t[3] == {f}]
    for key, a, b, diff, c in random.sample(pool, min(3, len(pool))):
        print(f"[{f}] {text[a]}  =  {english[a]}")
        print(f"      {text[b]}  =  {english[b]}")
