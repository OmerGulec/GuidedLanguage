# Learning words

Status: draft, 26 December 2026. The owner likes the drawing; nothing here is in the app yet, and no decision has been changed for it.

## Why

The owner, 26 December: "our vocab learning system is plainly inferior to renshuu. so i dont even want to use our app currently. that is not a good sign."
Today a new word has a page with its reading, meaning and one sentence, and then one kind of card, seen and marked by the learner: Pass or Fail.

What the owner values in Renshuu:
- "the most useful part of renshuu are the vectors. i do go a bit overboard with them and i havent been able to ascertain what is the sweetspot". They run four: Kanji to Kana, Kana to Kanji,
  Japanese to Meaning, Meaning to Japanese; sentence questions on; 7 new words a day.
- The choices stay hidden: "i have to answer in my head first".
- They named a picture and a mnemonic for the word; then, on our drawing: "thats pretty good i think. pitch accent would be good to have."

## The design, as drawn

`docs/brainstorm/2026-12-26/word-round.html` (opens by itself; Enter, 1 to 4, d, g):

1. **New word:** the word, its reading with the pitch accent drawn over it, its meaning, a line to remember it by, its kanji through words already known, a real sentence, and
   the words it is mixed up with, if any.
2. **Kanji to reading and meaning,** one card, two picks. "Answer in your head first", then Show choices.
3. **Meaning to Japanese:** a real sentence with a gap and its English; which word goes in.
4. **After each answer** the whole entry. The app marks the pick; "I guessed" turns a right one into a miss.
5. **Missed a lot:** the word is set beside its relatives with what tells them apart, then asked against them from its kana.

Two ways to ask every word, more only for words that keep being missed. A right answer one way should put off the other, or two cards a word double the reviews.
The app could also keep which wrong answer was picked and ask that pair again: it needs no model and learns this learner's own mix-ups.

## What the owner's history says

From their Renshuu answers, 27,529 reviews (in `data/users.sqlite`; without Kana to Kanji, which the import leaves out):
- Asked from its meaning for the first time, a word was right 81% of the time if its kanji side was last right, 63% if not; 86% over all practice. Knowing it one way gives most of the other.
- Shown in kanji 79% right, in kana 87%, from the meaning 86%.
- A tenth of the cards make 48% of the misses. Of the 45 words missed most about five could be drawn, so pictures will not save them.
- Two-kanji words that share a kanji with many learned words go better, not worse. Yet from the meaning, when a word is missed one sharing its kanji is missed the same day 29% of
  the time, against 21% for an unrelated one. So: lead with the kanji already known from another word, and warn of a mix-up only for a real pair.
- Learning relatives within three weeks of each other made no difference.

## Making the content ahead of time

No model runs in the app, so hooks, mix-ups and trick questions are written once and checked. Two trials, both playable, both waiting for the owner to say which hooks stick:

| | 50 most missed words | 50 ordinary words, lean |
|---|---|---|
| Folder in `docs/brainstorm/2026-12-26/` | `trial/` (`trial.html`) | `lean/` (`lean.html`) |
| Written by Claude | everything | a hook a word, a card a kanji, extra lines for slippery words only |
| Agents' tokens | 360,000 | 170,000 |
| Faults found by the checker | 34 | 10 |
| Trick questions answered blind | 50 of 50, no second answer accepted | 46 of 46, the same |

The lean way is the one for a large run. Its steps, from `server/`, each `uv run python` with the script's path:
1. `material.py list` writes the 1,000 commonest words. An agent named the slippery ones, 205: `slippery.tsv`, done for all 1,000.
2. `material.py words` takes the words and chooses, by rule, sentences, wrong readings, wrong meanings and the options of the gap question. For a run it must take the next words in place of an even sample,
   and leave out words done.
3. An agent writes `written.json` from `brief.md` and `words.md`.
4. `build.py` joins them, names faults, and writes `questions.md`, `review.md` and the page.
5. A new agent answers `questions.md` blind, then checks `review.md`. It can't be dropped: 6 of the 10 faults were "wrong" meanings the rule took that were right. Corrections go into `written.json`.

1,000 words are about 70 points of a 5-hour limit in agents, reckoned from what the lessons cost, and less as kanji cards are reused (the 1,000 use about 650 different kanji).

## Where the rest could come from

- **Pitch accent:** already in UniDic, which the analyser uses (`aType`): 85% of the 6,000 commonest words have it. A verb read alone in kana can take another verb's (かける).
- **Sound:** none yet. WaniKani's old recordings are said to be open under CC BY-SA 4.0 (their announcement; the repository was not opened). Renshuu's API gives no sound.
- **Pictures:** Renshuu's API gives links, but no terms for reusing them were found, and this repository is public: ask its developer first. Free sets exist for things that can be
  drawn (OpenMoji, Mulberry). The entries name a drawing where one would work.
- **Mnemonics:** not in Renshuu's API as documented (a word has an unexplained `notes`). We write our own.

## Next

The order, proposed to the owner, who said ok:
1. The owner plays both trials and says which hooks stick, best a day apart.
2. Build it into the app, with the 100 words there are, so that a change to the page doesn't mean writing 1,000 words again.
3. Then the lean run for the 1,000 commonest words.

What building it touches, to be put to the owner in plain words first: 004 (meaning to Japanese is a typed cloze for the Complete goal only; answers are marked by the learner; Grading) and
013 (what a right answer one way does for the other card). Simulate the reviews a day with two cards a word before settling how many new words a day.

Still open: whether hooks are for every word or only for those that get missed; sound; pictures.
