# The Dictionary

Status: proposed, 27 December 2026. Drawn for the owner to judge (`docs/brainstorm/2026-12-27/dictionary/`); nothing of it is built or on `main`. It follows 005 and v1 (Screens, Dictionary) and says where it goes past them.

**Why.** The owner, 26 December: "it bothers me that our app does not have a way of us reviewing what vocab and grammar weve learned / can learn". It is for looking back and looking up. The day's work stays in Today, and nothing here is a second way to study.

## What the learner sees

1. **The front:** a search box and one table. Its rows are Known ○, Fading △, Missed last time × and To come, its columns Words and Grammar, and every number opens its list. The table is the answer, the menu and the key to the marks at once, and reads the same with ten words as with 1,400. Under it, the 50 missed most often, once anything was missed three times.
2. **Grammar:** all of it in the order it is taught, in its sections, a mark on every row and "next" on the lessons that come up next. On a phone only the section with "next" starts open.
3. **Words:** the 5,000 of 001, the most common first, in four bands (500, 1,000, 2,000, 5,000). A list of one standing shows no marks, since all its rows have the same.
4. **Search** finds as the learner types:
   - a word as it was seen, inflected or not, answered with what it is made of: 手伝ってもらった is 手伝う, てもらう and た;
   - a reading, in kana or in Latin letters; one kanji, by the words it is in; a form (て), by all its uses;
   - English, a word's whole meaning before a part of one, then the most common first, grammar by its name.
5. **An item's page:** the word's page or the lesson as Today shows them, with how the learner stands with it in a sentence or two, and real sentences. A lesson adds what it builds on, the other uses of its form and what it leads to.

On a laptop the front stays on the left with the open list beside it. A page takes the whole screen, and Back returns to the same place in the list.

## Decisions in it

- **Opening a page changes nothing.** It is no lookup, or an evening's browsing would fill the next day's reviews. A lesson read here still comes in its turn, with its question after it.
- **What a page offers** is what the reader offers: Learn this and I know this for a word not met, I know this for grammar not met, and "I forgot this" for the rest, which is the reader's "I didn't get this" and brings the item back in Reviews.
- **The four standings** are the server's `known`, `fading` and value 0 (013), said for the item in its most common spelling. What was learned in the last three weeks counts as known here, and its page says so.
- **Grammar with no question of its own** (11 formations) counts as known once its lesson has come up. The 9 background pages, such as verb classes, carry no mark and count as to come until read.
- **"Missed most" counts every miss there ever was,** those of an imported history too.
- **The phone's bar** gives each place the room its name needs: "Dictionary" did not fit a quarter of it.
- **Left out:** kanji of their own (005), which wait for kanji items; sorting by the learner; Ignore; notes.

## Section names: not in the pack

They stay where the order is, in `content/ja/grammar/seed-order.txt`, and the server reads them from there when it starts, as it does the word pages. A section's line becomes `## Verbs`, which the pipeline skips as a comment as it does now. So no pack has to be built for the Dictionary. The app's pack holds 201 of the 272 lessons; the list shows those, and the 71 of N3 once the pack is built (`docs/status.md`, Next).

To settle when it is built: "Later, needed by the library" is our word and not a learner's (drawn as "A few more for reading"), and N3 is one section of 71. Names such as "copula", "nominaliser" and "agent" stand in a list for the first time, and plainer ones would serve better there.

## What building it takes

No new dependency, no pack to build, no new kind of event: a miss from here carries the page's own first sentence.

- **Core, one addition:** `State` keeps each item's answers (how many, how many missed, the last day), counted as events come in. The reviews of an import count too, and a lesson's fresh start does not clear them.
- **Server,** `api/dictionary.py` and `store/`: the counts; a list, by kind and standing; the most missed; search; an item's page. Search uses the analyser and the grammar rules, which load in about a hundredth of a second (011 already puts the analyser in the server), a table from kana spelled in Latin letters, and the meanings held in memory.
- **Web:** the screens are drawn with real components (`web/src/features/dictionary/`, and `Entries`, `Facing`, `Fold`, `Mark`, `Search`, `Tally` in `ui/`). Left: the routes, requests, the generated types in place of `answers.ts`, the keyboard, and keeping the place in a list. The route puts together the Dictionary's page and Study's `WordEntry`, `Lesson` and `Examples`, since features do not import each other (011).
- **Links to an item's page** from the reader's entry and from a card's answer, as 005 asks.
- **Tests:** each standing and count from simulated learners; search by the examples above, with the wrong neighbours (帰る, not 返る); opening a page leaves the plan unchanged; the walkthrough opens a list, a lesson and Back.

About twice the work of lessons before reviews. On the owner's laptop: pull, build the web app, restart.

## Open, for the owner

Whether a list of words prints what each one means, or leaves it blank until it is tapped. Drawn both ways. Proposed: printed, since the reviews already ask.
