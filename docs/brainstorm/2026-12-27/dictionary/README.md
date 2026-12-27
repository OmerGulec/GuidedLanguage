# The Dictionary, drawn

The components have been built on since (`docs/dictionary.md`, As built), so these scripts run at the commit of the drawing, 864a748.

The pictures the owner judged on 27 December 2026 are made here from the app's components and made-up answers, since Playwright's browser cannot be downloaded on the machine they were drawn on. The spec is `docs/dictionary.md`; `review.md` is what two fresh reviewers found in the first drawing, and what became of it.

`ln -s ../../../../web/node_modules node_modules`, then `./draw.sh ../../../../server/tests/fixtures/pack.sqlite OUT`, with WeasyPrint, Pillow, poppler and Noto Serif CJK installed.

- `answers.py`: the answers, shaped as the server could give them. The words, lessons and sentences are the project's own. The learner is made up: 1,415 words and 29 grammar points, as the owner has, with a history of about that kind (238 known, 1,100 fading, 77 missed; the owner's on 26 December were 231, 1,072 and 112). Its 13 plainer grammar names are the proposal in the spec, not what the lessons say now.
- `render.mjs`, `Screen.svelte`: the components to HTML. `draw.py`: HTML to PNG, `pictures.json` says which go together.
