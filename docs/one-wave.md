# One wave, one chat

The owner runs the translation as separate chats: each does one job, reports and ends, so that no chat wakes up with a long history to pay for again. This page is for such a chat. How a wave works, and the prompt for it, are in `translations.md` ("A run"); read that page too. Where the two differ, this one wins.

Open the chat on `F:\Projects`, on the PC the stick is in.

## Before starting

1. `status` and `get_usage`. A wave takes about 20 points of the 5-hour window and 3 of the week's. Start none if the window is above 65% or the week above 87%: report the figures and end. If usage can't be read, ask for the two figures and don't start without them.
2. If `data/translating/running.txt` exists, another chat has a job. Start nothing: report what it says and end. A job that broke off leaves the file behind; only the owner decides that it is dead.
3. Write `data/translating/running.txt`: the job, its batch numbers and the time.

## The job

Exactly one, the first that applies:

1. **2004 to 2023 not all kept:** review them, name any sexual scene, and `keep` 2001 to 2023 ("First thing to do" in `translations.md`). No new translations in this chat.
2. **A batch from 3022 on that `status` shows as begun and not kept:** finish it from the step it is at, and fill up to 20 batches with the next to translate.
3. **Otherwise:** the next 20 batches to translate from 3022 on, in number order. They are already sorted, easiest first, stories and scenes together.

The chats (1001 to 1996) wait. Texts in `left-out.txt` stay out. Don't build the pack or run `cut` unless the owner asks in this chat.

## Ending

1. Commit the kept batches, and `left-out.txt` if it changed. Don't push.
2. Delete `running.txt`.
3. Report in a few lines: batches kept, batches not kept and why, texts left out, errors found, both usage figures, and the next batch number.
4. End. No timer, no `CronCreate`, no second wave.

If a usage limit cuts the job short, leave the files as they are, delete `running.txt` if you can, and report. The next chat goes on from `status`.

## What to paste into a new chat

> Run one translation job as GuidedLanguage/docs/one-wave.md says, then report and stop. Set no timer.
