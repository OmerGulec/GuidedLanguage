# Easier first sentences, and the sentence under an answer: how it was done

The findings are in `docs/words.md`, Easier first sentences and The sentence under an answer. These scripts ran on 1 January 2027 on the library compiled that day, with the beginner of `docs/brainstorm/2026-12-31/beginner/` (its `common.py` and `quick.py`). Run them from `server/` as those are run:

```
PYTHONPATH=../docs/brainstorm/2026-12-31/beginner:. uv run python ../docs/brainstorm/2027-01-01/sentences/easier.py 500
```

They write to `data/beginner/`. After a change to the pages, delete `world.pickle` there.

| Script | What it does |
|---|---|
| `easier.py COUNT` | Follows the beginner until COUNT words with a page are met, and lists for each the sentence it is met in and the easiest others that suit a page |
| `gaps.py` | Lists, for the gap questions that wait past the last word with a page, sentences that hold the word in the form its answer has |
| `answers.py DAYS COUNT` | The sentence under an answer as chosen before and now, for a random sample of cards of somebody who brings 1,400 words, shuffled for a blind reader |

The readers' briefs were written for each round and are not kept: choose among a word's sentences (natural, the page's sense, right English, fewest unknowns), answer a gap blind among its choices, and say whether a sentence holds a word. `meets.py` of the beginner's folder made the figures before and after.
