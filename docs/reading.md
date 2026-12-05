# Reading

Status: draft for the owner, 5 December 2026. Once approved it replaces the Library section of `docs/v1.md`. The page is drawn on the design canvas, row R (https://claude.ai/artifact/7R6Yo7NbUwATNX2XHguPyE): a real chat coloured by what a simulated learner knows on day 91.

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
- Each source keeps its licence and display policy (001). A source that forbids changes (ND) is shown whole, with colour and readings over it, but never with our translation.
- Conversation comes first, because it opens first: 82% of the content words in 名大 are among the 1,000 commonest of all the sources pooled, against 51% in Wikipedia (`docs/status.md`, Findings).

## The unit: the longest stretch the learner can read

What a learner reads is a stretch: consecutive sentences of one text that they can read now. Readable means 95% of its words and grammar forms known, a fading word counting by its value, names and numbers counting as known. A sentence of fewer than three words and forms (はい) neither breaks a stretch nor lengthens it.

Why 95%: studies of reading in a second language put adequate comprehension at about 95% of words known when the reader has help, and 98% when reading alone. The page gives help on a tap. This is our call, to be tested on the owner once they read with it.

A stretch grows from a few chat messages in the first month to a page of chat by about month six and pages of prose around month nine (simulated; Findings). Its length is the progress the learner sees: "10 messages in a row", later "two pages".

Measured for the canvas: the simulator's three-month learner on 3,000 chats from RealPersonaChat. 506 give a stretch of three messages or more, 100 of five or more, 4 of ten or more; the longest is 14. The canvas shows one of the four (no. 13996, two students on staying up late and classes going online). Ten messages in a row are readable; then come words such as 対面 (in person), which no Tatoeba sentence holds, so the current curriculum never teaches it.

## What the app offers

Proposed; the owner was unsure (5 December).

- The app picks the next text: the one with the longest readable stretch for this learner among texts not yet read, taking sources and registers in turn so that no one source fills the day (009's source cap).
- A text opens at its beginning, its stretch marked in the margin. A long text opens at the paragraph where its stretch starts.
- Another text skips to the next pick, at no cost.
- Today's reading is three texts, each read as far as the learner can, up to a page. It grows by itself: in the first month a text is a few chat messages; by month nine it is a page. After three, the Library goes on.
- Later, a learner's own text, pasted in, goes through the same analysis onto the same page.

## Reading and memory

As 013 has it, confirmed by the owner on 5 December:

- Reading alone changes nothing in memory: the app cannot tell a word understood from one skipped.
- A look-up brings the item's card due the next study day; "I didn't get this" is a miss.
- Hovering only underlines the word under the pointer. It shows nothing else and records nothing, so a mouse passing over the page is never a look-up.

## The page

Landscape first. On a phone, the same page in one column, with the entry as a sheet, as the reader is built now.

- A clean ruled page: the text large, in Mincho, on fine rules. A chat is set as a script, one message per line, its speaker in the margin; prose as paragraphs. Nothing else on the page but the source line, the text and one key.
- The source line: source, date, register, length, licence.
- Colour. The page is black ink, so colour always means one thing. One colour at a time, chosen in settings or with the keys 1 to 3:
  1. What you know, the default: black when known; dark red while new (memory under three weeks) or fading; red and underlined when not known yet. As the learner learns, the text turns from red to black.
  2. What each word does: things and people in black, actions in blue, describing words in orange, grammar in grey.
  3. None.
- Lines, added to any colour: word boundaries, a fine rule under each word (key B). Later, 008's brackets, showing what a long phrase describes and where it starts; they wait for their numbers, as 008 says.
- Readings over kanji as now: over words not known yet by default. A name is always shown as a name, with its reading, and counts as known (013).
- A look-up is a click, or Enter on the word under the keyboard cursor (← and →). It shows the entry beside the page: spelling, reading, meanings, status, a link to its page, and "I didn't get this" for an item already known.
- A line's translation on request: T, or a click in its margin. Never the whole text at once.
- The stretch: a dimension line in the margin spans it, labelled with its length.
- At the end of a text: how far the learner read, then the next text.

## What it changes, once approved

Each with the owner:

- 005: the Library still chooses for the learner; texts read as stretches replace single sentences growing to paragraphs.
- 009: reading offers texts by their readable stretch; the curriculum ranks by the new library, which gave five times the stretches of ten sentences at 1,000 items (Findings).
- 013: the day's reading is a number of texts, each read as far as the learner can; reading a text records how far.
- v1: this replaces its Library section.
- The glossary: text, stretch, register.
- The build: a pipeline step per source with its licence, display policy and cleaning (`docs/sources.md`); texts kept as ordered sentences with their register; names kept as spans with their readings.

## Open, for the owner

- Workload: three texts a day, each up to a page. Right for the teenager of the journey?
- Translations: the modern sources have none. Ours would come from the model pass (the paid API, waiting for the owner) or, to start, from agents in-session; ND sources cannot have them.
- A word not met yet that the learner looks up changes nothing today, since it has no card to make due. Should it come sooner among the new words? A change to 009, to be tried in the simulator first.
- The second colour: its four groups and their names.
- For a teenage learner: the forum and the visual novels need a filter stricter than their own, or should stay out.
