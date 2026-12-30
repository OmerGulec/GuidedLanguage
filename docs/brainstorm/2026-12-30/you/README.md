# The progress on You, drawn

The pictures for the owner to judge, 30 December 2026. The proposal is `docs/you.md`; `review.md` is what a fresh reader found, and what became of it.

`python3 screens.py OUT` draws them: Python with WeasyPrint, pypdfium2 and Pillow, and no browser. WeasyPrint prints pages; its line breaks and spacing differ a little from a browser's. It leaves each screen as HTML too, and `index.html` with all of them, for a browser.

- `look.py`: the primitives of `docs/brainstorm/2026-12-28/today/parts.py`, with styles a page printer understands.
- `screens.py`: the screens. The graph is new and has its styles here.
- `days.json`: what the graph shows, day by day, of four simulated learners, one of whom is in no picture. Made by `measure.py`.
- `learners.py`, `measure.py`: the learners and the measuring, on the real pack. From `server/`: `uv run python ../docs/brainstorm/2026-12-30/you/measure.py`, about ten minutes and 5 GB.
