"""Splits words.md of each batch in four parts, one for each written-N.json."""

import json
import re
import sys

from places import LEAN, PARTS

for name in sys.argv[1:]:
    chosen = json.loads((LEAN / name / "words.json").read_text(encoding="utf-8"))
    words = chosen["words"]
    text = (LEAN / name / "words.md").read_text(encoding="utf-8")
    head, body = text.split("\n# Words\n", 1)
    cards = {line[0]: line for line in head.splitlines() if re.match(r".: ", line)}
    blocks = ["## " + b.strip() for b in ("\n" + body.strip()).split("\n## ")[1:]]
    assert len(blocks) == len(words)
    size = -(-len(words) // 4)
    given = set()
    for n in range(4):
        part = words[n * size : (n + 1) * size]
        mine = [k for k in chosen["kanji"] if k not in given and any(k in w["word"] for w in part)]
        given |= set(mine)
        out = [
            "# Kanji to write a card for, and common words they are in",
            "",
            *(cards[k] for k in mine),
            "",
            "# Words",
            "",
            "\n\n".join(blocks[n * size : (n + 1) * size]),
        ]
        (PARTS / f"{name}-{n + 1}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
        (PARTS / f"{name}-{n + 1}.json").write_text(
            json.dumps({"kanji": mine, "words": [w["word"] for w in part], "from": n * size}),
            encoding="utf-8",
        )
    assert given == set(chosen["kanji"])
    print(name, size)
