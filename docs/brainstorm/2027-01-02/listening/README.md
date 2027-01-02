# Listening: the figures behind the plan

The plan is `docs/listening.md`. Made on 2 January 2027 on the library of 27 December, with today's English laid over it (571,692 sentences with English): the packages that compile a new one were not installed that night. The corrected words, numbers and newest lessons of the last week are therefore missing, which moves counts a little and no conclusion.

## A year with and without cards by ear

`year.py`, the simulator of `server/sim`, with the two learners of `docs/brainstorm/2026-12-31/beginner/common.py` and today's settings. Means of the last 30 days. The review scheduler (fsrs) was not installed either, so a stand-in from its published formulas took its place; the beginner comes to 157 cards a day after a year where `docs/beginner.md` has 169. Compare the columns with each other, not with that page. "By ear" is the goal Listener as `core/` has it: one `listen` card for each word, after its `gap` card. Listening passages were left out of both.

| Learner | Day | Cards a day | With cards by ear | of them by ear | Days of 30 with reviews full | Words of reading set a day | With cards by ear |
|---|---|---|---|---|---|---|---|
| beginner | 30 | 67 | 68 | 8 | 0, 0 | 156 | 156 |
| beginner | 90 | 97 | 119 | 27 | 0, 0 | 278 | 200 |
| beginner | 180 | 119 | 142 | 31 | 0, 0 | 384 | 233 |
| beginner | 270 | 142 | 166 | 29 | 0, 2 | 347 | 340 |
| beginner | 365 | 157 | 193 | 38 | 0, 10 | 449 | 452 |
| brings 1,400 words | 30 | 70 | 77 | 12 | 0, 0 | 398 | 399 |
| brings 1,400 words | 90 | 155 | 166 | 23 | 1, 2 | 392 | 307 |
| brings 1,400 words | 180 | 162 | 181 | 30 | 0, 6 | 383 | 310 |
| brings 1,400 words | 270 | 163 | 181 | 27 | 1, 6 | 487 | 395 |
| brings 1,400 words | 365 | 170 | 186 | 32 | 0, 5 | 598 | 485 |

Reading falls because the app halves it on a day with over 150 cards due.

## Pairs and sets of four

- **Pairs** (`twins.py`): the same content words, other grammar, other English. 217,600; 62,483 with one form apart. By content words in the sentence: one 110,246, two 86,958, three 15,786, four 3,517, five or more 1,093. か, た, んだ, そうだ, も, に, が, な and で hold 62 of 100 of those one form apart. In December it was 126,375, on a library half as large.
- **How many are fair:** 40 drawn at random and read by the session that wrote the plan: about 11 have two meanings that differ where the Japanese differs and could be told apart by ear. The rest are two different scenes, the same meaning twice, or a wrong link.
- **Sets of four** (`fours.py`): word 1 and a word one sound away, each with grammar 1 and grammar 2, everything else the same, all four with English. 6,928, of which 6,330 have one content word, 551 two, 47 three or more. In 14 drawn at random the English mostly belongs to other scenes; of 12 with three or more words none had four different meanings.
- **Where an ending says something** (`ends.py`): of 181,488 lines of texts with at least two words, all among the 3,750 commonest, 55 of 100 have a form after the last verb or adjective that turns the meaning (た, んだ, ている, ない, られる, てしまう, たい...).

## The guesser

`sets.tsv` has 50 sets, written by the session that wrote the plan on sentences drawn at random: what was said, what the other three would be in Japanese, the four meanings. In 10 no close-sounding word could be found and another word stands in.

| What the agent had | Right, of 50 | By chance |
|---|---|---|
| The four meanings alone (`guess-choices.txt`) | 36; 10 wrong in the grammar, 2 in the word, 2 in both | 12.5 |
| The nouns, verbs and adjectives too, in dictionary form (`guess-caught.txt`) | 43; 7 wrong in the grammar | 25 |
| The same words and no meanings: type the ending (`guess-endings.txt`; another agent) | 7 exact, 8 with the last ね or よ forgiven; 13 within three tries | none |

The sets were written once and not mended, so better ones would do better. The agent's own advice: drop every set with an absurd choice, and let the less expected one be right half the time.

## Sound

`sound.py`, at the rate of `docs/voices.md` (6.1 million characters are some 300 hours and 4.3 GB).

| | Pieces | Hours | GB |
|---|---|---|---|
| Words with a page, with が | 6,493 | 2 | 0.03 |
| Their sentences, of the page and of the gap question | 11,645 | 9 | 0.13 |
| Lines of Japanese in the lessons, at most | 25,716 | 16 | 0.24 |
| RealPersonaChat, 8,089 texts | 220,297 | 256 | 3.67 |
| Three-person chats, 502 | 44,327 | 27 | 0.38 |
| Visual novels, 717 | 46,654 | 71 | 1.02 |
| SCP stories, 141 | 15,103 | 19 | 0.27 |
| A little manga, 5 | 1,472 | 1 | 0.01 |
| Talk at work, 393 | 10,969 | 13 | 0.18 |
| Tatoeba in the 1,500 commonest words | 84,668 | 65 | 0.93 |

## The test

`test.tsv`: `played` is what is heard, with ／ between two speakers; `reading` is how it is said; `end` is the least that is typed, in kana, from the last verb or adjective on, and more of the line is fine; then the four meanings and the right one. 12 of the 15 single sentences are not the real one but another of its set, written by the same session, so that the likeliest meaning isn't always right; the five exchanges are real.

Every script runs from this folder after `lib.py` has read the library once; the paths are those of that night's machine.

A fresh reader held the plan, this page and the test against the code, the decisions and the three sources. Two sentences fell out of the test (帰る and 変える, which only the pitch tells apart; 思われる, which has two meanings), and the plan was mended where it took the app's typed check, the tap and the day's short texts too lightly.
