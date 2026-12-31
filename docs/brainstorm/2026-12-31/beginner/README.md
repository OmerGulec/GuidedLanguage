# From kana to N2: how it was measured

The findings and the plan are in `docs/beginner.md`. These scripts made the figures, on 31 December 2026, on the library compiled from a82c021.

**To run one,** from `server/`, with the library in `data/packs/ja/` and about 3 GB free for each:

```
PYTHONPATH=../docs/brainstorm/2026-12-31/beginner:. uv run python ../docs/brainstorm/2026-12-31/beginner/reach.py
```

They keep what they make in `data/beginner/`, which is not in the repository. After a new library, delete `world.pickle` there.

| Script | What it answers |
|---|---|
| `reach.py` | What of the study lists can be taught, and how late it comes. Run it first: the next ones read its `lists.json` |
| `years.py NAME DAYS [beginner\|returning] [now\|before]` | The person for years, or one who brings 1,400 words, by the plan as it is or as it was before its four changes of 31 December. Half a year takes 5 minutes, two years 25. The first tables of `docs/beginner.md` were made with the scripts of 97b9eac |
| `halves.py NAME` | That run, half year by half year |
| `fortnight.py DAYS` | The first days one by one: lessons, words, cards, minutes |
| `meets.py DAYS` | Whether the sentence a new word comes in can be read, and its gap question |
| `lessons.py DAYS` | When each band of grammar comes, and whether its question can be read |
| `reads.py DAYS` | What Reading gives on each day |
| `cut_up.py` | How often the words that can't be taught stand in the library |
| `sample.py` | Which words of the official N2 sample have a page |
| `same.py DAYS` | That the quick simulator, `quick.py`, gives the app's own events |

`common.py` is the person: `starters.tsv` has the 100 words they know.

**The first two weeks on the app itself.** `serve.py PORT DAY...` serves an account for the morning of each day. `first_days.mjs PORT DAY` goes through that day and prints every screen, question and line read, with what in it was never met. It needs the simulated page (`page.mjs`, `walk.mjs`), which is in the project's folder and not here; put it beside them.

**The study lists** are not in the repository, since whether they may be published is unclear. `lists.py` says how to lay them out. Used here: tanos.co.uk for N4, N3 and N2, and for N5 those of nihongomaster.com and Wikibooks together: 664, 559, 1,640 and 1,713 words once a word on two lists is counted for the easier.
