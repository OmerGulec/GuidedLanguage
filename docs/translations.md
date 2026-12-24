# Translating the texts

How texts get their English: agents translate them ahead of time on the owner's plan, a second agent checks each batch, and a script holds every line to its Japanese. Whoever runs it starts here.

What the owner asked for (24 December 2026): Opus 5.6 at medium effort translates, "then a different subagent reviews the work and we translate the entire thing", and the finished ones are gone through as well. "main thing is.. making sure we partition the work sensibly so to not waste tokens", "ensure that the translations are good", "make sure the usernames are not translated/romajized".

Later the same day the owner narrowed it. Only texts with English are offered now (009), the 1,488 translated chats are the easiest and last a beginner about half a year, and the rest of the chats wait: "lets not touch youtube captions for now. then we can sort by difficulty and translate visual novels / scp." Names in fiction: "everything is left in japanese". The run stops itself: near 85% of a 5-hour window it waits for the reset, and at 90% of the week it stops for good.

## What there is

- **SCP Foundation Japan's stories** (batches from 3001): what is being translated, easiest first. Fetched a page at a time by `pipeline.stories`; stories fetched after a cut need the pack built again (their difficulty is read from it) and another `cut scp`.
- **The visual novels are on hold (batches from 2001), for the owner to decide.** 23 batches were translated on 24 December and the English is good, but 28 of their 141 scenes turned out to be sexual, after the scenes marked adult and those with sexual words had been taken out, and many with characters at school or written as children. The 28 are in `content/ja/texts/left-out.txt`. The English of the other 113 is in `data/translating/` (2001 to 2003 reviewed, 2004 to 2023 checked by the script only) and in no pack. If the owner wants them: review 2004 to 2023, asking the reviewer to name any scene that is sexual too, then `keep`.
- **Chats:** 14,541, of which 1,488 have English, in `content/ja/translations/chats/001.tsv` to `100.tsv`. The other 13,053 wait in batches 1001 to 1996 (9.6 million characters). 1001 is translated and not reviewed.
- Talk at work and the manga came with English by human translators (`docs/sources.md`) and need nothing.
- For chats, `content/ja/translations/instructions.md` is what a translator follows; for stories and scenes, `fiction.md` beside it. `check.md` is what a reviewer follows.

## A run

Start a new chat on the `Projects` folder: the agents `chat-translator` and `chat-reviewer` load only when a chat starts, and a long chat pays for its whole length at every step. Their files are in `.claude/agents/` here, with a copy in `Projects/.claude/agents/`, which is the one read. The commands run from `server/`, as `uv run python -m pipeline.translating COMMAND` (on the stick `F:\Tools\uv\uv.exe run --offline ...`, with `$env:PYTHONUTF8 = '1'`).

1. `status` shows the batches at each step and the next of each. Read `get_usage` (the session tools) too.
2. Start a wave of about 20 translators side by side. One batch to an agent, no effort or model set (the agent's file has them), and this for a prompt:
   > Instructions: F:\Projects\GuidedLanguage\content\ja\translations\instructions.md (or fiction.md)
   > Input: F:\Projects\GuidedLanguage\data\translating\1001.txt
   > Output: F:\Projects\GuidedLanguage\data\translating\1001.tsv
3. When the wave is in, `check 1001 1002 ...`. It wants one line per message, each beside its own speaker, and every username as written. A batch that is not fine is deleted and translated again by a new agent. "Left in Japanese" can also be a word that has to stay (a pun, a kaomoji); look before throwing a batch away, and mend a single line by hand. A translator leaves out a text it finds sexual and says so: give its name to `unfit`, which leaves it out of the library for good.
4. Start the reviewers, three batches to an agent:
   > Instructions they followed: F:\Projects\GuidedLanguage\content\ja\translations\instructions.md
   > How to check: F:\Projects\GuidedLanguage\content\ja\translations\check.md
   > Check: F:\Projects\GuidedLanguage\data\translating\1001.beside.txt, and 1002.beside.txt and 1003.beside.txt beside it
   > Findings, one file for each: 1001.findings.tsv, 1002.findings.tsv and 1003.findings.tsv in the same folder
5. `keep 1001 1002 ...` applies the corrections, refuses one that spoils a username, and writes the batch into the repository. Commit each wave.
6. Read `get_usage` between waves. Start none that would take the 5-hour limit past 90%, or the week's past what the owner said.

The finished batches are gone through the same way from step 4: `finished 001 002 003`, a reviewer, `keep 001 002 003`.

Every step of the chat that runs this reads all of it again, and each agent that ends adds to it: a wave of 20 adds about 45,000 tokens. So a long chat gives a wave to one general-purpose agent, which starts the translators and reviewers itself, and reads only its report.

## What the test showed

24 December 2026, Opus 5.6. The same 11 chats (547 lines, 9,636 characters) were translated by three agents and compared by a fourth that didn't know whose was whose; two more files (1,116 lines) at each effort were reviewed separately.

| | errors | minor |
|---|---|---|
| Medium, one file to an agent | 0 | 3 |
| Low, one file | 1 | 5 |
| Medium, the third of three files | 1 | 8 |
| Two more files, medium | 1 | 7 |
| Two more files, low | 2 | 4 |

- Medium and low cost the same: neither stops to think here, and both write about 11,400 tokens a batch.
- The third file of a low-effort agent slipped by one line for most of a chat. The usernames and the line count gave it away. Two strangers have no usernames, so a translator now writes the speaker on each line, which the script checks and drops.
- No username was changed in any version.
- Three finished batches (017, 052, 088; 2,124 lines) had 2 errors and 6 minor faults, so the first run's work is as good as the new.

## What it costs

In tokens weighted by price (output 5, new input 1, written to the cache 1.25, read from it 0.1). The usage meter moved 1% of the 5-hour limit for every 165,000 or so, on the Pro plan, twice over.

- A general-purpose agent brings about 48,000 tokens of its own before it reads a line. Translating a batch with one came to 138,000 to 170,000, and reviewing one to about 76,000.
- The two agents made for this carry two tools, so they should need about 110,000 and 54,000. That is an estimate: they could not be tried in the chat that made them. Measure the first wave.
- Measured on 24 December with the two agents: a wave of 20 batches of scenes, one review of three and the running of it took 15 points of a 5-hour window and 2 of the week's, so near 0.65 a batch before its review.
- So a batch, reviewed, is about 1% of a 5-hour window. Nearly half of it is the English itself, which no way of cutting the work saves. Bigger batches or more files to an agent save next to nothing and make slips likelier.
