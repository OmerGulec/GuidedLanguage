# Typing a word into its sentence

Status: built, 27 December 2026. The talk, the plan and what broke it are in `docs/brainstorm/2026-12-27/knowing-a-word/`; the rules are in 004 and 013.

**Why.** The app believed a word was known once its meaning was picked, a few times, from a few, and let it go away for a year or more on that. The owner, 27 December: "typing is more robust", and "the point was we check our understanding via producing". What he does not want is a button that asks how sure he is or when to see a word again: "the holy grail would be you do your duties and the app handles the seams. babysitting the app is what i was complaining about in the first place". On the plan as below: "lets get a move on".

## What the learner meets

- **A word is away two months at most until it was typed right,** and a year at most ever. Below two months nothing changes.
- **At the end of a long interval,** 60 days or more, it is asked twice, in Reviews. First it is typed into its sentence: the sentence of its gap question, the word left out, with the English. Three days later or more it is read, as always. Right both times, it is away for as long as its memory lasts.
- **A word that could not be typed fails nothing.** It is read three days later as it would have been, and typed again at the end of its next two months.
- **A word misread** is a miss as before, and has to be typed again before it goes away for long.
- **Letters turn into kana** as they are typed. A Japanese keyboard works too.
- **Right is the word,** in any spelling and any form, with a wrong ending too (まちて). Where it was another form, the answer shows the one in the sentence.
- **Another word gets one more try.** Where its page says why that word is wrong: "Not that one. 割れる is what the window does." Else: "I'm after another one: よ…", since it may well fit. What the app can't place counts as another word, never as a miss at once.
- **I don't know** shows the answer.

## Rules

- **Thirty a day at most,** the most common first. They count among the day's reviews. The rest wait and keep their date, for 14 days past the date their memory sets; then they are read without being typed, so that no pile grows behind the typing. So a word that lay for months when the learner came is read first, and typed after its next interval.
- **A look-up** brings a word's reading the next day, typed or not.
- **Dates set before stay.** Answers from another app, and those given here before 27 December 2026, get no limit; the next answer does. A word whose page is written later gets the two-month limit from its last answer, so its date can come sooner.
- **A word without a sentence** has only the year's limit: 5,308 words have one. Grammar and the gap question itself have none.
- **A typed answer is an event like any other,** `Reviewed` of the word's `cloze` card, method `typed`, with what was typed, a line for each try. An older version of the app reads it.

## Is it worth its time?

If nearly everybody who can read a word can type it, the question catches nothing. So the first tries are counted, and shown nowhere but on the command line: `uv run python -m api.overview EMAIL` ends with "typed right at the first try: N of M". If 95 of the first 100 are right, it goes.

## What was measured

- **Reviews a day,** for a learner like the owner: 1,415 words, 872 of them due, 8 new words a day, 200 reviews at most (`docs/brainstorm/2026-12-27/typing/load.py`, one simulated learner, who forgets as the scheduler expects). The first day is the same 270 answers with and without typing, misses asked again included, and so are the first eight weeks, within five a day.

| Weeks | Without | With, half typed right | Typed of them |
|---|---|---|---|
| 1 | 239 | 239 | 4 |
| 2 to 8 | 159 to 87 | 164 to 87 | 0 to 1 |
| 9 | 88 | 100 | 13 |
| 10 | 79 | 141 | 30 |
| 11 | 85 | 126 | 12 |
| 12 to 28 | 85 to 110 | 85 to 138 | 0 to 18 |

  Typed right 30 times in 100 in place of 50, the most is 143 (week 28). How often the owner will be right nobody knows.
- **Telling words apart,** over all 3,295 words with a sentence, by script:
  - Their spellings and readings: 10,497 of 10,499 are right (おば for 祖母 and おじ for 祖父 are not).
  - The wrong words their pages name: none of 9,843 passes in kanji, 62 in kana, which sound the same (はし).
  - The 2,000 commonest words that start as the word does: 26 of 238,408 pass, nearly all of them a form of it too, or the same in kana.
  - On a sixth of the words, 96 in 100 of its real forms are right and 93 in 100 of its wrong endings; the others get their second try.
  - The 735 words that came after (4,001 to 5,000): each right as its sentence has it and as that is read, and none of the 2,204 wrong words beside them passes. Nor does any of the 1,571 beside the 524 of the N5 to N3 lists (28 December), and those are right too.
- **Tried in Edge on 1 January 2027,** at a phone's size and a desktop's, by the walkthrough's scene and by hand. Esc is I don't know there, and while a word is typed no letter is the key of anything else. Not tried: a phone's own keyboard.

## Left out

A word's several meanings, words mixed up with each other, and how well a word is known on You: still on paper (the plan).
