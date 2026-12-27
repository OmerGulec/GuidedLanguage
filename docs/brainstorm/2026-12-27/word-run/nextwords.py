"""The lines of the list for the words that would be cut next, into data/dev/next-words.md, and why
the others of the commonest wait; or for the words of a list: nextwords.py [LIST]"""

import collections
import sys
from pathlib import Path

from places import DEV

# isort: split
# What places.py has made importable.
import material as m


def why_it_waits(word: m.Word) -> str:
    if word.id in cut_before:
        return "cut before, left out"
    if not word.sentences:
        return "no sentence"
    return "nearly only in stories" if word.told >= m.NEARLY_ONLY else "not taught"


lib = m.library()
if sys.argv[1:]:
    words = m.asked_for(lib, Path(sys.argv[1]))
else:
    words = m.uncut(lib)
    paged = {page["id"] for path in (m.CONTENT / "words").glob("*.json") for page in m.parsed(path)}
    cut_before = {word["id"] for batch in m.batches("words.json") for word in batch["words"]}
    waiting = collections.defaultdict(list)
    for word in lib.common[: m.LISTED]:
        if word.id not in paged and word not in words:
            waiting[why_it_waits(word)].append(word.spelling)
    for why, spellings in waiting.items():
        print(why, len(spellings), "、".join(spellings))

m.write(DEV / "next-words.md", "\n".join(m.described(lib, words)))
print(len(words), "to cut;", "without a sentence:", [w.spelling for w in words if not w.sentences])
