# A thousand words, from the list to the app

What `docs/words.md` (**Making the content ahead of time**) says of a batch, for five batches at once, as words 2,001 to 5,000 were made on 27 December 2026. The scripts in `../../2026-12-26/lean/` do the work (`material.py`, `build.py`, `readings.py`); these cut it up for agents who work side by side, hide known faulty questions among the new, and put the answers back.

Needed: the app's pack in `data/packs/ja/`, JMdict in `data/sources/`, and `uv sync`. Run from `server/`, with `PYTHONUTF8=1` on Windows, as `uv run python ../docs/brainstorm/2026-12-27/word-run/NAME.py`. What only the run needs goes to `data/dev/`, which git doesn't keep. Everything that reads one batch only (`build.py` without `keep`, `draw.py`) can run for the five side by side.

An agent is told: "The repository is at PATH. Follow docs/brainstorm/2026-12-27/word-run/TASK.md in it." and then the names the task asks for. Start those of one kind together, since they share the start of what they read. On Windows without bash, as on the stick, tell them besides to use Read and Grep, to give every path in full, and to run Python as `F:\Tools\uv\uv.exe run --no-sync python`.

1. **The words.** Raise `LISTED` in `material.py`, then `material.py list` and `nextwords.py`, which writes the words without a page and says why others wait. One agent follows `slippery.md`; append what it names to `slippery.tsv`.
   For the words of a study list instead of the commonest, write a file of ids, one a line with the word after a tab, as `n5-to-n3.tsv` and `n2.tsv` here. Leave `LISTED` as it is, and give the file last to `nextwords.py` and to `material.py cut`.
2. **The batches.** `material.py cut words-NN 194` for each of five, then `split.py words-NN...`: four parts of 49 words each. Bring the lessons in `writer.md` up to date with what the judges and checkers sent back last.
3. **Writing.** Ten agents follow `writer.md`, two parts each, and run `part.py` on them until it names no fault. Read a part or two, decide what they ask, and run `build.py words-NN` for each batch.
4. **Checking,** 17 agents side by side. `plant.py 1 words-NN...` and `readask.py 1 2 words-NN...` write the files, then:
   - five follow `checker.md`, a batch each;
   - ten follow `judge.md`, two a batch: `words-NN-r1-a` and `words-NN-r1-b`;
   - two follow `readings.md`: `readings-r1-1` and `readings-r1-2`.
5. **Back to the batches.** `unplant.py 1 words-NN...` and `readback.py 1 2` say how many of the hidden ones were found. `tidy.py EXTRA.json words-NN...` takes over what was left out; EXTRA.json is `{}`, or `{"words-NN": {"WORD": "why"}}`. Then `build.py` again, and `build.py mend words-NN...`.
6. **Mending.** Write `corrections-2.json` in each batch, by hand or by an agent (`brief.md`, Mending), and new wrong readings with it; name the words with new readings in `data/dev/judging/only.json` (`[["words-NN", "WORD"]]`). `build.py` puts the questions again, `combine.py 2 8 words-NN...` puts those of all batches in one file, `readask.py 2 1 words-NN...` the readings. One agent follows `blind.md` (`all-r2-blind`), two `judge.md` (`all-r2-a`, `all-r2-b`), one `readings.md` (`readings-r2-1`). Then `uncombine.py 2`, `readback.py 2 1` and `build.py`; and so on until nothing is left, or the word has no question. `variants.py` puts several sets of wrong readings for one stubborn word at once.
7. **The last look.** `mid.py words-NN...` names what a script can still find. `draw.py SEED words-NN...` prints twenty finished questions a batch: read them all.
8. **Keeping.** `build.py words-NN keep` for each, the files of the readings to `lean/readings/` under the next numbers, the checks, `docs/words.md` and `docs/status.md`. `twenty.py "words 4,001 to 5,000" words-NN...` draws twenty questions for the owner.
