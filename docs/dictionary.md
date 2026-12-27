# The Dictionary

Status: proposed, 27 December 2026. Drawn (`docs/brainstorm/2026-12-27/dictionary/`), then looked over by two fresh reviewers and mended (`review.md` there). Nothing of it is built or on `main`; the owner's yes to building comes after they have seen the mended drawing. Settled by the owner that day: lists of words show their meanings.

**Why.** The owner, 26 December: "it bothers me that our app does not have a way of us reviewing what vocab and grammar weve learned / can learn". It is for looking back and looking up. The day's work stays in Today, and nothing here is a second way to study.

## What the learner sees

1. **The front:** a search box and one table, Words beside Grammar. Learned, and of it Known ○, Fading △ and Missed last time ×; then To come. Every number opens its list, and the names of the columns open everything. The table reads the same with ten words as with 1,400. Under it, what is missed most, once anything was missed three of its last ten times.
2. **Grammar:** all of it in the order it is taught, in its sections, with "lesson next" on the lessons that come up next. On a phone only the section with those starts open.
3. **Words:** the most common first, in parts: 500, 1,000, 2,000, 5,000 and, for words met past the course's 5,000, a last one. Fading starts each part with those most likely forgotten. To come is in the order New brings them, the next day's marked.
4. **Missed most:** the 50 items, words and grammar together, with the most misses among their last ten answers, the latest asked first among equals, so one that is learned leaves the list. A word's page counts the same ten: "Missed 6 of the last 10 times", or "3 of 7" before there are ten.
5. **Search** as the learner types, in this order:
   - Japanese: a word or a form written or read exactly so; then what an inflected word is made of (手伝ってもらった is 手伝う, てもらう and た), every candidate where kana fits more than one; then the words it is part of, such as those with one kanji.
   - Latin letters: English that is a word's whole meaning, or a grammar point's name; then the reading they spell (`taberu`); then English that is part of a meaning.
6. **An item's page:** the word's page or the lesson as Today shows them, what the learner's answers were and what comes next in two or three sentences, and real sentences. A lesson adds what it builds on, what it leads to, and the other uses of its form that were met, with how many are to come (006).

On a laptop the front stays on the left with the open list beside it. On a phone each list has the way back above its title and a key to the marks. An item's page takes the whole screen; Back returns to the same place in the list, with the same parts open.

## Where an item stands

The best of the cards for its first rung (`recognize` in any spelling, `sentence`), by its value (013); without one, a mark's starting memory.

| Case | Where it is listed | What its page says comes next |
|---|---|---|
| Value 1 | Known | Back in so many days |
| Value under 1, over 0 | Fading | Waiting in your reviews |
| Last answer missed, value 0 | Missed last time | Waiting in your reviews; suspended: its page comes up again |
| Marked known, never asked | By the mark's memory | When its review comes |
| Credited grammar whose lesson waits (014) | By its card or mark, "lesson next" on the next three | Lessons brings its lesson first |
| Page or lesson seen, not asked yet | To come | Its question comes next |
| Only cards this app never asks, such as typing | To come, as New brings it | New brings it |
| Not met | To come, if among the 5,000 | New brings it |
| Formation (11), which has no question | Known once its lesson has come up or it is marked | Nothing |
| Nuance grammar (007) | By its own card, not by the value 1 it has in texts | As any other |
| Background page (9 systems) | In the grammar list as "just to read", in no count | Nothing |
| Ignored | Nowhere; the app has no way to ignore yet | |

So the counts add up: Learned is Known, Fading and Missed; the course is 263 points, the 272 lessons less the 9 background pages. "Lesson next" is the first three of `lessons_waiting`, or else the next grammar New can offer; with neither, the section last learned from starts open.

## What a page offers

- **Opening it changes nothing.** It is no lookup, or an evening's browsing would fill the next day's reviews. A lesson read here still comes in its turn, with its question after it.
- **A word not met:** what the reader offers, by the same rule (`Unmet`): Learn this where it can be taught and fewer than twenty wait, and I know this.
- **Grammar not met:** nothing but the lesson. I know this, which v1 has here, is how 25 points were ticked before their lessons were ever seen, and a learner would press it to say "I have read it".
- **I forgot this,** on what stands as Known and is not due: a failed answer to its card, with no sentence. It comes back in Reviews that day; a word known only by a mark loses the mark and is taught again (014). Tried on the test pack. Nothing else needs it, since it is in the reviews already.

## Section names: not in the pack

They stay where the order is, in `content/ja/grammar/seed-order.txt`, and the server reads them from there when it starts, as it does the word pages. A section's line becomes `## Verbs`, which the pipeline skips as a comment as it does now. `api` may not import `pipeline` (011), so the few lines that read the order move to `langs/ja/content.py`, which both may use. So the Dictionary needs no pack to be built, and lists whatever lessons the pack in use has.

"Later, needed by the library" is our word and not a learner's: drawn as "A few more for reading".

## What building it takes

No new dependency, no pack to build, no new kind of event and none changed.

- **Core, one addition:** `State` keeps each item's last ten answers to the cards a goal asks, and the day of the last. Those of an import count too, but not its typing and listening cards (46% of the answers of a made-up account like the owner's); and a lesson's fresh start does not clear them.
- **Server,** `api/dictionary.py` and `store/`:
  - the counts, the lists by the table above, the most missed, an item's page with what comes next;
  - search: the analyser and the grammar rules (a hundredth of a second to load once warm) run on what was typed; then the step they do not make, from an analysed word to the dictionary's: exact spelling or reading first, then the base form against the pack's words. The pipeline's `Lexicon` cannot do it, since it needs JMdict's parts of speech, which the pack does not keep. A table of kana in Latin letters, and the meanings held in memory. No plan is made per key typed.
- **Web:** the screens are drawn with real components (`web/src/features/dictionary/`, and `Entries`, `Facing`, `Fold`, `Mark`, `MarkKey`, `Search`, `Tally` in `ui/`). Left: the routes; requests; the generated types in place of `answers.ts`; the keyboard; "Marked", "Chosen" and "Noted" after a press, as the reader has them; and keeping the place: a phone scrolls `main`, which SvelteKit does not restore, and `Fold` forgets which parts were open. The route puts together the Dictionary's page and Study's `WordEntry`, `Lesson` and `Examples`, since features do not import each other (011).
- **Links to an item's page** from the reader's entry and from a card's answer, as 005 asks.
- **Tests:** a case for each row of the table above, from simulated learners; the counts adding up with words past the 5,000; search by the examples here, with かえった and 帰る, not 返る; opening a page leaves the plan unchanged; the walkthrough opens a list, a lesson and Back, and finds its place.

About twice the work of lessons before reviews. On the owner's laptop: pull, build the web app, restart.

## For the owner

Where it adds to or goes past what is decided or agreed, each waiting for their word:

1. **Core** (011): the addition to `State` above.
2. **An item's page** says in words how the answers went and when the next comes. v1 and 013 have each card's mastery there, a number of days.
3. **Left out** though v1 or 005 has it: Ignore on a word's page (v1, 004), I know this on grammar not met (v1, 014), and a list of kanji (005), which waits for kanji items.
4. **Plainer names** for grammar points called by a grammarian's word. They would stand in a list for the first time, and are the names on lessons and cards too. Drawn with these; they reach the app with the next pack.

| Form | Name now | Proposed |
|---|---|---|
| だ | copula | is |
| です | polite copula | is (polite) |
| は | topic | what it's about |
| が | subject | who or what does it |
| の | noun modifier | of, 's |
| ない | negative | not |
| を | object | what it's done to |
| が | object of a state | what you like, want or can do |
| に | recipient or target | to (someone) |
| に | agent | by (whoever did it) |
| と | quotation | what was said or thought |
| の | nominaliser の | makes a verb a noun |
| こと | nominaliser こと | makes a verb a noun |

For the glossary, once it is built: **Standing**, where an item is listed (held, fading, missed or to come). The app says Known for held; the glossary's Known, graduated and last passed, takes in fading items too and stays the code's word for prerequisites.
