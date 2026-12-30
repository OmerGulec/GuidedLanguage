# The Dictionary

Status: built on 27 December 2026, on the owner's yes that day ("If you want to use the build now, you can build it. ... the drawings look good"). Drawn first (`docs/brainstorm/2026-12-27/dictionary/`) and looked over by three fresh reviewers (`review.md` there). Settled by the owner: lists of words show their meanings; and the four points at the end.

**Why.** The owner, 26 December: "it bothers me that our app does not have a way of us reviewing what vocab and grammar weve learned / can learn". It is for looking back and looking up. The day's work stays in Today, and nothing here is a second way to study.

## What the learner sees

1. **The front:** a search box and one table, Words beside Grammar. Learned, and of it Known ○, Fading △ and Missed last time ×; then To come. Every number opens its list, and the names of the columns open everything. The table reads the same with ten words as with 1,400. Under it, what is missed most, once anything was missed three of its last ten times.
2. **Grammar:** all of it in the order it is taught, in its sections, with "lesson next" on the lessons that come up next. On a phone only the section with those starts open. While lessons wait for grammar the learner brought along, a line above every list that holds some says so as it is: it came with them, they have not had its lessons yet, and Lessons brings them, three a day. The front says how many such points there are, and the page of one says so before anything of its answers.
3. **Words:** the most common first, in parts: 500, 1,000, 2,000, 5,000 and a last one, for words past the 5,000 most common that have a page (28 December: 675, nearly all of the N5 to N3 lists) or that the learner met or chose. Fading starts each part with those most likely forgotten. To come is in the order New brings them, words chosen first, the next day's marked.
4. **Missed most:** the 50 items, words and grammar together, with the most misses among their last ten answers, the latest asked first among equals, so one that is learned leaves the list. A word's page counts the same ten: "Missed 6 of the last 10 times", or "3 of 7" before there are ten.
5. **Search** as the learner types, in this order:
   - Japanese: a word or a form written or read exactly so; then what an inflected word is made of (手伝ってもらった is 手伝う, てもらう and た); then the words it is part of, such as those with one kanji. Where a form comes apart, the three are told from each other: した is a word read so (下), is made of する and た, and is part of 明日. Where kana fits more than one word, all of them stand together as what it is one of: かって is a form of 買う, 飼う or 勝つ. Nothing is said to come apart that does so only by chance (がくせい into 額 and せい), or that holds something not listed, such as a name.
   - Latin letters: English that is a word's whole meaning, on its page or in the dictionary, or a grammar point's name; then the reading they spell (`taberu`); then English that is part of a meaning.
   - At most 30 words and 30 grammar points show at once, and how many more there are.
   - A whole sentence, pasted: its words in the order they stand, each once and as it is spelled there, and what in it is in no dictionary (30 December 2026, `docs/today.md`). A word opened from there brings the sentence along.
6. **An item's page:** the word's page or the lesson as Today shows them, what the learner's answers were and what comes next in two or three sentences, and real sentences. A lesson adds what it builds on, what it leads to, and the other uses of its form that were met, with how many are to come (006).

On a laptop the front stays on the left with the open list beside it. On a phone each list has the way back above its title and a key to the marks. An item's page takes the whole screen; Back returns to the same place in the list, with the same parts open. Closing a part moves nothing else on the screen.

## Where an item stands

The best of the cards for its first rung (`recognize` in any spelling, `sentence`), by its value (013); without one, a mark's starting memory.

| Case | Where it is listed | What its page says comes next |
|---|---|---|
| Value 1 | Known | Back in so many days |
| Value under 1, over 0 | Fading | Waiting in your reviews |
| Last answer missed, value 0 | Missed last time | Waiting in your reviews; suspended: its page comes up again |
| Marked known, never asked | By the mark's memory | When its review comes |
| Credited grammar whose lesson waits (014) | By its card or mark, "lesson next" on the next three | It came with the learner, and Lessons brings its lesson first |
| Page or lesson seen, not asked yet | To come | Its question comes next |
| Only cards this app never asks, such as typing | To come, as New brings it | New brings it |
| Not met | To come, if among the 5,000 or with a page | New brings it, or Lessons, where grammar brought along builds on it; nothing, where no sentence shows it |
| Formation (11), which has no question | Known once its lesson has come up, or an import or a mark credits it | Nothing |
| Nuance grammar (007) | By its own card, not by the value 1 it has in texts | As any other |
| Background page (9 systems) | In the grammar list as "just to read", in no count | Nothing |
| Ignored | Nowhere; the app has no way to ignore yet | |

"Comes next" is the soonest of all its cards the reader is asked, not only the first ones: a word held from its spelling may wait in the reviews to be asked from its meaning. A test holds it against the day's plan, item by item, for simulated learners.

The value is that of the end of the study day, as the day's reviews count it, so an item stands the same all day. So the counts add up: Learned is Known, Fading and Missed; the course is 263 points, the 272 lessons less the 9 background pages. "Lesson next" is the first three of `lessons_waiting`, or else the next grammar New can offer; with neither, the section last learned from starts open.

## What a page offers

- **Opening it changes nothing.** It is no lookup, or an evening's browsing would fill the next day's reviews. A lesson read here still comes in its turn, with its question after it.
- **A word not met:** what the reader offers, by the same rule (`Unmet`): Learn this, for any word with a meaning, and I know this.
- **A word the learner chose** (30 December 2026, `docs/today.md`): when it comes, Don't learn this until its first question is answered, their sentence, which of the dictionary's meanings it had there, and where it is from.
- **Grammar not met:** nothing but the lesson. I know this, which v1 has here, is how 25 points were ticked before their lessons were ever seen, and a learner would press it to say "I have read it".
- **Each button says what it does,** in a line under its name (the owner, 28 December: "it would be nice to have a explanation of what the buttons do"), always there, since a phone has nothing to hover with. They stand under how the item stands, not in the bar at the bottom, which two of them with their lines would fill on a phone.
- **I forgot this,** on what stands as Known and is not due: a failed answer to its card, with no sentence. It comes back in Reviews that day; a word known only by a mark loses the mark and is taught again (014). Tried on the test pack. Nothing else needs it, since it is in the reviews already.

## As built

No new dependency, no pack to build, no new kind of event and none changed.

- **Core, one addition:** `State.answers` (013, Last answers).
- **Server:** `api/standing.py` is the table above; `api/entries.py` a line for each item, and what is made once, when the server starts (7 seconds more on a cloud machine that takes 92 to load the full pack, within the same 4.4 GB); `api/dictionary.py` the lists, the search and an item's page. An item's page takes as long as a card of the day's work, a search about a tenth of a second.
- **Search:** `langs/ja/lookup.py` runs the analyser and the grammar rules on what was typed. A pack keeps no parts of speech, so words of one reading are told apart by how the analyser says their dictionary form inflects: かえった may be 帰る or 返る, not 変える or 蛙. In kana the analyser settles on one reading, and often a wrong one (のみます is のみ, "only"), so every word whose stem what was typed starts with is also tried in its kanji, 飲みます, and kept where the analyser then reads that word in a form that what follows asks for. Of the 1,000 most common words, the verbs in six everyday forms are found in 1,212 of 1,230 cases; before the review, in 1,122. Every word of the dictionary is found, not only the library's, which come first.
- **Section titles** stay where the order is, in `content/ja/grammar/seed-order.txt` (`## Verbs`), and the server reads them when it starts, as it does the word pages. `api` may not import `pipeline` (011), so reading them is in `langs/ja/content.py`. An item that an older pack has and the file does not goes with the one before it. "Later, needed by the library" was our word and not a learner's: "A few more for reading".
- **Web:** `web/src/features/dictionary/`. Back is the browser's own, so it leads where the learner came from, a lesson's page included; a list is found as it was left, its place and its open parts, also after a reload, which also keeps how far Back leads inside the app. The route of an item's page puts the Dictionary's page together with Study's `WordEntry`, `Lesson` and `Examples`, since features do not import each other (011).
- **Links to an item's page,** as 005 asks: "Its page" in the reader's entry, of a word the dictionary lists, and under a card's answer, in a new tab, so that the learner keeps their place.
- **Closing a part** (28 December 2026, after the owner's first use: "the page jumps. not professional"). Two things moved. The page got too short to scroll, its scrollbar went and everything slid half its width sideways: whatever scrolls now keeps the scrollbar's place (`ui/Frame.svelte`), on every screen. And a page scrolled down got shorter than where it was scrolled to, so the heading just pressed was carried off, by up to 400 pixels in a trial: the page is now held as long as the screen reaches, and gives that up as the learner scrolls back (`ui/scrolling.ts`, `holdPlace`). A third showed when the walkthrough's scene for it first ran, on 30 December: on a phone, the headings got narrower with a part closed, and their numbers slid left. They keep the page's width now.
- **Tests:** a case for each row of the table; what comes next against the day's plan; the counts against the lists, with words past the course; search by the examples here; looking changes nothing of the day's work. The sentences on the screens have no test of their own: `web/` has no test runner but the walkthrough. The walkthrough opens a list, a lesson and Back, and finds its place; closes parts, at the top and further down, and finds everything where it was; and forgets a word.

The plainer grammar names below stand in the lessons' files and reach the app with the next pack. Until then it shows the old ones, everywhere alike: the server could read names from the files as it does the titles, but then a name and its lesson could come from two versions.

## What the owner settled

Their yes of 27 December covers these, where it adds to or goes past what was decided or agreed before:

1. **Core** (011, 013): the addition to `State`.
2. **An item's page** says in words how the answers went and when the next comes. v1 and 013 had each card's mastery there, a number of days.
3. **Left out for now,** though v1 or 005 had it: Ignore on a word's page (v1, 004), I know this on grammar not met (v1, 014), and a list of kanji (005), which waits for kanji items.
4. **Plainer names** for grammar points called by a grammarian's word. They are the names on lessons and cards too.

| Form | Name before | Name now |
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
