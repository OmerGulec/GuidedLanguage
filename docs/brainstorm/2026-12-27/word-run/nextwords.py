"""The lines of the list for the words that would be cut next, into data/dev/next-words.md, and why the others wait."""

import collections
import json

from places import DEV, LEAN

# isort: split
# What places.py has made importable.
import material as m

lib = m.library()
earlier = m.batches("words.json")
pages = [json.loads(p.read_text(encoding="utf-8")) for p in (m.CONTENT / "words").glob("*.json")]
paged = {p["id"] for b in pages for p in b}
taken = paged | ({w["id"] for b in earlier for w in b["words"]} - m.refiled(lib))
lines = (LEAN / "common.md").read_text(encoding="utf-8").splitlines()
out = []
why = collections.defaultdict(list)
for w, line in zip(lib.common[: m.LISTED], lines, strict=True):
    if w.id in taken:
        if w.id not in paged:
            why["cut before, left out"].append(w.spelling)
    elif not w.sentences:
        why["no sentence"].append(w.spelling)
    elif w.told >= m.NEARLY_ONLY:
        why["nearly only in stories"].append(w.spelling)
    elif w.spelling in m.NOT_TAUGHT:
        why["not taught"].append(w.spelling)
    else:
        out.append(line)
(DEV / "next-words.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(paged), "have a page;", len(out), "to cut")
for k, v in why.items():
    print(k, len(v), "、".join(v))
