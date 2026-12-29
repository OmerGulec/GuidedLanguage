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
2. **Otherwise:** the next 20 batches `status` shows to translate, in number order: steps 1 and 2 of the prompt, then stop. A wave is fiction or chats, never both. Leave the batches for the next chat to review.
3. **If it shows none,** as since 29 December 2026, when the chosen texts were done: report that and end. More needs a new cut, which the owner asks for: `cut vn scp` for stories and scenes, `cut rpc mpc` for chats.

A batch `status` shows to check or to keep is finished from that step first.
Texts in `left-out.txt` stay out. Don't build the pack, or run any other `cut`, unless the owner asks in this chat.

## Ending

1. Commit the kept batches after a review, and `left-out.txt` if it changed. Don't push.
2. Delete `running.txt`.
3. Report in a few lines: batches kept, batches not kept and why, texts left out, errors found, both usage figures, and the next batch number.
4. End. No timer, no `CronCreate`, no second wave.

If a usage limit cuts the job short, leave the files as they are, delete `running.txt` if you can, and report. The next chat goes on from `status`.

## The message that ran the chosen texts

**Done on 29 December 2026,** all 68 batches in one chat, with 95% in place of the 90% in point 5, by the owner's word: 59 points of a Team plan's window and 10 of the week. Kept as the pattern for the next run, wave after wave in one chat: for that, put the cut the owner wants in point 3, the numbers it gives in points 3 and 4, and take out what speaks of the chosen texts. By the figures in `translations.md` a 5-hour window holds about 97 batches up to 90% on a Team plan (0.92 of a point each) and 76 on Pro (1.17). The app shows new English only from a pack built after it. Don't start a run while a build is running, since it pulls.

> Translate the chosen texts of GuidedLanguage, wave after wave in this chat, until they are done or a limit below is near.
>
> 1. In F:\Projects\GuidedLanguage run `git -c user.name=Claude -c user.email=noreply@anthropic.com pull --rebase`; the stick has no commit name of its own, and without one a pull stops halfway. Read docs/translations.md (The chosen texts, A run, Wave after wave in one chat) and docs/one-wave.md. Where they differ from this message, this message wins.
> 2. Check `status`, `get_usage` and `git status`. If data/translating/running.txt exists, stop and tell me what it says. If `git status` shows an unfinished words-NN folder, the N2 words are being written: stop and tell me. Otherwise write running.txt. If `status` shows batches to check, review or keep, finish those first.
> 3. From server/, run `pipeline.translating cut chosen`, once. Expect about 525 texts in batches 6001 to 6068, the first 30 fiction. If it names texts that are not in the sources here, go on without them. If `status` already shows batches from 6001, don't cut again: go on from the first one not begun. Run no other cut.
> 4. First the 30 fiction batches, in two waves of 15, with fiction.md. Then the chats, 19 batches a wave, with instructions.md. Never mix the two in a wave. Each wave is translated, reviewed by agents other than its translators, kept and committed before the next one starts. Sexual texts are left out as the docs say; every story here was read to its end before it was chosen, so expect hardly any.
> 5. Before each wave read `get_usage`. Start only a wave that is sure to end under 90% of the 5-hour window and under 90% of the week, and make it smaller if that helps. When none fits, stop. Set no timer.
> 6. At the end bring docs/translations.md, docs/one-wave.md and docs/status.md up to date, commit, pull again as in 1, push main, and delete running.txt. Don't build the pack.
> 7. Report in a few lines: the last batch kept and the next one, texts left out by name, errors and minor faults corrected, and both usage figures.

## What to paste into a new chat for one job

> Run one translation job as GuidedLanguage/docs/one-wave.md says, then report and stop. Set no timer.
