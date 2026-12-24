# Understanding

Status: under discussion with the owner (18 to 20 December 2026). Nothing here is decided except what is under Settled. It records where the discussion stands so the next session can question it. The four agents' reports that started it are in `docs/rethink-2026-12-18.md`.

## The problem

Everything the app believes about a learner comes from the learner grading themself (Pass/Fail, grammar ticks, I know this) or from coverage (95% of words known). The owner felt both: reading a stretch was "uhh. right those were sentences"; "how would i know what i know?"; "i have to be the flight engineer and the passenger at the same time". Four fresh agents, each from its own angle, named the same gap: the app has no evidence of understanding.

The owner's distinction (20 December) is between gleaning and understanding. Gleaning has steps: first the nouns and the verbs, "trying to decide if it is literal.. trying to conjure a context of what could possibly be said"; then the grammar the learner knows narrows the scope; what is left is the guess. Understanding has none: "when you read a book in your native language.. you dont have to stop and ask if you get it. you just get it." Gleaning is not enough when listening, reading fast or speaking. The goal is understanding at speed.

## Settled

The owner, 20 December:

- Hobby first. The owner has "zero confidence in our product yet" and will not spend on it on a whim; if it ever earned anything, it would be donations. The owner is the first customer. It is proved locally, then shipped as a proper app if it is good. A very good PC app is enough; a phone can come later.
- No model at runtime: "predictability is important. model at runtime invites unknowns." Model work runs ahead of time.
- Linearity: "the user sits down. and they do as told." A few actions are optional, but progression is linear. Learners will answer questions, or do anything else, as long as it is linear.
- Speed is the goal, not the idea. A time limit may help the examination; it is not the product.
- What the average learner wants to read is manga. The owner reads anything.

## The trial (18 December)

Opus wrote questions for the next 30 texts the owner's Library would offer, in order; Sonnet checked them against the texts; another agent, given only the setups, questions and options, guessed. After one revision: 33 questions on 27 texts (`content/ja/questions/trial-1.json`), each wrong option a specific misreading tied to the items that cause it. The guesser got 18 of 34 right without the texts, where chance is about 11. The Library shows a text's setup beside it, asks its questions after Done, and keeps each answer as Exercised. The work took about 560,000 tokens of agents (writer 242,000, checkers 167,000 and 90,000, guesser 62,000), most of it agents re-reading files.

The owner pressed Done on the first text (mpc-B11503) without picking an answer, so nothing was recorded, and a text's questions are asked only the first time it is read: 26 texts remain. Found while writing the questions, and left until after the trial: きてます linked to 来る for 着る, クリケ cut to 栗, ひく linked to 引く for 弾く, the quoting と read as "and", and contracted ている (みてます, 読んでます) read only as ます.

What the owner's answers can decide: if the misses fall on items the app counts as known (ている, くれる, も), questions see what coverage cannot, and are worth building; if the score is not well above the guesser's 18 of 34, the questions measure guessing, and their form must change.

## A bank per text (19 December)

Questions belong to lines, not to learners. Each text gets a bank, the same for everyone; each question names the lines it rests on. While a learner reads, the server asks the bank's questions whose lines all fall inside the stretch shown, preferring those on items it is least sure of. Nothing is generated while the learner reads. The trial does not do this yet: it attaches questions to a text and never checks them against the day's stretch.

## Cost (20 December, estimates)

For scale: the 100 translation batches (1,488 chats) wrote about 1.3 million tokens of English and used up a week of the second account. A question with its options and notes is about 250 tokens (the trial file's average).

- A question for every part of every text: the texts hold 509,239 lines; at one question per eight lines, about 64,000 questions, about 20 times the translation run. Not feasible on a subscription.
- A question for each text one learner reads: about three texts a day, 1,000 a year, under half the translation run. Banks are shared, so learners reading the same texts cost nothing more.
- Written in batches of one call with no tools, as the translations found, not by agents.

## What a question is for

A question was being asked to do three jobs, at different costs:

1. A sensor: whether the app's picture of the learner is right. Samples are enough.
2. A grammar exercise: a misreading to avoid. Best on single sentences, written once per grammar item and shared by all; the learning-science agent estimated a few thousand for N5 to N4.
3. A reason to read: "find out why B is tired". Only this one needs a question on every text, and the trial found it weakest: 3 of 30 texts had nothing worth asking (it is cold; small talk), and 9 of 43 questions were dropped, most because common sense answered them.

## Telling understanding from gleaning

Proposed 20 December, built on the owner's steps; none of it is tested.

- **Wrong options from what is left over.** Gleaning narrows a set of possible meanings; understanding finishes the narrowing. So each wrong option should be what survives when one grammar form is not applied: the same nouns and verb, a meaning the form rules out. A right answer then shows that the form did its narrowing for this learner. To write them, copy the steps ahead of time: give a model only the nouns and verbs and let it conjure what could have been said; add back only the grammar a learner at a given level knows; questions it cannot settle test the grammar it lacked. Run per text, at a few knowledge levels.
- **Too little time to glean.** Gleaning takes steps; understanding does not. An answer within a window long enough to read but too short to conjure and narrow is evidence of understanding. This is time on a focused answer, not time on screen, which the day's reading never uses.
- **Fewer questions as items prove themselves.** The app asks where it is unsure. As words and grammar prove themselves, texts come with fewer questions, and texts the learner simply understands come with none.
- **Blanks the code can write.** Blank a grammar form in the real text (the に in 友達に会う, the て in 見ている) and offer forms that do not fit there; the rules find the forms, so each blank is tied to its item, and the pack's 704,287 passages should show which alternatives never occur in that place. No model and no tokens, on any text. This is the cloze test, long found to track overall ability closely. Limits: only where the wrong options are wrong by grammar (which way くれる gives needs a question checked ahead of time), and a blank can be passed by remembering what usually goes there.
- **Tap the line.** "Tap the line where someone says they haven't been." The stretch's own lines are the options, so common sense cannot answer it (chance is about one in ten), and a wrong tap is usually the near miss, which the analyser can compare with the right line to find the item. A prompt and a line number, a fraction of the tokens. It tests finding, not inferring, so it would sit beside the other questions.

A test for the owner's own account, as the first customer: week by week, more new texts passed at first reading, with fewer questions asked.

## The Library and the examination

The owner asked how they coexist. First proposed: the Library untimed and without questions, holding any text; the examination apart, short, on prepared material, timed where speed matters; the two linked through items, since the examination measures the learner per word and grammar item and the Library uses that to judge which texts are readable, so examination results carry over to texts nobody wrote questions for. Perhaps the cards are the examination, answered rather than graded. Linearity overturned the separate places: in a line the examination is a step, not a place. The link through items still stands. Not agreed.

The four strands (Nation), each about a quarter of a learner's time, against what the app has:

| Strand | Now | Cheapest way to fill it |
|---|---|---|
| Meaning-focused input (reading for content) | the Library, with no evidence | questions as a sensor |
| Language-focused learning (words, grammar) | cards and pages, self-graded | cards answered, not graded; misreading checks on sentences |
| Fluency (speed on easy material) | none: every text is at the learner's edge | rereading yesterday's stretch; texts at 99% known; no tokens |
| Meaning-focused output | none | not the goal; last |

## Manga

Manga cannot be shipped. A learner could add a volume they own as images; a local OCR tool (mokuro is what learners use now) turns its speech bubbles into text once, when the volume is added; the text goes through the same analysis as the Library, and the reader shows the pages with bubbles to tap. Nothing is shipped. The OCR tool is a small neural network run once per volume, not while reading; whether that is within "no model at runtime" is the owner's call. Without questions on such text, the app judges it through what the examination has measured per item. For the Library itself, the nearest licensed thing to manga speech is the visual-novel scripts in `docs/sources.md` (Rosebleu), not in the pack yet; Shuho Sato's *Black Jack ni Yoroshiku* is said to be free for reuse, to be checked.

## Open

- How literal is Japanese? The owner's first gleaning step is deciding whether a phrase is literal (気がする is not "spirit does"). The app counts words one at a time, so a set phrase whose words are all known looks readable. To measure: the share of passages holding a JMdict expression (`exp`, which the linker leaves to the model pass) whose words are linked separately. Ours to answer.
- Can look-ups and timing alone tell understanding from gleaning, or only questions? A question for a fresh agent, given the facts and the owner's answers but not this page.
- Does what the examination measures carry over to texts with no questions?
- The 26 trial texts, for the owner to read; the analyser's faults; the stretch check above.
