"""Takes what was left out into corrections.json, and keeps a wrong word's own meaning where a correction gives others: tidy.py EXTRA.json BATCH..."""

import json
import sys
from pathlib import Path

from places import LEAN

extra = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for name in sys.argv[2:]:
    p = LEAN / name / "corrections.json"
    c = json.loads(p.read_text(encoding="utf-8"))
    written = {}
    for f in sorted((LEAN / name).glob("written-*.json")):
        for m in json.loads(f.read_text(encoding="utf-8"))["words"]:
            written.setdefault(m["word"], []).append(m)
    for m in c["words"]:
        if m["word"] not in written:
            print(name, "no such word", m["word"])
            continue
        w = written[m["word"]]
        if len(w) > 1:
            print(name, "two of", m["word"])
        old = w[0].get("wrong_means", {})
        now = m.get("wrong", w[0]["wrong"])
        keep = {k: v for k, v in old.items() if k in now and k not in m.get("wrong_means", {})}
        if keep and "wrong_means" in m:
            m["wrong_means"] = {**keep, **m["wrong_means"]}
    have = {m["word"] for m in c["words"]}
    for w, why in extra.get(name, {}).items():
        c["words"] = [m for m in c["words"] if m["word"] != w] + [{"word": w, "left_out": why}]
    for w, ms in written.items():
        for m in ms:
            if "left_out" in m and w not in {x["word"] for x in c["words"]}:
                c["words"].append({"word": w, "left_out": m["left_out"]})
    p.write_text(
        '{"kanji": '
        + json.dumps(c.get("kanji", {}), ensure_ascii=False)
        + ', "words": [\n'
        + ",\n".join(json.dumps(m, ensure_ascii=False) for m in c["words"])
        + "\n]}\n",
        encoding="utf-8",
    )
