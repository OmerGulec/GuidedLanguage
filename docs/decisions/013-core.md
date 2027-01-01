# 013 — Core definitions

Status: accepted

Terms are defined in `docs/glossary.md`.

## Events

Each event has an id made by the client (duplicates are ignored), a server sequence number (used only as a sync cursor), an instant made by the client when the event happened (imports keep their original instant; the server rejects instants more than a minute ahead of its clock and records when each event arrived, so a wrong clock can be found later), an origin (ours, Anki, …) and a schema version; old shapes are upgraded in one function. History is replayed in (instant, id) order. Imported events get deterministic ids, so re-importing never duplicates history.

| Event | Meaning |
|---|---|
| Introduced(item, reason, passage) | Met an item: new, re-taught, taught in Lessons (014), an explanation step, or imported; in a passage, if one was shown. |
| Reviewed(card, passed, method, answer, passage) | A card answered. Typed answers are kept, a line for each try, and the passage the card showed, if any. A word typed into its sentence is one of its `cloze` card, by the method typed. |
| LookedUp(item, passage, surface, context, spelling) | Tapped in the reader, in the spelling the dictionary lists for it there; none for one that writes the sound. |
| Read(passage, text, modality, seconds) | Read a passage in a text (none for a sentence read alone, as Tatoeba's), so that a sentence in thousands of texts (はい) marks only the one it was read in; and how long it was on screen, the clock stopped while the window is hidden or out of focus. Kept for study; the plan never uses it. |
| Skipped(text, reason) | Skip this chat, or This reads wrong; either way the text is not offered again. |
| Chosen(item, passage, spelling, sentence, meaning, source) | Learn this, on a word not met yet (009): the line of ours it was looked up in, if any; the spelling it was met in; and what the learner told of it, their own sentence, which of the dictionary's meanings it had there and where it is from. Told again of the same word, it says all that now holds, and keeps the word's place (30 December 2026, by the owner). |
| Unchosen(item) | Don't learn this, on a word chosen and not asked yet: it leaves the word as if it had never been chosen, nor its page seen. |
| Exercised(passage, kind, passed, answer) | Dictation or a passage question. |
| Missed(item, passage, surface, context, spelling) | "I didn't get this word here." |
| Marked(item, status, reason, spelling) | Known, ignored or unknown; by hand, one by one or by a pasted list; by placement or import; or, of grammar, in Lessons or New in place of reading the lesson (014). |
| Retracted(event) | Undo. |

LookedUp, Missed, Marked and Chosen say which spelling they are of; a spelling that is not told, in older events and in marks made outside a text, is kept apart from kana: such a miss or look-up is of every first card of the item, such a mark of the word's most common spelling.

An import emits Introduced and Reviewed events for the cards it maps; reviews of cards outside the current goals are kept but unused. Settings, accounts and corrections to the shared pipeline are plain rows, not events.

## Settings

One versioned input: scheduler (FSRS via py-fsrs) parameters and version, retention target (default 0.9), time zone, study-day start, and the named settings: new budget, grammar cap, the cap on grammar from N3 on, lessons per day, kanji cap, review cap, reading words per day by words known, the step reading grows and shrinks by, due cards that halve reading, words chosen per day (the learner's to set in You), effort per item kind, source cap, spacing between cards of one item, other spellings per day, the stability of a word well known, which readings are printed, the longest interval before a word was typed and ever, words typed per day, the days a word waits to be typed, lapses before suspension, starting memory and spread for marked items, the doubtful period. Defaults live in one settings file. The time zone is the browser's when the account is made on the first screen, and changes only under You (1 January 2027, by the owner). Derivation applies the current settings to the whole history, so changing them is deliberate. Randomness is seeded. Elapsed time is measured between instants.

## Memory

- A card's memory comes only from its own reviews, self-graded, picked or typed, with two exceptions. Marked known gives an item's first rung a starting memory as if learned long ago, if it has no reviews, and that card counts as graduated; starting memories are spread evenly over the set period in a seeded order. And a word's `gap` card, below. Other later rungs start fresh.
- A word's `gap` card starts from the memory of its spelling, the best where it has several, and every answer to `recognize`, right or wrong, counts for it too. Not the other way round: in the owner's Renshuu history, being asked from the spelling kept the meaning side alive (88% right when overdue, 68% without it), and being asked from the meaning did nothing for the spelling (64% and 61%; `docs/words.md`; 26 December 2026, by the owner).
- **How long a word may be away** (27 December 2026, by the owner; `docs/typing.md`). After an answer to its `recognize` card a word is away for as long as its memory lasts, but 60 days at most, or 365 where it was typed right since that card was last answered, or has no sentence to be typed into. The limit sets when the card is due, not its memory: a card asked at its limit is not overdue, so a miss is a lapse. Nothing limits other cards. An answer from another app, or one stored before the limits (schema version 1), keeps the date it set. A word whose page is written later is held to 60 days from its last answer.
- Typing a word into its sentence feeds no card's memory, right or wrong, and is none of the item's last answers. State keeps when each word was last typed and whether it was right. In Complete, where `cloze` is also a rung with a memory, which answers feed it is settled when that goal is built.
- A marked item's first card comes up for review from that starting memory. A mark nobody has checked (by hand, from a course table) keeps its memory but falls due within the doubtful period instead; marks from a passed placement check or an import fall due when their memory says (014).
- A failed first review of a marked item withdraws the mark: its memory restarts from that review and the item is re-taught, as a suspended one is. Marked items that build on it fall due the next study day (014).
- A credited grammar item's card begins anew once its lesson has come up here (014; 27 December 2026, by the owner): earlier answers, here or in another app, stay in the events and no longer schedule it. Kept, one pass minutes after the lesson counted as recall over all the time since: a point passed three times in autumn 2024 would have come back after 702 days. A lesson skipped with I knew this marks the item known as of that moment, by hand.
- Marked unknown undoes an earlier mark; reviews are kept, and an item never introduced returns to the candidates.
- LookedUp makes due the next study day the first rung of the item the entry shows, in the spelling it stands in, and nothing else: a tap on 分かる does not bring back わかる. In kana it is the kana card, or where the word has none, its first cards. A spelling without a card brings none (29 December 2026, by the owner). A look-up of a form with several taught uses shows them and brings none due; a look-up of an item not yet introduced changes nothing, so a learner never shies away from looking up.
- Missed counts as a failed review of the item's first rung, so the item is re-taught: the learner has said they did not know it, which a look-up does not say. In another spelling than those it is asked in, it is a failed first answer to that spelling's `spelling` card, whichever spelling it is, and the word is left alone. That card is practice from the first, among the reviews, and takes no new thing's place.
- A failed exercise makes its clue items' first rungs due the next study day. An exercise answered by picking, reading and a passed exercise change nothing.
- I know this, on a word not met yet, is Marked known by hand, checked within the doubtful period (014). So is I knew this on a word's page in New, in the spelling shown, and each word of a pasted list, with no spelling told. On a grammar point in New it has the reason `lesson`, as in Lessons; by hand, its lesson would come back there (1 January 2027, by the owner).
- After the set number of lapses since it was last re-taught, a card is suspended. Re-teaching resumes it with its memory kept and makes it due.
- A typed answer that matches another known item records a collision (004).

## Cards

Cards are derived, not created: items introduced or marked known × current goals × ladders (004), and a `spelling` card for the other spelling of a word well known (009). What a look-up or a miss makes due is kept by a card's subject, so each spelling is its own. The first rung in the learner's goals is available when the item is introduced; each later one unlocks when the previous one in the goals graduates, then waits among the candidates (009). A credited grammar item's cards wait until its lesson has come up here (014). After any review of an item, its other cards wait the set spacing, one that just unlocked too; a due set by a lookup overrides it. A word's `gap` card also waits while its spelling is due or to be taught again, since that answer counts for both; and before it is first asked, until a study day begins on which its question's sentence holds at most one other unknown (its unknowns are below 1.5), since a learner can't tell what a sentence lacks that they can't read (31 December 2026, by the owner, on the plan of `docs/beginner.md`: the words a beginner had marked as known were asked so from the first morning). What New teaches lets it through on the next day and not the same one, so that reviews once done stay done. At the end of an interval of 60 days or more, a word's `recognize` card waits until the word is typed into its sentence, and then the set spacing; it waits 14 days at most past the date its memory sets, and a look-up brings it at once (27 December 2026, by the owner). A system is never offered and counts as known: its members' pages explain it. A formation has no card until its card can show a known verb in the form: candidates offer it by its item id, its page teaches it, and it counts as known once introduced (28 November 2026, by the owner).

## Value and unknowns

A card's value at an instant:

- 0 if it has no memory, or if its last review failed;
- 1 if its recall chance is at or above the retention target;
- otherwise its recall chance.

Unknowns are computed per modality, at the next study-day boundary.

- Counted items are words, set phrases and grammar uses. Kana, kanji, kanji readings, formations and systems have no occurrences. Occurrences inside a pattern's span count only through the pattern.
- A word occurrence takes the highest value among its relevant cards. Reading: the `recognize` or `spelling` card for its spelling; for a kana spelling, any card that links sound and meaning (`recognize` in any spelling, `listen`). Listening: its `listen` card. With no such card its value is 0.
- A kanji spelling whose reading is printed over it is worth what the word in kana is, or its own card where that is more (29 December 2026, by the owner; before it, わかる known left 分かる unknown wherever it stood). The learner's setting says which are printed: with readings over words not known yet, those of a spelling worth 0 by its own cards; with readings over every word, all; with none, none, and then each spelling counts by itself.
- A mark (Marked known) holds for the spelling it was made in and for kana, and its check asks that spelling. Its other spellings count as those of any known word do.
- A grammar occurrence takes Σ P(use) × the value of that use's `sentence` card (006).
- Ignored items, nuance items, names, numbers and words in Latin letters have value 1. A name counts as known because the reader shows it as a name, with its reading, wherever it appears (5 December 2026, the owner); a number is known as it stands, unless it is a word with its counter (二日, 007), which counts as any word does (1 January 2027, by the owner, on the plan of `docs/beginner.md`); and a word in Latin letters (YouTube) has nothing to be read (29 December 2026, by the owner).
- A passage's unknowns are Σ (1 − value) over its distinct items: a word once per spelling kind, a form once at its lowest value.

A pattern is a chunk while it is known but its parts aren't; its explanation step comes once its parts are known.

**Mastery** is a card's stability. No screen shows how it is spread (30 December 2026, by the owner): You shows how much of real text is known (005). An item's page says in words how its last answers went and when it comes back, not a number of days per card (27 December 2026, by the owner).

**Last answers.** State keeps each item's last ten answers and the study day of the last, so that the Dictionary can say how often it was missed lately and list what is missed most (27 December 2026, by the owner). An answer counts when every goal asks its card, so an import's typing and listening do not, nor does one to a `spelling` card, which says nothing of the word. Missed counts too, on an item with a first card and in a spelling it is asked in. Answers to several cards of an item at one moment are one answer, right if all were: "I forgot this" is one press, and an import knows only the day. They are kept when a lesson begins the item's card anew. Nothing is scheduled by them.

## Passages

A card shows a passage, chosen when the plan is made from its values and unknowns for reading. A passage qualifies when the shell marks it eligible (translated, and allowed by its source's display policy) and it holds the card's column: the card's spelling, or the word in kana; for a grammar use, the use settled there: certain, from a rule that leaves the form one use or a label two models agree on, never from a share, which is true of the form and not of the passage. The model pass will settle uses the same way, through its confident labels. The first that wins, in this order:

1. The rest known: the passage's unknowns less the card's own share are below 0.5.
2. Not shown for this item before; failing that, shown longest ago.
3. The word in the card's own spelling, before it in kana.
4. Fewest other unknowns.
5. Fewest items.
6. Library order.

A word's first meeting is chosen the same way, so it is the only unknown where the library allows. When nothing qualifies, the card shows no passage. A `gap` card shows its question's own sentence, and there is none for a word without one (26 December 2026, by the owner). A grammar use that no eligible passage settles has no sentence card to show: it is not a candidate (009), and its cards wait, as cards the situation rules out do. Formations have no occurrences; how their cards find verbs in the library is still to be decided.

## Plan

1. Lessons, for a learner who brought grammar along (014; 27 December 2026, by the owner): each credited item's page, what it builds on first, in the authored order; then the first card of each. A day holds three grammar lessons in all, or the grammar cap where that is higher: these come first, and new grammar has what they leave, within its caps (009); credited grammar comes three a day whatever its level. They take nothing from the new budget, and one skipped takes nothing from the three.
2. Due cards the situation allows, up to the review cap (overflow order in 009), and among them the words to be typed: 30 a day at most, the most common first; the rest wait. They count toward the cap, and toward halving the day's reading as far as a day types them.
3. Explanation steps, re-teaching and candidates until the new budget is spent (009).
4. Reading: a volume in words (each word and grammar form) over the stretches offered (009): the set words for the learner's words known, a step more after a study day they read on past it, a step less after one they left unfinished or skipped more texts than they read with Skip this chat (a text that reads wrong says nothing about how much they read; 13 December 2026, by the owner); half that on a day when more than the set number of cards the goal asks are due (27 December 2026, by the owner: an import's cards for typing and listening counted too, though a reader is never asked them, and halved every day for good). Time on screen never sets it, since a learner who steps away would (6 December 2026, by the owner). It is the smaller of that and what is readable today, in the modalities the goals and situation allow, less what was read on the same study day, so that the day's reading ends; state keeps the study day each passage was read. Passages the shell may not show are skipped, as for cards, and the Library reads on past the day's amount in the same order (17 November 2026, by the owner). A passage may carry an exercise: dictation when typing is possible, questions where they exist (008).

A new card is first asked once all of the day's new items are met, in the order met, so each has the others between its page and its question; so is the card of an item taught in Lessons, after that day's lessons, and its misses come back among the reviews. A pass goes into review; a miss comes back after ten minutes, until passed (one learning step; 28 November 2026, by the owner: a card asked seconds after its page tests nothing). A card in its learning steps comes once its step is due, ahead of other due cards. One whose step falls later in the study day waits until everything else is done, then comes early rather than leaving the learner waiting (approved by the owner). A learning step due on the study day is never capped, so reaching the cap cannot leave a just-learned item half taught; one left from an earlier study day, such as an imported card whose last answer failed, waits with the overdue cards under the cap, so the day still ends (13 December 2026, left to us by the owner).

## Functions

`derive(events, settings, gaps) → state`, `gaps` being the words with a sentence to be typed into · `values(state, pack, spellings, settings, at, modality) → values as counted, and unaided`, `spellings` being the one each word is taught in, and unaided the values with no reading printed, which decide where one is · `unknowns(values, pack) → per passage` · `candidates(state, pack, goals, settings) → ranked candidates` · `readable_gaps(unknowns, pack, gaps) → the words whose gap question can be read` · `plan(state, unknowns, pack, eligible, goals, situation, settings, day, readable gaps) → today` · `next_passages(unknowns, pack, read, eligible, count) → the passages to read next` · `card_passages(cards, state, values, unknowns, pack, index, eligible) → a passage or none per card` · `review(memory, passed, at, settings) → memory`

The simulator (012) uses a memory model different from the scheduler's, so tests don't check the scheduler against itself.
