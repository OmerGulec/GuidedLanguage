# The way in, drawn

The pictures for the owner to judge, 31 December 2026. The proposal is `docs/start.md`; `review.md` is what a fresh reader found, and what became of it.

- `screens.py`: the screens. `python3 screens.py OUT [NAME...]` draws them with WeasyPrint, pypdfium2 and Pillow, and no browser, from the primitives of `../../2026-12-30/you/look.py`. Line breaks and spacing differ a little from a browser's.
- `match.py`: what becomes of a pasted list, on the real dictionary. From `server/`, with the library in `data/packs/ja/`: `PYTHONPATH=. uv run python ../docs/brainstorm/2026-12-31/start/match.py WORDS LIST...`, where WORDS is a pickle of the pack's words, None, how common each is, and None (`load.py` makes it, about 75 seconds).
- `found.json`: what it said of the three lists, as the drawings show it.
- `beginner.txt`: the 100 starter words of `../beginner/starters.tsv` in kana, with two names, a sentence and はし.

The other two lists are the study lists that `../beginner/README.md` names. They are not here, for the reason given there. The first day (Today, the first question, lesson and word) is what the server answered for a new account that marked the 101 words, on the library of 27 December.
