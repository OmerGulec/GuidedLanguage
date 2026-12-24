# Translating the chats

How the chats get their English: agents translate them ahead of time on the owner's plan, a second agent checks each batch, and a script holds every line to its Japanese. Whoever runs it starts here.

What the owner asked for (24 December 2026): Opus 5.6 at medium effort translates, "then a different subagent reviews the work and we translate the entire thing", and the finished ones are gone through as well. "main thing is.. making sure we partition the work sensibly so to not waste tokens", "ensure that the translations are good", "make sure the usernames are not translated/romajized".

## What there is

- 14,541 chats: 13,581 between two strangers (RealPersonaChat) and 960 among three people. 1,488 have English, in `content/ja/translations/chats/001.tsv` to `100.tsv`.
- 13,053 are left: 9.6 million characters, 434,607 lines, cut into batches of about 10,000 characters, numbered from 1001, in `data/translating/`. A chat whose words are among the library's commonest comes first, so wherever a run stops, the chats a learner can read soonest are done.
- The 110 batches left over from the first run (101 to 210, on the owner's PC) are in these too. Don't use the old ones.
- `content/ja/translations/instructions.md` is what a translator follows and `check.md` what a reviewer follows.

## A run

Start a new chat on the `Projects` folder: the agents `chat-translator` and `chat-reviewer` load only when a chat starts, and a long chat pays for its whole length at every step. Their files are in `.claude/agents/` here, with a copy in `Projects/.claude/agents/`, which is the one read. The commands run from `server/`, as `uv run python -m pipeline.translating COMMAND` (on the stick `F:\Tools\uv\uv.exe run --offline ...`, with `$env:PYTHONUTF8 = '1'`).

1. `status` shows the batches at each step and the next of each. Read `get_usage` (the session tools) too.
2. Start one translator, and once it has begun the rest of a wave of about 20 side by side, so that they share its cache. One batch to an agent, no effort or model set (the agent's file has them), and this for a prompt:
   > Instructions: F:\Projects\GuidedLanguage\content\ja\translations\instructions.md
   > Input: F:\Projects\GuidedLanguage\data\translating\1001.txt
   > Output: F:\Projects\GuidedLanguage\data\translating\1001.tsv
3. When the wave is in, `check 1001 1002 ...`. It wants one line per message, each beside its own speaker, and every username as written. A batch that is not fine is deleted and translated again by a new agent. "Left in Japanese" can also be a word that has to stay (a pun, a kaomoji); look before throwing a batch away, and mend a single line by hand.
4. Start the reviewers, three batches to an agent:
   > Instructions they followed: F:\Projects\GuidedLanguage\content\ja\translations\instructions.md
   > How to check: F:\Projects\GuidedLanguage\content\ja\translations\check.md
   > Check: F:\Projects\GuidedLanguage\data\translating\1001.beside.txt, and 1002.beside.txt and 1003.beside.txt beside it
   > Findings, one file for each: 1001.findings.tsv, 1002.findings.tsv and 1003.findings.tsv in the same folder
5. `keep 1001 1002 ...` applies the corrections, refuses one that spoils a username, and writes the batch into the repository. Commit each wave.
6. Read `get_usage` between waves. Start none that would take the 5-hour limit past 90%, or the week's past what the owner said.

The finished batches are gone through the same way from step 4: `finished 001 002 003`, a reviewer, `keep 001 002 003`.

End the turn while agents work, and say little: every step of the chat that runs this reads all of it again.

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
- So a batch, reviewed, is about 1% of a 5-hour window. Nearly half of it is the English itself, which no way of cutting the work saves. Bigger batches or more files to an agent save next to nothing and make slips likelier.
