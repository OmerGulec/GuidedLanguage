# Today, and adding words

Status: a proposal, 28 December 2026. Not agreed, and nothing of it is built: the owner judges the pictures first. Drawn in `docs/brainstorm/2026-12-28/today/`.

**Why.** The owner, 28 December: "the Today page we have is very barebones. we can do more probably"; of Renshuu, "you can click those green numbers to see a list. and i like how the cards look"; and "what about words that are not in the 6k? like if the user wants to mine words. how do we handle that?"

Today stays the only guide (005): it says what to do, in order, and one key does it. What is added says what is behind each number and what the day's work changed. A learner who only presses Continue loses nothing.

## Today

1. **Every number that counts things opens them.** The name of a step still starts it; its number opens the list, as numbers do in the Dictionary. On a laptop the list stands beside the day, on a phone it has a page and Back. Reading's number is an amount and opens nothing.
2. **The lists are cards:** the word large, its reading over it with the pitch line where its page has one, its meaning, and its last ten answers, ○ or ×. A card opens the item's page, with its sentences.
3. **Reviews still to come show the word alone.** A meaning read here would be remembered a few minutes later in the review, and the app would take that for recall over weeks and send the word away too long. Words whose question asks for the word itself are counted and not named. Once answered, a card shows everything.
4. **What was missed today** has its own number. Each card says what was picked instead and, where the word's page tells the two apart, how.
5. **New today** is what a laptop shows beside the day until the new words are met, then what was missed. A phone shows the first three of the same under the day.
6. **What the day changed:** words known, grammar known, and sentences in the library in which everything is known, each with what today added once there is something to add. Known is the Dictionary's Known.
7. **Reviews past the day's limit** are said in a line, so that a pile is seen to shrink.
8. **When Reading is next,** its first line stands under it.
9. **At the end:** Done for today, and what tomorrow brings.

## Adding a word

1. **Any word of the dictionary can be learned,** 219,574 with a meaning. Now only one that a translated sentence of ours shows as the only unknown can.
2. **It is found where words are found:** the Dictionary's search, which Today links to, or a tap on a word in the Library. The search also takes a whole sentence, pasted, and lists its words with how each stands. A word opened from there brings the sentence along.
3. **One press, Learn this.** The rest can be left alone: which of the dictionary's meanings it had there (the first, unless another is picked), and where it is from. Don't learn this takes it back until its page has come up.
4. **Three a day, first among the new words,** in the order added, as now. The limit of twenty waiting goes: the list is there to see, and a word can be taken off it. How many a day becomes a setting beside the others in You.
5. **A word with one of our pages** is learned like any other.
6. **A word without one** has a page from the dictionary, with the learner's sentence and any of ours. It is asked by typing how it is read, which the app marks; then the meaning shows, and the learner marks that. A wrong reading is a miss. No wrong answers have to be written for it. A word in kana is asked its meaning alone. The same question serves every word without a page, not only added ones.
7. **Its page comes with the next run.** A command lists the words added and not written, for whoever starts one. Sentences stay on the learner's machine: the repository is public.
8. **A word the dictionary lacks** can't be added. Where it is two words written as one, the search takes it apart and each can be. In our own library 5,234 words are in no dictionary, in 19,271 of 704,287 sentences, most of them brands.

## What it changes in the decisions

- **005, Today:** the numbers' lists, what the day changed, the line on words added.
- **009, Learn this and Hard edges:** any word with a meaning, no limit on how many wait, and a word added needs no sentence from our library.
- **004, Grading:** a word without a page is asked by typing its reading, then marked by the learner for its meaning.
- **013, Events and Settings:** `Chosen` may carry the learner's own sentence, where it is from and which meaning; its passage may be none; words added a day is a setting of the learner's.
- **`docs/reading.md`, `docs/dictionary.md`, v1:** where they say when Learn this is offered.

## What it takes

Nothing here needs a model at runtime, a new dependency or a new pack.

- **Today and its lists:** no change to `core/`. The plan, the last ten answers and each item's standing are there already. What was picked is in the stored answers, which nothing reads yet. What the day changed needs the learner's state as it was this morning, derived once a day and kept. New on the web: the cards, the lists, and Steps with its two links.
- **Adding a word:** a small change to `core/`, the one event and which words may be new. The search skips punctuation and what it can't place, where it now gives up on the whole; the two buttons of an unmet word; the typed reading, with the typing box there is.

## Left out

- **A list for Reading.** 191 words are not 191 things. The text is picked once the reviews are done, since they change what can be read, so in the morning there is nothing true to show.
- **How long the day takes.** Useful to somebody with twenty minutes, but we have only a guess of nine seconds a card. Later, from the learner's own answers.
- **Streaks, levels, points, challenges.** They reward opening the app, not Japanese.
- **Counts of fading and missed words.** The Dictionary's front has them.
- **A graph of days.** It belongs to You, where v1 has it.
- **Pictures of words, and sound.** There are none.
- **Writing in a word the dictionary lacks.** It would need ids, a reading and a meaning of the learner's own.
- **Reading a pasted text in the Library.** Agreed for later on 24 December; this takes a sentence at a time.

## Not known

- How well a pasted sentence comes apart: the analyser was not run on any for this.
- How often a page can say why a pick was wrong: of 4,823, 1,212 tell the word from another, and 574 of the 12,047 wrong words in gap questions have a reason.
- How long the morning's state takes to derive for a history of 29,000 answers.
