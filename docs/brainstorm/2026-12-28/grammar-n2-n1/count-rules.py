"""How often drafted grammar rules are met, by kind of text, with a few hits of each. Run from server/, with
PYTHONPATH=. : count-rules.py RULES.tsv [ID ...]. Under a minute. The drafts stand beside the rules in use, so a hit is
what the build would find."""

import random
import sqlite3
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, parse_rule, read_rules
from store.paths import GRAMMAR_RULES, PACK

KINDS = {"rpc": "chat", "mpc": "chat", "vn": "novel", "scp": "scp", "bsd": "work", "manga": "work", "tatoeba": "tatoeba"}
SHOWN = 6

lines = [line.rstrip("\n") for line in Path(sys.argv[1]).open(encoding="utf-8")]
drafts = [parse_rule(*(line.split("\t") + [""])[:2]) for line in lines if line and not line.startswith("#")]
wanted = set(sys.argv[2:]) or {use for rule in drafts for use in rule.uses}
grammar = Grammar(read_rules(GRAMMAR_RULES) + drafts)
analyser: Analyser | None = None


def count(rows):
    global analyser
    analyser = analyser or Analyser()
    hits, seen = Counter(), defaultdict(list)
    for source, text in rows:
        found = {}
        for form in grammar.find(analyser.tokens(text)):
            for use in wanted.intersection(form.uses):
                found.setdefault(use, form)
        for use, form in found.items():
            hits[use, KINDS[source]] += 1
            if source != "tatoeba":
                around = text[max(0, form.start - 14) : form.start], text[form.start : form.end], text[form.end :][:12]
                seen[use].append("{}【{}】{}".format(*around))
    return hits, {use: random.sample(found, min(SHOWN, len(found))) for use, found in seen.items()}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pack = sqlite3.connect(f"file:{PACK}?mode=ro", uri=True)
    rows = pack.execute("SELECT source, text FROM passages").fetchall()
    sizes = Counter(KINDS[source] for source, _ in rows)
    hits, examples = Counter(), defaultdict(list)
    with Pool(4) as pool:
        for some, seen in pool.imap_unordered(count, [rows[n::64] for n in range(64)]):
            hits += some
            for use, texts in seen.items():
                examples[use] += texts
    for use in sorted(wanted):
        rates = {kind: 10_000 * hits[use, kind] / size for kind, size in sizes.items()}
        mean = sum(rate for kind, rate in rates.items() if kind != "tatoeba") / (len(rates) - 1)
        print(f"{use}  {mean:.1f} in 10,000  " + "  ".join(f"{kind} {rate:.1f}" for kind, rate in rates.items()))
        for text in random.sample(examples[use], min(SHOWN, len(examples[use]))):
            print("   ", text)
