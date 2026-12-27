# One wave, one chat

The owner runs the translation as separate chats: each does one job, reports and ends, so that no chat wakes up with a long history to pay for again. This page is for such a chat. How a wave works, and the prompt for it, are in `translations.md` ("A run"); read that page too. Where the two differ, this one wins.

Open the chat on `F:\Projects`, on the PC the stick is in.

## Before starting

1. `status` and `get_usage`. The limits are 90% of the 5-hour window and 90% of the week: start a job only if its expected cost ends safely under both. Translating 20 batches has taken 15 to 22 points of the window and 2 of the week's, reviewing them about 8 and 1 (the latest figures are in `translations.md`). If it doesn't fit, report the figures and end. If usage can't be read, ask for the two figures and don't start without them.
2. If `data/translating/running.txt` exists, another chat has a job. Start nothing: report what it says and end. A job that broke off leaves the file behind; only the owner decides that it is dead.
3. Write `data/translating/running.txt`: the job, its batch numbers and the time.

## The job

Exactly one, the first that applies. The owner wants the review done in a chat of its own, never in the one that translated, so a job is either a review or a translation.

1. **`status` shows batches to review:** review them, up to 20, and keep them: steps 3 and 4 of the prompt in `translations.md`, no new translations. The chat starts the reviewers itself, one for three batches. Use the prompt's own words about sexual texts and widen them no further.
2. **Otherwise:** the next 20 batches of stories and scenes to translate, from 3235 on, in number order: steps 1 and 2 of the prompt, then stop. Leave the batches for the next chat to review. They are already sorted, easiest first.

A batch `status` shows to check or to keep is finished from that step first.
Stories come before chats (the owner, 27 December 2026): the chats, from 5067 on, wait until the stories are done or the owner asks for them. `status` goes on naming 3201, all of which is left out: pass over it. Texts in `left-out.txt` stay out. Don't build the pack, or run any other `cut`, unless the owner asks in this chat.

## Ending

1. Commit the kept batches after a review, and `left-out.txt` if it changed. Don't push.
2. Delete `running.txt`.
3. Report in a few lines: batches kept, batches not kept and why, texts left out, errors found, both usage figures, and the next batch number.
4. End. No timer, no `CronCreate`, no second wave.

If a usage limit cuts the job short, leave the files as they are, delete `running.txt` if you can, and report. The next chat goes on from `status`.

## What to paste into a new chat

> Run one translation job as GuidedLanguage/docs/one-wave.md says, then report and stop. Set no timer.
