# Reading

Status: right in outline for the owner (5 December 2026), revised the same day after a fresh agent's critique; the calls the owner left to us are made below, with reasons, to be tried on the owner. Once approved it replaces the Library section of `docs/v1.md`. The page is drawn on the design canvas, row R (https://claude.ai/artifact/7R6Yo7NbUwATNX2XHguPyE): a real chat coloured by what a simulated learner knows on day 91.

## What reading is for

Cards make a learner know words. Reading makes them able to read:

- speed: known words recognised at a glance, without stopping;
- depth: each word met in many places, with its other senses and the words it goes with;
- breadth: words no card reaches, picked up from context and a tap;
- what lies above the sentence: who is speaking, what refers back, how a conversation or an article moves;
- the reward: real Japanese, written for Japanese readers, understood.

So reading is the core of the app, and the cards serve it: they teach what the next texts need.

## The texts

- Real text written for Japanese readers, never for learners. Plentiful and interchangeable, so no text is precious: skipping one costs nothing, and there is always another.
- Modern: nothing written before 1968 as the backbone, since its language is dated.
- Spoken and written alike: chats, recorded conversation, video captions, a forum, fiction, public articles, speeches, news, the encyclopedia. Where each comes from and its licence: `docs/sources.md`.
- Every text carries its register: spoken or written; casual, polite or formal. The page shows it in the source line.
- A text is kept whole, as ordered sentences: a chat's messages, an article's paragraphs. A Tatoeba sentence is a text of one sentence.
- Native and clean is the bar, not the subject (the owner, 5 December: rough or adult language is no reason to leave a text out). A text is left out when it is translated, split or transcribed by machine, garbled, or not running text (lists, headings, tables). Each source's cleaning (`docs/sources.md`) is checked on a sample read by agents in-session before the source enters the pack; the share of words the analyser cannot link to the dictionary is a further sign of garbled text. On the page, This reads wrong hides a text from that learner and lists it for the next cleaning. JMRD is left out: crowdworkers reading out facts about films.
- The forum and the visual novels stay, labelled by register (net slang; stylised character voices), and take a smaller share of what the app picks (the owner, 5 December: learners are not shielded from real Japanese).
- Sexual content is left out where it is cheap to find (the owner, 5 December): Rosebleu's adult scenes, whose files end in `h`, and the forum chains the corpus's own word filter flags. No model reads texts to judge them, so innuendo no filter catches stays; This reads wrong hides it.
- Each source keeps its licence and display policy (001). A source that forbids changes (ND) is shown whole, with colour and readings over it, but never with our translation. Our translations of BY-SA texts are BY-SA too.
- Captions keep their timings, for listening later.
- Conversation comes first, because it opens first: 82% of the content words in 名大 are among the 1,000 commonest of all the sources pooled, against 51% in Wikipedia (`docs/status.md`, Findings).

## The unit: the longest stretch the learner can read

What a learner reads is a stretch: consecutive sentences of one text that they can read now. Readable means 95% of its words known, a fading word counting by its value, names and numbers left out of the count; and no sentence in it with more than one unknown word or grammar form. A sentence of fewer than three words and forms (はい) neither breaks a stretch nor lengthens it. Each sentence of a text is a passage (013), so unknowns, look-ups and reading records stay per passage.

Why: studies of reading without help put minimal comprehension at 95% of words known and adequate comprehension at 98% (Laufer 1989; Hu and Nation 2000; Laufer and Ravenhorst-Kalovski 2010), and find comprehension rising steadily with coverage rather than at a threshold (Schmitt, Jiang and Grabe 2011). They count words, not grammar, and treat names as known (Nation 2006). Grammar forms stay out of the 95% because they are nearly as many as words and most are known within two weeks: counted in, 95% would allow almost one unknown word in ten. The page helps on a tap, so we start at the minimal bar; look-ups and translations asked for at each level of coverage will show whether to raise it, and the owner will try it. One unknown at most per sentence keeps an average from hiding a sentence the learner cannot read: the journey's "but for one thing".

The measurements under Findings counted grammar forms in the 95% and had no rule per sentence, so they overstate what is readable, and are to be taken again. As measured: a stretch grows from a few chat messages in the first month to ten or more by the third. Longer ones are rare: at day 180 the longest in the whole library is 56 sentences, and at day 365 only 62 stretches reach a page, with a grammar list that stops at N4. So a stretch labels each text, and progress is how many texts of each kind the learner can read now, a text counting when it holds a stretch of three sentences: "Chats you can read: 1,240". The count only grows as the learner learns, where the longest stretch would fall as the best texts are read; counts look like progress early, where shares ("6% of chats") look like failure.

Measured for the canvas: the simulator's three-month learner on 3,000 chats from RealPersonaChat. 506 give a stretch of three messages or more, 100 of five or more, 4 of ten or more; the longest is 14. The canvas shows one of the best four (no. 13996, two students on staying up late and classes going online); most chats have no three messages in a row this learner can read. Ten messages are readable; then come words such as 対面 (in person), which no Tatoeba sentence holds, so the current curriculum never teaches it.

## What the app offers

Proposed; the owner was unsure (5 December), except that the day's reading is a volume (the owner). The owner accepted about ten minutes a day to try; it may be too much in the first weeks, which the first learners will show.

- The app picks the next text: the one with the longest readable stretch for this learner among texts not yet read or skipped, taking in turn the sources that have one, so that no one source fills the day (009's source cap). Texts that follow one script (JMultiWOZ's bookings) count as one.
- The page shows the stretch, with the sentence before it for context. Read on goes on into the rest of the text, past what the learner reads comfortably, by their choice.
- Another text skips to the next pick, at no cost; the skipped text does not come back.
- Today's reading is a volume of text, counted in words as the app counts them (each word and grammar form) over the stretches shown, filled with as many as it takes: a beginner reads many short exchanges, a later learner a few long texts. It is the smaller of the volume and what is readable today.
- The day aims at about half an hour: ten minutes of reading, or five on a day heavy with cards (simulated cards: 18 minutes at day 30, 25 at day 180; journey). Reading is the core, so it never drops out; a day well past half an hour is one a teenager stops opening.
- The volume is set by what the learner knows and how they read, never by time on screen: people switch windows, step away and look at their phones with the page still open, and nothing tells us when (the owner, 6 December). It starts at 100 words and grows with the words the learner knows, along a curve the simulator tunes to about ten minutes. It then follows the learner: a tenth more after a day they read on past it, a tenth less after a day they left unfinished or skipped more texts than they read with Another text. This reads wrong never moves it: a broken text says nothing about how much the learner reads. It halves on a day whose due cards pass a set number. A fixed number of words would not serve: reading gets faster as the learner grows, so the same amount would be a chore at first and nothing later. Time on screen is recorded, the clock stopped while the window is hidden or out of focus, for study; nothing depends on it.
- How it is counted, as built (12 December 2026). A passage's words are its words and grammar forms where the page marks them: a repeated word each time, a form with several possible uses once; names make none. They average two characters, so 100 words are about thirty of the short sentences of the first week or twenty-three chat lines. The amount is 100 words and a fifth of a word for each word met (introduced or marked known) before the study day began: words met rather than words known, so that a bad day of reviews never shrinks the day's reading, and because history keeps when each word was met. A fifth of a word assumes a pace growing from 20 characters a minute at the start (with every word a tap) to about 220 at 5,000 words, against 500 or so for a native reader; it is a guess, to be set from time on screen once that is recorded. Each earlier day with reading moves it a step of a tenth: down after a day read short of its amount or with more texts skipped than read; up after a day on which a text was begun once the amount was read, so finishing the text that crossed it is not reading on. A day with no reading moves nothing. A sentence read on its own is a text of one sentence. The day is halved when more than 150 cards were due as it began, about 22 minutes of cards at nine seconds each, and stays halved as they are reviewed. What is readable today never limits it while Tatoeba's sentences can fill a day.
- In the first weeks almost no real text is readable: on day 7 the simulated learner knows 57 words and 10 grammar forms, while 6,178 Tatoeba sentences are readable but for one thing (journey). So Reading serves those, with their translations, as built now, the fewest unknowns first but none of fewer than three words and forms (the owner, 13 December 2026: otherwise the first days were mostly one-word sentences), and real texts take over once twenty unread ones hold a stretch of three sentences; Tatoeba sentences fill a day the real texts cannot. The first measure of real texts, day 30, finds about 1,500 stretches of three messages in the library.
- After the day's volume, the Library goes on.
- Later, a learner's own text, pasted in, goes through the same analysis onto the same page.

## Reading and memory

As 013 has it, confirmed by the owner on 5 December:

- Reading alone changes nothing in memory: the app cannot tell a word understood from one skipped.
- A look-up brings due, the next study day, the card of the item the entry shows, and only that: a tap on a form with several taught uses lists them and brings none due. Today every use comes due, which is a fault. "I didn't get this" fails the item's card, as a failed review does, so it is re-taught: the learner has said they did not know it, which a look-up alone does not say. (In core today a miss does no more than a look-up.) A look-up of a known word still brings it due: the learner never sees the link, so it gives no reason to stop looking up.
- A look-up of a word not met yet changes nothing: a learner must never shy away from looking up (the owner, 5 December). The entry offers Learn this instead, for a word the app can teach: one with a translated library sentence where it is the only unknown (004, 009). A word so chosen comes first among the next day's new words, taught as any new word, with the line where it was looked up as a second example. At most three of the day's new words come this way; the rest wait in the order chosen, twenty at most. The first thousand words matter most, so frequency keeps most of each day (the owner): three of ten is room for what a learner wants without the path stalling.
- The entry of a word not met yet also offers I know this, for words picked up from reading or elsewhere. The word is marked known and the mark is checked by a review within three weeks, as other marks are (014); a failed check withdraws it. Without it, a word learned from reading stays red.
- As built (13 December 2026). The entry of a word not met yet shows Learn this and I know this in place of "I didn't get this", which on such a word did nothing. Grammar not met yet shows neither: it is taught in its authored order and placed by its own check (009, 014). Learn this shows only where a translated sentence holds the word with everything else in it known to the learner that day, and never for a word the dictionary lacks, which has no meaning to teach; with twenty words waiting, the entry says so in its place. A chosen word waits for the next study day, then comes ahead of the order, three a day within the ten, in the order chosen; it waits until its card begins, so a word whose page was shown but not yet asked keeps its place in the day. At its meeting the line it was chosen from is shown under the sentence it is met in, unless they are the same. I know this marks the word known by hand: the page shows it known at once, and its review falls due within three weeks (014). Neither can be undone from the entry yet.
- Hovering only shades the ground under the word under the pointer, since underlines say what the learner knows. It shows nothing else and records nothing, so a mouse passing over the page is never a look-up.

## The page

Landscape first. On a phone, the same page in one column, with the entry as a sheet, as the reader is built now; there are no keys and no margin to click, so a tap on a word opens its entry, and the entry holds its line's translation.

- A clean ruled page: the text large, in Mincho, on fine rules. A chat is set as a script, one message per line, its speaker in the margin; prose as paragraphs. Nothing else on the page but the source line, the text and one key.
- The source line: source, date, register, length, licence.
- Colour and lines (the owner, 12 December 2026). Colour shows what each word does, in many inks, and is the default: things and people in black, actions in blue, describing words in orange, grammar in grey; more groups can come, such as names in a colour of their own and grammar by kind. What the learner knows is drawn under the word, so both show at once: nothing when known, a dotted red underline while new (memory under three weeks) or fading, a solid red underline when not known yet. A grammar form that may have more than one use here is weighed by each use's share, as unknowns count it (013): known when the uses the learner knows make up nearly all of it (the retention target, 90%), dotted when they make up less, solid when the learner knows none. Red means only that. Settings can turn the colour off, or colour by what you know instead (black, dark red, red, as the underlines).
- Pitch accent, an idea of the owner's to weigh, not yet decided: a mode drawing each word's pitch as a line over its reading, high where the voice is high, with a mark where it falls. Over the word, so it never takes the underline's place. It needs a pitch source with a fitting licence (v1), readings printed over every word, and care: a word's pitch in the dictionary is not always its pitch in a phrase.
- Lines, added to any colour: word boundaries, a fine grey rule under each word and a little space after it, the red line of what the learner knows in its place where the word is not known (12 December 2026). Off by default; "Show word boundaries" under the source line, or B, turns them on, and the choice is kept as a setting. Later, 008's brackets, showing what a long phrase describes and where it starts; they wait for their numbers, as 008 says.
- Readings over kanji as now: over words not known yet by default. A name is always shown as a name, with its reading, and counts as known (013).
- A look-up is a click, or Enter on the word under the keyboard cursor (← and →). It shows the entry beside the page: spelling, reading, meanings, status, a link to its page, and "I didn't get this" for an item already known.
- A line's translation on request: T, or a click in its margin. Never the whole text at once. Real reading has none, so the translation is for beginners and gets used less as the learner grows. Tatoeba's sentences have theirs; the modern sources have none, and the app calls no paid model (the owner, 5 December). So translations are made ahead, by agents in a session as labels are (Opus at low effort, the best of seven settings compared; `docs/status.md`, Findings), and kept in the pack, beginning with the texts the app offers in the first months to simulated learners of several kinds, an importer among them, chosen again as the curriculum changes. A text is translated whole, line by line, after reading all of it: Japanese leaves out who acts and on whom, and only the conversation says. A sample of each batch is checked against the Japanese by a second model, as labels are (004, 006). A word is taught only with a translated example (009), so translations also decide which words can be taught: a word met only in lines not yet translated waits. A text not yet translated has none; every word's meaning is still a tap away. ND sources never have ours.
- The stretch: a dimension line in the margin spans it, labelled with its length.
- At the end of a text: how far the learner read, then the next text.

## What it changes, once approved

Each with the owner:

- 005: the Library still chooses for the learner; texts read as stretches replace single sentences growing to paragraphs.
- 009: reading offers texts by their readable stretch; the curriculum ranks by the new library, which gave five times the stretches of ten sentences at 1,000 items (Findings), to be measured again with the stricter bar and with only translated sentences able to teach a word.
- 013: the day's reading is a volume in words, sized by what the learner knows and how they read, never by time on screen; reading a text records how far, and how long it was on screen; a look-up brings due only the item its entry shows; "I didn't get this" fails the card; I know this is a mark (014).
- 009: a word the learner chooses with Learn this comes first among new words, at most three a day.
- v1: this replaces its Library section.
- The journey: Reading starts with Tatoeba sentences and moves to real texts as they open.
- The glossary: text, stretch, register (added 5 December).
- The build: a pipeline step per source with its licence, display policy and cleaning (`docs/sources.md`); texts kept as ordered sentences with their register; names kept as spans with their readings; a translation per line, kept in the repository with its model and date.

## Open, for the owner

Nothing. The owner left the remaining calls to us on 5 December; they are made above, to be tried on the owner once they read with the app.
