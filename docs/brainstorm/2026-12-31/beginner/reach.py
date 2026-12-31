"""What of the study lists the app can teach, and how late its order brings it: `reach.py`.

Writes the lists as items of the library to `lists.json`, which `halves.py` reads."""

import json
from collections import Counter

from common import OUT, world
from lists import items

from core.candidates import ranked

PLACES = (1000, 2000, 3000, 5000, 6500, 8000, 10000)


def main():
    w = world()
    ranking, grammar, pages = w.ranking, w.ranking.grammar, w.pages.by_word
    levels = items(ranking)
    (OUT / "lists.json").write_text(json.dumps(levels, ensure_ascii=False))

    never = [i for i in ranking.order if i in grammar and i not in ranking.teachable]
    print("grammar", Counter(g.kind for g in grammar.values()))
    print("never a step for want of a sentence:", [i for i in never if grammar[i].kind != "system"])

    common = ranked(ranking.frequency, grammar.keys())
    words = [i for i in common if i in ranking.teachable]
    place = {item: n for n, item in enumerate(words, 1)}
    paged = {item: n for n, item in enumerate((i for i in words if i in pages), 1)}
    print(len(words), "words can be taught,", len(paged), "of them with a page")
    for n in (*PLACES, 12000, 15000):
        print("  without a page in the first", n, ":", sum(i not in pages for i in words[:n]))

    for level, rows in levels.items():
        listed = [(word, item) for word, item, kind in rows if kind == "word"]
        print(level, len(rows), dict(Counter(kind for *_, kind in rows)))
        print("  with a page", sum(item in pages for _, item in listed), "of", len(listed))
        print("  cannot be taught:", [word for word, item in listed if item not in place])
        for name, order in (("by how common", place), ("pages first", paged)):
            share = [sum(order.get(i, 10**6) <= n for _, i in listed) / len(listed) for n in PLACES]
            print(" ", name, dict(zip(PLACES, (round(100 * s) for s in share), strict=True)))
        late = sorted((place[item], word) for word, item in listed if place.get(item, 0) > 3000)
        print("  past place 3,000:", len(late), "past 5,000:", sum(p > 5000 for p, _ in late))
        print("  ", "、".join(word for _, word in late[:60]))

    on_a_list = {item for rows in levels.values() for _, item, _ in rows}
    unlisted = [i for i in words[:3000] if i not in on_a_list]
    print("on no list, of the first 3,000:", len(unlisted))
    print("、".join(str(ranking.spellings[i] or pages[i].reading) for i in unlisted if i in pages))


main()
