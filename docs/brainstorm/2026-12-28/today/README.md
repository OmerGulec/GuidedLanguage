# Today and adding a word, drawn

The pictures for the owner to judge, 28 December 2026. The proposal is `docs/today.md`; `review.md` is what a fresh reader found in the first drawing, and what became of it.

`python3 screens.py OUT CHROMIUM` draws them, with nothing of the project installed: Python with Pillow, Node 22, Noto Serif CJK, and any Chromium. On a machine that can't download a browser, the npm package `@sparticuz/chromium` holds one.

- `parts.py`: the app's primitives as HTML. Their styles are read from `web/src/ui`, so the pictures look as the app does; their markup is copied by hand, so a press does nothing. The two that are new, Steps with its two links and Cards, have their styles here.
- `screens.py`: the screens. Words, meanings, pitch and what is said of a wrong pick are from the project's word pages, and of the added words from the dictionary. The learner, their answers and every amount are made up, of about the size the owner's were on 26 December. The sentence about the cave is ours.
- `shot.mjs`: a page to a picture, in the browser. `pictures.json`: which screens go together.
