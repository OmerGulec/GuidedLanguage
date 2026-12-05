# Reading

Status: right in outline for the owner (5 December 2026), waiting for a fresh agent's critique. Once approved it replaces the Library section of `docs/v1.md`. The page is drawn on the design canvas, row R (https://claude.ai/artifact/7R6Yo7NbUwATNX2XHguPyE): a real chat coloured by what a simulated learner knows on day 91.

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
- Native and clean is the bar, not the subject (the owner, 5 December: rough or adult language is no reason to leave a text out). A text is left out when it is translated, split or transcribed by machine, garbled, or not running text (lists, headings, tables). Each source's cleaning (`docs/sources.md`) is checked on a sample read by agents in-session before the source enters the pack; the share of words the analyser cannot link to the dictionary is a further sign of garbled text. On the page, This reads wrong takes a text out of the library.
- The forum and the visual novels stay, labelled by register (net slang; stylised character voices), and take a smaller share of what the app picks (the owner, 5 December: learners are not shielded from real Japanese).
- Each source keeps its licence and display policy (001). A source that forbids changes (ND) is shown whole, with colour and readings over it, but never with our translation.
- Conversation comes first, because it opens first: 82% of the content words in 名大 are among the 1,000 commonest of all the sources pooled, against 51% in Wikipedia (`docs/status.md`, Findings).

## The unit: the longest stretch the learner can read

What a learner reads is a stretch: consecutive sentences of one text that they can read now. Readable means 95% of its words and grammar forms known, a fading word counting by its value, names and numbers counting as known. A sentence of fewer than three words and forms (はい) neither breaks a stretch nor lengthens it.

Why 95%: studies of reading in a second language put adequate comprehension at about 95% of words known when the reader has help, and 98% when reading alone. The page gives help on a tap. This is our call, to be tested on the owner once they read with it.

A stretch grows from a few chat messages in the first month to a page of chat by about month six and pages of prose around month nine (simulated; Findings). Its length is the progress the learner sees: "10 messages in a row", later "two pages".

Measured for the canvas: the simulator's three-month learner on 3,000 chats from RealPersonaChat. 506 give a stretch of three messages or more, 100 of five or more, 4 of ten or more; the longest is 14. The canvas shows one of the four (no. 13996, two students on staying up late and classes going online). Ten messages in a row are readable; then come words such as 対面 (in person), which no Tatoeba sentence holds, so the current curriculum never teaches it.

## What the app offers

Proposed; the owner was unsure (5 December), except that the day's reading is a volume (the owner). The owner accepted about ten minutes a day to try; it may be too much in the first weeks, which the first learners will show.

- The app picks the next text: the one with the longest readable stretch for this learner among texts not yet read, taking sources and registers in turn so that no one source fills the day (009's source cap).
- A text opens at its beginning, its stretch marked in the margin. A long text opens at the paragraph where its stretch starts.
- Another text skips to the next pick, at no cost.
- Today's reading is a volume of text, counted in words as the app counts them (each word and grammar form), filled with as many texts as it takes: a beginner reads many short exchanges, a later learner a few long texts. A text in progress is finished to the end of its page.
- The volume is what the learner reads in about ten minutes at their own pace, measured from their reading: the time from a page's opening to its turn, a page left open counting at most twice the learner's usual time. Until there is enough to measure, 100 words. A fixed number of words would not serve: reading gets faster as the learner grows, so the same amount would be a chore at first and nothing later.
- After the day's volume, the Library goes on.
- Later, a learner's own text, pasted in, goes through the same analysis onto the same page.

## Reading and memory

As 013 has it, confirmed by the owner on 5 December:

- Reading alone changes nothing in memory: the app cannot tell a word understood from one skipped.
- A look-up brings the item's card due the next study day; "I didn't get this" is a miss.
- A look-up of a word not met yet changes nothing: a learner must never shy away from looking up (the owner, 5 December). The entry offers Learn this instead. A word so chosen comes first among the next day's new words, taught with the line where it was looked up; at most three of the day's new words come this way, the rest wait in the order chosen. The first thousand words matter most, so frequency keeps most of each day (the owner); three of ten is our proposal.
- Hovering only underlines the word under the pointer. It shows nothing else and records nothing, so a mouse passing over the page is never a look-up.

## The page

Landscape first. On a phone, the same page in one column, with the entry as a sheet, as the reader is built now.

- A clean ruled page: the text large, in Mincho, on fine rules. A chat is set as a script, one message per line, its speaker in the margin; prose as paragraphs. Nothing else on the page but the source line, the text and one key.
- The source line: source, date, register, length, licence.
- Colour. The page is black ink, so colour always means one thing. One colour at a time, chosen in settings or with the keys 1 to 3:
  1. What you know, the default: black when known; dark red while new (memory under three weeks) or fading; red and underlined when not known yet. As the learner learns, the text turns from red to black.
  2. What each word does: things and people in black, actions in blue, describing words in orange, grammar in grey. Accepted by the owner for now; more groups can come later, such as names in a colour of their own and grammar by kind.
  3. None.
- Lines, added to any colour: word boundaries, a fine rule under each word (key B). Later, 008's brackets, showing what a long phrase describes and where it starts; they wait for their numbers, as 008 says.
- Readings over kanji as now: over words not known yet by default. A name is always shown as a name, with its reading, and counts as known (013).
- A look-up is a click, or Enter on the word under the keyboard cursor (← and →). It shows the entry beside the page: spelling, reading, meanings, status, a link to its page, and "I didn't get this" for an item already known.
- A line's translation on request: T, or a click in its margin. Never the whole text at once. Real reading has none, so the translation is for beginners and gets used less as the learner grows. Tatoeba's sentences have theirs; the modern sources have none, and the app calls no paid model (the owner, 5 December). So translations are made ahead, by agents in a session as labels are, and kept in the pack, beginning with the texts the app offers in the first months: it gives every learner its most readable texts, so beginners meet the same ones. A text is translated whole, line by line, after reading all of it: Japanese leaves out who acts and on whom, and only the conversation says. A text not yet translated has none; every word's meaning is still a tap away. ND sources never have ours.
- The stretch: a dimension line in the margin spans it, labelled with its length.
- At the end of a text: how far the learner read, then the next text.

## What it changes, once approved

Each with the owner:

- 005: the Library still chooses for the learner; texts read as stretches replace single sentences growing to paragraphs.
- 009: reading offers texts by their readable stretch; the curriculum ranks by the new library, which gave five times the stretches of ten sentences at 1,000 items (Findings).
- 013: the day's reading is a volume in words, sized by the learner's pace; reading a text records how far, and how long it took.
- 009: a word the learner chooses with Learn this comes first among new words, at most three a day.
- v1: this replaces its Library section.
- The glossary: text, stretch, register.
- The build: a pipeline step per source with its licence, display policy and cleaning (`docs/sources.md`); texts kept as ordered sentences with their register; names kept as spans with their readings; a translation per line, kept in the repository with its model and date.

## Open, for the owner

- Which model translates, once two or three compare on the same texts.
- Learn this: at most three of the day's new words.
