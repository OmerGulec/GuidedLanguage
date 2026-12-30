# You: how far you've come

Status: agreed by the owner and built, 30 December 2026 ("saw those pics now. looks fine."). Drawn in `docs/brainstorm/2026-12-30/you/`, and looked over by one fresh reader (`review.md` there). What was settled while building it is under As built.

**Why.** v1 promised "coverage (fully known, one unknown) over time; reviews per day" and "export of all events", and You had only the settings. Today says what to do and where you stand this morning. Nothing says whether months of it are getting you anywhere. That is what reading measures and a count of answers doesn't, so reading comes first and largest here.

It is a page to look at once a week. It asks for nothing and starts nothing: Today stays the only guide (005).

## The page

1. **Of 100 lines of real Japanese:** in how many you know everything, and in how many more one thing is missing. The heading says what you know, not what you can read, since only the first is known. A line comes from the Library's real texts and has three words and forms or more; the five kinds of text count alike. Words and grammar both count, as they do when the Library picks a text (009).
2. **The same two numbers for every day since your first one here,** as one graph.
3. **Under it, on the same line of time, the reviews of each day,** right first time and missed. A break shows in both. Past a hundred days a bar is a week.
4. **At most one sentence more,** above the graph, the first of these that holds:
   - back from two weeks away or more, for a week from the first day's reviews on: "After 40 days away you were down to 41, counting both. Now you're at 50.";
   - under ten lines in all: how many of 100 words you know, which moves from the first day, when hardly a line does;
   - five lines or more where only grammar is missing: "You know every word in 25 of them, but not always the grammar yet." This is a learner who brought words from elsewhere.
5. **By kind of text:** chats, manga, talk at work, stories, visual novels.
6. **The last 7 days** in words: reviews, how many of 100 were right first time, new words and grammar, words read. Where 5 to 15 of 100 were missed, also that about one in ten is as planned; at 21 it would read as a reproach.
7. **How this is counted,** in a few sentences, with what it can't tell.
8. **Your answers:** how many there are, and Save a copy. Then the settings, as they are, with a link to them at the top.

On the first day, before anything is answered, there is no graph: only that it starts tomorrow.

## What the numbers are, and what they can't tell

- **"You know everything"** means every word and grammar form in the line is one the app counts as known (013): the unknowns of the line are under a half, as where a card's sentence is chosen. "One thing is missing" is up to one and a half. A fading word counts in part, and so does a form of which one use is known. Such parts are rare here: of the lines called known, 98 of 100 held less than a quarter of a thing unknown.
- **With readings printed over what you don't know yet,** as the Library shows it unless told otherwise. The learner's own readings setting doesn't change the numbers, or a press further down the page would redraw the past.
- **Whether you understood the line, it can't tell.** The owner, of a stretch they could read: "uhh. right those were sentences". It says what has been learned, from the learner's own answers. That is why the page says so, in its own words.
- **It starts on the first day here.** Before that the grammar a learner knew was never told to us, so two years of Renshuu would show as a line at zero, and then a jump. The words brought along count from the first day.
- **The past is worked out again, not remembered:** the history as it stood at each day's end, held against today's Library. So a new library redraws the whole line instead of putting a step in it.
- **For someone who brought words along, the first weeks also show the app finding out what is still there.** On the first day the made-up learner of the owner's size goes from 3 lines to 10. The page says so.
- **Knowing 1,400 words is not reading.** For a simulated learner of the owner's size after 18 days: every word known in 25 lines of 100, and everything in 8. In the other 17 only grammar is missing. A page that counted words alone would say 25, which is what the owner has complained of: 1,437 words credited, "i cant even read properly".

## Tried on simulated learners

Four made-up histories on the real library (`days.json`). Of 100 lines, with everything known and with one thing missing:

| | Before the first day | After a week | 18 days | 60 days | 90 days |
|---|---|---|---|---|---|
| Owner's size: 1,437 words and 28,000 answers brought along, seven months away, then 200 reviews a day | 0 and 3 | 5 and 13 | 8 and 16 | 26 and 29 | 33 and 31 |
| From nothing, 10 new a day | 0 and 1 | 1 and 5 | 2 and 8 | 11 and 22 | |
| From nothing, twice a week | 0 and 1 | 0 and 2 | 1 and 4 | 1 and 6 | 3 and 11 |

Forty days away took 8 lines of 49 by the scheduler's reckoning; seven were back after the first day's reviews and all after the third. Twice a week the line rises slowly and never falls by more than two between two days of study. The simulator answers as its rule says, so these show how the page behaves and promise nobody anything.

- **From a sample.** The numbers come from 8,992 lines, 2,000 of each kind (all 992 of the five manga), the first by passage id, which is a hash. Against all 555,732 lines they were at most 3 of 100 off for any kind.
- **What it costs.** A day's numbers take 0.03 s from the sample and 0.4 s from the whole library. Replaying the owner-sized history with a stop at each day's end took 20 s in the cloud for 96 days, 3.5 s of it for the answers brought along. The laptop replays the owner's real history in about 3 s, so it is about as fast. So a finished day is worked out once and kept in a table of its own, which can be thrown away at any time (As built).
- **What has days worked out again:** the time zone and the hour a day starts, a new library, a change to the code that works a state or a number out, and, from its day on, an event that comes late or undoes one of a finished day. A change to how many new words a day does not, and neither do new word pages.

**Why this holds where Today dropped it.** `docs/today.md` left out how many sentences the learner knows all of: a learner with the 16 commonest words had 639, one with 238 words from all over 489. Those were Tatoeba's short sentences, counted between two learners. Here a line has three words and forms or more, comes from a real text, and is held against the same learner's days before. That common words weigh more is right: they are what the lines are made of.

## Save a copy

In the same step, because it is small, touches nothing else, and is the one thing here that can't be put off safely: the history lives on one USB stick. What came from Renshuu can be fetched again; what was answered here since 13 December can't.

The file is JSON with every event as it is stored and the settings, and neither the email nor the password. The learner's own sentences are in it. `uv run python -m api.restore EMAIL FILE` puts it into an account; events have ids, so doing it twice changes nothing (013). Each event goes back with the version it was stored in, not as a new one, since older answers keep the dates they set. Settings are taken from the file only where the account has none of its own. Saving works from the phone too, which is somewhere else by itself. The page says when a copy was last saved.

## What it changes in the decisions

- **005, You:** what the page shows, in this order. Goals and import stay named there and are not part of this.
- **013, Mastery:** "shown as a distribution on progress screens" goes. How long memories last is the app's business, and an item's page already says it in words.
- **Glossary, Coverage:** "the share of the library a learner can read" becomes the two numbers above, on lines of texts.
- **v1, You:** coverage and reviews a day as drawn; export as a file with a command to put it back; import stays a command.

No change to `core/`, no new kind of event, no new pack, no new dependency.

## What it takes

- **Server:** the sample, the two numbers of a day and the table that keeps them (`api/progress.py`); the reviews of each day, counted by the first answer as Today's Missed is; the export with the date of the last one, and the command that puts it back.
- **Web:** one new primitive, the graph, drawn as SVG by hand; the rest are primitives there are.
- **Tests:** a simulated learner's past day gives the same numbers as that day gave when it was today; a break, an undo and an import of older answers change what they should; a copy put into an empty account gives the same screens, answers from before the limits on long intervals among them. One scene in the walkthrough.

It is less than the new Today was, and fits one chat.

## As built

- **No second replay.** Whenever the server goes through a history, at its start or as answers come, it stops as each study day ends (`api/learners.py`), and that day's numbers are worked out from there (`api/progress.py`, `api/coverage.py`), on a thread of their own: Today neither waits for them nor fails with them. The first opening after a new library works every day out again, about 0.03 s for each.
- **A kept day names what it was worked out from:** its events, the library, the settings that move a day, and the code itself. A day whose name no longer fits is worked out again, so nothing has to be emptied by hand.
- **Reviews, missed, new and read** are Today's own counts of that day, by the same code.
- **Opening it,** on the full library with a made-up learner of the owner's size, in the cloud: You in 0.04 s, 0.3 s the first time. Today as before: 0.25 s, and its first opening after a start 7 to 8 s before and after.
- **Save a copy** fetches the whole file before it says so. 32,700 answers make 8.5 MB. The settings show at once, and the graph a moment later.
- **After a break,** the sentence comes only where lines were lost and some are back. The words sentence stays away while the number is 0.
- **Before the first answer here** the page says that the graph starts on the first day of study, and shows the kinds of text.
- **No screen shows the mastery distribution,** so it went from the list of later things in v1 too.

A fresh reader of the code found ten things, and all are mended. Three mattered: every link in the app would have saved a file in place of opening its page; Today could wait for the table, and fail with it; and a week only just begun had no bar. The compiled page was gone through in a simulated page, not a browser; the walkthrough's scene (`you: how much of real text is known`) is written and has not been run.

## Left out

- **Known and Fading.** Today has them.
- **How many words you know, over time.** It rises with every press and says little about reading: see the 25 and the 8 above.
- **Words read a day, in place of the reviews.** The fresh reader's suggestion, since the reviews stand at the day's limit of 200 for a month. v1 and the owner have reviews, and what is missed of them is worth seeing.
- **The years before you came here,** for the reason above.
- **Streaks, levels, points, goals to reach.** As on Today: they reward opening the app.
- **How long it will take you to read this or that.** The simulator could draw the line on. It would be a promise made from a learner who never tires.
- **Minutes a day.** Still only a guess (`docs/today.md`).
- **How many texts you can read.** It depends on what the Library has and on what you have read already, so it can fall while you get better.
- **A reminder to save a copy.** Better one the app keeps by itself, once it runs somewhere that has another place to put it.
- **Import as a screen.** The owner's is done, and nobody else is waiting.

## Not known

- Whether a line called known feels like one. It can be checked from what is stored: in how many of the lines read here that the app called known was something looked up or missed. Worked out on the command line first (`api.overview`), and shown only if it says something.
- Whether manga should weigh as much as the others: it is five works.
