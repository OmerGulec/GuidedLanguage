# Today, and adding words

Status: a proposal, 28 December 2026. Not agreed, and nothing of it is built: the owner judges the pictures first. Drawn in `docs/brainstorm/2026-12-28/today/`, and looked over by one fresh reader (`review.md` there).

**Why.** The owner, 28 December: "the Today page we have is very barebones. we can do more probably"; of Renshuu, "you can click those green numbers to see a list. and i like how the cards look"; and "what about words that are not in the 6k? like if the user wants to mine words. how do we handle that?"

Today stays the only guide (005): it says what to do, in order, and one key does it. What is added says what is behind each number and what the day's work changed. A learner who only presses Continue loses nothing.

## Today

1. **Every number that counts things opens them.** The name of a step still starts it; its number opens the list, as numbers do in the Dictionary. On a laptop the list stands beside the day, on a phone it has a page and Back. Reading's number is an amount and opens nothing.
2. **The lists are cards:** the word large, its reading over it with the pitch line where its page has one, its meaning, and its last ten answers, ○ or ×. A card opens the item's page, with its sentences.
3. **Reviews still to come show the word alone, and open nothing.** A meaning read here would be remembered a few minutes later in the review, and the app would take that for recall over weeks and send the word away for too long. Words whose question asks for the word itself are counted and not named. Once answered, a card shows everything and opens.
4. **What was missed today** has its own number, by the first answer of the day, since a miss is asked again until it is right. Each card says what was picked instead, and how the two differ where the word's page says so; or that the learner guessed, or didn't know.
5. **New today** is what a laptop shows beside the day until the new words are met, then what was missed. A phone shows the first three of the same under the day.
6. **How the learner stands:** Known and Fading, as the Dictionary counts them. Once something is answered, under Known, how many came back today and how many are new. Reviews keep words more than they add them, so the two are told apart.
7. **When Reading is next,** its first line stands under it.
8. **At the end:** Done for today, and what tomorrow brings.

## Adding a word

1. **Any word of the dictionary can be learned,** 219,574 with a meaning. Now only one that a translated sentence of ours shows as the only unknown can.
2. **It is found where words are found:** the Dictionary's search, which Today links to, or a tap on a word in the Library. The search also takes a whole sentence, pasted, and lists its words with how each stands. A word opened from there brings the sentence along, and is learned as it is spelled there.
3. **One press, Learn this.** The rest can be left alone: which of the dictionary's meanings it had there, asked only of a word with several (5,406 of the 18,336 common words without a page), and where it is from. Until a meaning is picked, the word is taught with all of them: the first is often another one, as with 結界.
4. **Don't learn this** takes it back until its first question is answered, on its page in New too, where a mistake is noticed.
5. **Three a day, first among the new words,** in the order added, as now. The limit of twenty waiting goes: the list is there to see. How many a day becomes a setting beside the others in You.
6. **Words you added** is a list of its own that lasts, those to come and those learned, each with its sentence and where it is from.
7. **A word with one of our pages** is learned like any other.
8. **A word without one** has a page from the dictionary, with the learner's sentence and any of ours. Its question asks for both, the meaning and the reading; the reading is typed and marked by the app, then the meaning shows and the learner marks that. No wrong answers have to be written for it. What is no reading, or the reading of another word spelled alike, gets one more try; another wrong reading is a miss, and Undo takes back a slip. A word in kana is asked its meaning alone. The same question serves every word without a page, not only added ones.
9. **In a pile of reviews an added word comes first,** not last, as its place among our texts' words would have it.
10. **Its page comes with the next run.** A command lists the words added and not written, with the meaning picked, for whoever starts one. Sentences stay on the learner's machine: the repository is public.
11. **A word the dictionary lacks** can't be added, and the search says so. Where it is two words written as one, the search takes it apart and each can be. In our own library 5,234 words are in no dictionary, in 19,271 of 704,287 sentences (13 December), the commonest of them brands.

## What it changes in the decisions

- **005, Today:** the numbers' lists, how the learner stands, words added.
- **009, Learn this, Hard edges and Overdue reviews:** any word with a meaning, no limit on how many wait, no need of a sentence from our library, and added words first in a pile.
- **004, Grading:** a word without a page is asked by typing its reading, then marked by the learner for its meaning.
- **013, Events and Settings:** `Chosen` may carry the learner's own sentence, the spelling met, the meaning and where it is from; its passage may be none; words added a day is a setting of the learner's.
- **`docs/reading.md`, `docs/dictionary.md`, v1:** where they say when Learn this is offered.

## What it takes

Nothing here needs a model at runtime, a new dependency or a new pack.

- **Today and its lists:** no change to `core/`. The plan, the last ten answers and each item's standing are there already. What was picked is in the stored answers, which nothing reads yet. What came back needs the learner's state as it was this morning, derived once a day and kept. New on the web: the cards, the lists, and Steps with its two links.
- **Adding a word:** the larger part, with four changes to `core/`: what `Chosen` holds, which words may be new and in which spelling, their place among overdue reviews, and taking one back. Beside it: a search that skips punctuation and what it can't place, where it now gives up on the whole; the meaning and the sentence on a word's page; the typed reading, with the typing box there is; the lasting list; the command for the next run.

## Left out

- **A list for Reading.** 191 words are not 191 things. The text is picked once the reviews are done, since they change what can be read, so in the morning there is nothing true to show.
- **How long the day takes.** Useful to somebody with twenty minutes, but we have only a guess of nine seconds a card. Later, from the learner's own answers.
- **How many sentences the learner knows all of.** Drawn first, then dropped: tried on the library, a learner with the 16 commonest words had more of them (639) than one with 238 words from all over (489).
- **How many reviews wait past the day's limit.** Fading says it.
- **Streaks, levels, points, challenges.** They reward opening the app, not Japanese.
- **A graph of days.** It belongs to You, where v1 has it.
- **Pictures of words, and sound.** There are none.
- **Writing in a word the dictionary lacks.** It would need ids, a reading and a meaning of the learner's own.
- **Reading a pasted text in the Library.** Agreed for later on 24 December; this takes a sentence at a time.

## Not known

- How well a pasted sentence comes apart: the analyser was not run on any for this.
- Getting a word off a console's screen, where nothing can be copied: a phone's camera can copy text from a picture, which can then be pasted. Not tried.
- How often a page can say why a pick was wrong: of 4,823, 1,212 tell the word from another, and 574 of the 12,047 wrong words in gap questions have a reason.
- How long the morning's state takes to derive from a history of 29,000 answers.
