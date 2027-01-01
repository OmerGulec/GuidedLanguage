# Today, and adding words

Status: agreed by the owner on 30 December 2026. Both halves were built that day (As built, below). Drawn first in `docs/brainstorm/2026-12-28/today/`, and looked over by one fresh reader (`review.md` there).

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
8. **A word without one** has a page from the dictionary, with the learner's sentence and any of ours. Its question asks for both, the meaning and the reading; the reading is typed and marked by the app, then the meaning shows and the learner marks that. No wrong answers have to be written for it. What is no reading, or the reading of another word spelled alike, gets one more try; another wrong reading is a miss. Where the word is one people write in kana, and its kanji is nearly always read as another word, that other reading is right: かれの for 彼の, which is あの here. The answer says which word was meant, and the learner marks the meaning. Undo takes back a slip. A word in kana is asked its meaning alone. The same question serves every word without a page, not only added ones.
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

## As built

Today, 30 December 2026. No change to `core/`, no new dependency, no new pack, no new kind of event. A fresh reader held it against this page; what they found right is in it.

- **Where things are:** `api/work.py` is the day's work, left and done, as lists, so that each number is a list's length; `api/today.py` the cards and what is sent; `web/src/features/today/` the screens. New primitives: `Count`, a number that opens its list, which `Steps` and `Tally` use too, and `Cards`.
- **This morning's state is not derived a second time.** The history is replayed in two parts, up to the day's start and from there, and the first is kept (`api/learners.py`).
- **Time to open,** on a copy of the owner's history (29,000 answers) on the laptop: 0.28 s, and 3.1 s the first time after the server starts. It was 0.46 s and 3.7 s: what the learner could read in every passage was worked out each time and not used; now it is worked out where it is asked for.
- **Covered in every list,** Known and Fading too, is whatever the reviews may still ask today. That is more than the reviews' own number: an answer lets the word's other spelling wait, and the next word past the day's limit takes the place. The known words that New asks in another spelling (009) are covered too, since how that is read is the whole question.
- **A word asked in two spellings the same day** (きく and 聞く, common in an imported history) is shown once, in the one that comes first, and the rest are counted: side by side, the one tells how the other is read.
- **Missed today** is of all three steps, and each step says how many were its own. A word typed wrong is not among them, since the app says "This isn't a fail" and nothing asks it again. "I didn't get this" in a text counts, and says so.
- **Why a pick was wrong:** what the word's page says of the two words first, then what is said of that choice in the gap question, which is about its sentence.
- **Back today and new today** open their lists as well, the words and the grammar apart. Back is what was Fading or Missed last time this morning and is Known now; new is what was first met or asked today. A word only marked known is in Known and in neither.
- **The first line of the next reading** comes a moment after the rest, since finding the next text takes over a second on the laptop.
- **The first answer to a word marked known** counts among the reviews done; before, it was counted nowhere.
- **New's count of what was met** takes in what was asked today for the first time, also where its page was read the day before, so that it ends on the number the day began with (1 January 2027).
- **When what was missed has the day's new places,** New says so under "None today": words marked known and missed are taught again out of the new budget (009). Each takes one place. It took two from its answer until its page was read, so that New fell by two and rose by one; mended in `core/plan.py`.
- **Tests:** `tests/test_today.py`, on simulated learners, and a scene in the walkthrough (`today`). The sentences on the screens have no test of their own.

### Adding a word

30 December 2026. Four changes to `core/`, as named above, and one kind of event more, `Unchosen`: a server from before can't read it, so go back to one only with a copy of the database from before. What the owner's database held gives the same screens as before, compared on a copy for that day and 1, 30 and 200 days on.

- **A pasted sentence** is taken apart by `Lookup.in_sentence`. It says what in it is in no dictionary, and a katakana name is one such thing, not the words it happens to hold (ガン and ダル). Seven sentences like those of games came apart as they should. Against the library's own labels, on 2,000 sentences: 2% of the words listed are not the library's word there, and 7% of the sentences have one. What comes apart whole, 勉強した or 古い廃墟, is told as before, with its grammar; nothing half typed is a sentence.
- **Two words written alike** (辛い, からい and つらい) are both listed, for the learner to say which.
- **Each is written as the sentence has it, with how it is read,** also one that is listed in kana or that the learner knows in another spelling: からい was listed as 辛い with no reading, and 町 as 街.
- **Of words that sound alike, one the library never uses is not listed** while it uses another: どう was "whoa", said to a horse, and ラーメン a rigid frame.
- **The sentence travels in the address** of the word's page (`?sentence=`), so that a reload and Back keep it. It is sent to the server only once the learner presses Learn this.
- **The spelling:** a word is learned as the sentence spells it, else as the page shows it.
- **Until a meaning is picked,** all of them stand alike under "One of these". On a list, a word of each.
- **A right reading** is any the dictionary gives the word, to the kana. `tanni` is たんい too, since a Japanese keyboard takes it so; たに for it is "nearly", and gets the other try.
- **A word taken back** does not come by itself the same day, though it may be among the most common; it comes in its turn after that.
- **The meaning picked is kept in the dictionary's words,** not by its number, so that a newer dictionary can't change it silently: put otherwise there, it is to be picked again.
- **The server no longer prints the address of each request,** since a sentence looked up is in it. The browser's own history has it, as it has any search.
- **What is told of a word later** (its meaning, where it is from) is told by the same event, whole.
- **Words chosen in the Library** are words added too, with the line they were chosen from shown when they are met, as before.
- **`uv run python -m api.added_words`** lists the words added that have no page, with their spelling, reading and meaning, for whoever writes the next ones. No sentence, no source and no email is in it.
- **A line of one word** (結界だ, 食べた。) is kept with it as its sentence. With no mark at its end, 古かった or 静かな is a form of a word, and only looked up.
- **A paste of more than 200 letters** stays in the field whole, with how long it is and that 200 is the most. It was cut there without a word.
- **Not done:** a second sentence for a word already added; a word typed into the learner's own sentence before it is away for long, which needs a gap question (013), so it is away for as long as its memory lasts.
- **Tests:** `tests/test_adding.py`, on a pack with words the library lacks; those of the choice in `test_state.py` and `test_plan.py`; a scene in the walkthrough (`adding a word`).

### Looked over

30 December 2026, on a cloud machine with the full library but no browser: the compiled app in jsdom, against the real server, with its screens drawn by WeasyPrint. The steps of the scenes `today`, `adding a word`, `typing`, the Library's first and `learn this` were gone through by a script, and a whole day to its end as the third-day learner and as the importer; every number held against its list. Four faults, all in adding a word, are mended: the two above, and the word in the learner's sentence, which was marked by its first kanji alone where another kanji follows (辛い過去), and not at all in 結界魔法.

Only a real browser can show scrolling, Back finding its place, touch, and the layout to the pixel. The scenes themselves were run only on the test pack, in Edge.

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

- Getting a word off a console's screen, where nothing can be copied: a phone's camera can copy text from a picture, which can then be pasted. Not tried.
- How often a page can say why a pick was wrong: of 4,823, 1,212 tell the word from another, and 574 of the 12,047 wrong words in gap questions have a reason.
