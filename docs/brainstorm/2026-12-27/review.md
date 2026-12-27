# Review of "lessons before reviews"

27 December 2026, at fb62869. Three fresh reviewers (a breaker, a simulator run, an outsider who saw only the problem), their findings then checked by the session that ran them. Nothing in the repository was changed. Marks: **[code]** read in the code, **[run]** measured, **[judgement]** neither.

The learner behind the numbers is a stand-in, not the owner: 1,410 of the 2,200 commonest words with a made-up answer history fitted to the totals in `docs/status.md` (1,755 word cards, half under 70% recall, 2,781 due against 2,622 on the real account, 1.2% of sentences known against 1.3%), the 18 imported grammar points and the 25 ticks. The simulator knows nothing of lessons: it can show load and order, never whether a lesson teaches.

## What holds up

- Lessons first. The outsider got there alone: lessons ahead of word reviews, three a day, the imported points first. In today's app 23 to 27 of the 29 credited points never show their lesson in 84 days; with A all have by day 10. [run]
- Problem 1, 2, 4: right. Problem 3: right for the 18 imported points. A point ticked and never imported (11) is re-taught after one failed review; one both ticked and imported (14) is not, since its imported card overrides the tick. [code: state.py, `advance`, the `marked` line; run]
- Problem 5: right that the card asks for the whole sentence against 004, which grades by the key point. Not right that a ticked item is unmarked from the start: its first review here is marked. [code: study.py `_card_step`]

## What has to change in the plan

**A. Lessons first: keep, with six corrections**
1. It is 29 points, not about 50: 18 imported, 25 ticked, 14 of them both. Never ticked: ます, て "and", が "object", the い-adjective forms. At three a day, ten days. [code]
2. The trigger is "its lesson was never shown here", not "before its first review here". The commonest grammar comes first today (positions 1 to 30 on day 1, て 12th), so those cards may already have been answered, and A as written would skip them. [run]
3. **The card must restart as just taught.** Otherwise a pass minutes after the lesson counts as recall after two years: a point passed three times in autumn 2024 comes back after 702 days, one passed six times to January 2025 after 1,478. A miss last time gives 31 days. [run with the project's scheduler, check1.py] Restarted, no credited point was more than 90 days out at day 28 (10 of 26 without), for about 9 more reviews a day then and 2 later. The history stays in the events; "the history from the import is kept" can't mean the schedule.
   The same happens now without the plan: one Pass can put an imported point away for years. That, not the order, is why grammar would vanish.
4. て "and" builds on the page for how て is formed, which is neither imported nor ticked. It is the only one of the 29 with such a gap. Missing foundations come first. [code; run]
5. One allowance for lessons. Three credited lessons on top of two new grammar points is five a day, and a lesson is about 770 English words and 520 Japanese characters (median of the 29 and the て page), so four or five minutes, not two. Three a day in all, credited ones first. This also stops New from teaching what builds on a point whose lesson still waits (about 80 points build directly on credited ones, which count as known). [count; the minutes are an estimate]
6. It needs a record of its own: a second introduction of an item is dropped today, re-teaching has no daily limit and says "You missed this one several times", and forms of verbs and adjectives have no card, so no first review. [code]
   A contradicts 014 (a tick marks known, an unticked item is taught) for the 25 ticks: the owner's to change.

**B. Any step, any time: right but not the cure.** 005 and v1 already say it, so it needs no decision. But the learner "does as told", and Continue still starts with 200 reviews. At 30 minutes a day New first opens on day 16 today and on day 19 with A. For someone with 30 minutes the pile has to go first in any case (Pace, below). [run]

**C. Fair grammar cards: do half of it.** Change the pass rule to the key point, as 004 says. Leave the form unmarked in the question once the card has graduated, also 004: marking it always tells the learner where to look, and hides guessing. Mark it on the back, which today never shows which part was asked about. [code: CardFace.svelte, wording.ts]
   The outsider would go further: the learner picks between full meanings, the wrong ones being what the sentence means when the form is misread, and the app marks it, as word cards do. About 1,400 questions to write ahead. No proof that it teaches better; it is the only proposal that does not rest on self-marking. Later, and the owner's call.

**D. Grammar first: drop it.** It already is, since reviews go by how common an item is: of the first 30 cards on day 1, 20 are grammar. The plan with and without D gave the same results. Putting に and で side by side would work only on days both are due. [run]

## Where the reviewers disagreed

**How many reviews.** The outsider: 60 words a day and no new words for two weeks. The run: at 60 the backlog never clears (about 1,000 cards still due at day 84, 228 words under half recall against 175 at the start). At 200 it clears in about two and a half weeks, but a 30-minute learner sees nothing new until then. 100 is between. "Known" is sentences the app counts as fully known.

| 30 minutes a day | New first opens | Known, day 28 | Known, day 84 | Still due, day 84 | Old words under half recall, day 84 |
|---|---|---|---|---|---|
| Today, 200 | day 16 | 10.5% | 32.6% | 8 | 0 |
| A, 200 | day 19 | 8.9% | 32.2% | 9 | 0 |
| Today, at most 100 | day 1 | 18.0% | 35.2% | 642 | 142 |
| A with the restart, at most 100 | day 1 | 17.6% | 35.0% | 691 | 144 |
| A, 100 words, no new words for 14 days | day 1 (grammar) | 16.0% | 34.6% | 167 | 53 |
| A, 60 words, no new words for 14 days | day 1 (grammar) | 15.0% | 32.3% | 1,022 | 228 |

A second seed agrees for today at 200 (9.8%, 32.7%) and at 100 (17.5%, 35.3%). A lesson was counted as two minutes here, and the two rows with 14 days had no restart: Pace, below, runs it again like with like and **replaces the advice of 100 that this table led to**. For a beginner today and the plan are the same.

**A hard gate** (never a sentence with grammar not taught here), the outsider's first change. As a block it fails: in the stand-in's first day 13 of the 25 credited uses have no certain sentence whose rest the app counts as known (て: 27 certain sentences, none). As a preference it is already there. What helps: when none fits, use the lesson's own examples, which the learner has just read about. It would not have caught 今日はいつもと違って見えるね either, since the app counted every part of it as known. [run; judgement]

## Pace: does the pile ever clear?

Run later the same night, after the owner read that at 100 a day the queue still stands after 12 weeks: "wtf". The plan as revised above (credited lessons first, their cards restarted, three lessons a day in all, no reordering), a lesson at four and a half minutes, the same stand-in. "Clears" is the first day that ends with ten cards or fewer left to ask. "Hold" is the idea tested: no new words on a day that begins with more cards to ask than the day's limit; lessons, new grammar and reading go on. Two seeds where two figures stand.

**Finishes everything**

| Limit | New words | Clears | First new word | New words by day 84 | Known, day 28 / 84 | Due, day 84 | Old words under half recall, day 84 | Minutes a day, week 1 / 4 |
|---|---|---|---|---|---|---|---|---|
| **200** | **as today** | **day 17, 18** | **day 1** | **689** | **14.4% / 35.0%** | **0** | **0** | **76 / 60** |
| 200 | hold | day 15, 13 | day 15, 14 | 560 | 12.3% / 33.2% | 0 | 0 | 71 / 56 |
| 200 | none for 14 days | day 15 | day 15 | 560 | 12.3% / 33.2% | 0 | 0 | 71 / 56 |
| 150 | as today | day 44, 36 | day 1 | 689 | 14.2% / 35.0% | 0 | 0 | 68 / 63 |
| 150 | hold | day 24, 22 | day 24, 22 | 488 | 9.8% / 32.3% | 0 | 0 | 62 / 54 |
| 150 | none for 14 days | day 28 | day 15 | 560 | 12.3% / 33.7% | 0 | 0 | 62 / 61 |
| 100 | as today | never | day 1 | 689 | 13.2% / 34.2% | 686 | 140 | 58 / 55 |
| 100 | hold | day 54, 50 | day 55, 51 | 176 | 5.1% / 26.0% | 11 | 0 | 52 / 48 |

**Stops after 30 minutes**

| Limit | New words | Clears | First new word | New words by day 84 | Known, day 28 / 84 | Due, day 84 | Old words under half recall, day 84 | First reading |
|---|---|---|---|---|---|---|---|---|
| **200** | **as today, or hold: the same** | **day 21** | **day 22** | **423** | **6.2% / 28.3%** | **8** | **0** | **day 27** |
| 150 | as today, or hold: the same | day 29 | day 29 | 386 | 4.3% / 29.7% | 9 | 0 | day 30 |
| 100 | as today | never | day 11 | 592 | 12.1% / 33.0% | 598 | 147 | never |
| 100 | none for 14 days | never | day 15 | 555 | 11.4% / 32.1% | 612 | 156 | day 11 |
| 100 | hold | day 53, 51 | day 53, 51 | 200 | 5.1% / 26.8% | 0 | 0 | day 11 |

- **The simplest does it best: leave the limit at 200 and build no rule.** New already opens only when the reviews are done, so at 30 minutes the order of the steps is the hold. For a learner who finishes, the hold saves two to five days and about five minutes a day in the first week, and costs some 130 words by week 12.
- **What it costs:** about 75 minutes a day in the first week and 60 by the fourth to finish everything (some 20 of them reading, 13 the lessons). At 30 minutes, three weeks of lessons and reviews with no new word, and no reading before about day 27.
- **The hold is right only for a smaller limit.** At 150 it is a fair second choice: lighter days (62 minutes), clear a week later, about 200 fewer words by week 12. At 100 it is the only thing that clears the pile, on about day 52, for a third of the words.
- **Threshold:** the day's limit itself. Fifty cards is too strict: at 100 a day new words open on day 70 and on one day only, since an ordinary day begins with some 70 to 140. If a hold is ever built, it has to count only cards the app asks: the count kept today holds some 1,260 more for the stand-in and would hold new words back for good.
- **The limit is not the number asked.** Cards missed and shown again the same day, and gap questions opening on old words, come on top: the first week asks about 250 a day at 200, 190 at 150, 130 at 100.
- **Beginner:** the same at 200 with and without the hold, at 150 and at 100: the hold never sets in within 84 days.

**Why the pile stands at 100.** New words do take the room: in week 12 new words and their gap questions fill 56 of 113 reviews a day, and old words get 31, against 92 a day while new ones wait. The order is not the cause, only who waits: with old words asked first, 495 cards still wait at day 84, 510 of them new words on the last morning, and no old word is under half recall. So "the rarer old cards wait" is right about who, wrong as the reason.

Not in these runs: the stand-in never skips a day, and the owner's real pile may be larger or smaller. With the halving of reading mended (Missing, below) a finished day is longer: 67 minutes in week 4 and 89 in week 12 at 150 with the hold, against 54 and 59.

## Missing

The restart after a lesson (A.3) is the one that matters. Found besides:

**The day's reading is halved for good on the owner's account.** A day with over 150 cards due halves the reading, and the count includes some 1,490 Renshuu cards for typing and listening that the app never asks. The comment in the code says it counts them on purpose. The 183 words of 13 December are such a half. For the stand-in at day 84: 255 words a day, 510 when only cards that can be asked count. A small fix of its own, to a rule in 013. [code: state.py `due_cards`, reading.py `words_left`; run]

## The owner's to decide

1. Lessons for all 29, or only for those never ticked (ます, て "and", が "object", the い-adjective forms, and the て page before て). All 29 is what we'd suggest, with a key to skip one he knows: he has since written that he goes by feel and doesn't know the rules.
2. The pace while the pile lasts (Pace, above). Our pick is to leave the limit at 200, with nothing to build: clear in about two and a half weeks at 75 minutes a day falling to 60, or in three weeks at 30 minutes with no new words until then. If those days are too long: 150, with new words held back until the pile is gone. Not 100, which this review first advised.
3. His yes to change 013 and 014 for A, and 013 for the reading count. C as changed here and B need none.
4. Whether grammar cards should one day be picked and marked by the app, as word cards are.

## Not settled

- Whether lessons teach, and whether three a day is too many. Only use can tell: watch the first review on the day after.
- The owner's own numbers: the history is on the stick. `scripts/compare.py` holds the stand-in and `pace.py` the pace runs; replaying the real events through it is a small change.
- A lesson's length is an estimate from its words: two minutes in the first table, four and a half under Pace.

Tokens, by the last count of each reviewer: breaker 212,000, outsider 147,000, simulator 218,000.
