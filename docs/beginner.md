# From kana to N2

Status: measured on 31 December 2026, on the library of a82c021. The owner, that day: "Fix all eight", gaps 1 to 8 of the plan below. **Written, all eight:** 1, 7, 8 and the gap questions of 2 on 31 December; on 1 January 2027 the start screen of 6 (`docs/start.md`), 3 to 5 (`docs/words.md`, Linking words, numbers and days), which come with the next library, and the easier sentences of 2 (`docs/words.md`, Easier first sentences). Left of 6: a place to run the app for somebody else. The rest of this page is the app as it was before.

**Why.** The owner, 31 December: "can a person who only knows kana and maybe say.. 100 or so starter words use the app to get to n2?"

**No.** Not to the exam, since it has a listening part that can't be skipped and the app has no sound. Not to N2's reading either, as things stand: after two years of today's plan such a person knows 41 of 100 words on the N2 list. The pages for 88 of 100 are written; today's order doesn't bring them in time. Short of N2 the course holds. In the second week they read parts of real chats, after three months they know nearly all the grammar of N5 and N4, and after a year they know everything in 41 of 100 lines of real Japanese.

## How it was measured

- **The person** knows kana, 100 common words by ear and in kana, and no grammar. They say so with I know this on each word's page. A word that the library writes in kanji they then miss at its first check, and learn.
- **The first two weeks:** the compiled app in the simulated page, each of the 14 days gone through screen by screen.
- **The long way:** the simulator, with the settings a new account has: 10 new things a day, two of them grammar, and as many gap questions. It was made quicker, and gives the same 4,435 events over 25 days as the app's own. The simulator plans reviews and New at once, where the app plans New once the reviews are answered; in the app's order, which the first table has, the person is some 75 words, nine days, behind the second table from the first month on.
- **The lists** are typed from published study lists, since nobody publishes an official one. Another list would move a figure by a few points.
- **Minutes are a guess:** 9 seconds a card and 21 for a new word's page; a lesson at 200 English words and 150 Japanese characters a minute in the first table, at 8 minutes in the second.
- The scripts and how to run them: `docs/brainstorm/2026-12-31/beginner/`. A fresh agent held a first draft of this page against the code and the data; what it found is mended here.

## The first two weeks

| Day | Lessons | New words | Cards | Minutes before reading | Words read |
|---|---|---|---|---|---|
| 1 | だ, は | 5 | 25 | 15 | 100 |
| 2 | か, の | 5 | 29 | 18 | 127 |
| 3 | も, forms of だ | 5 | 38 | 20 | 127 |
| 4 | ない, た | 3 | 46 | 22 | 125 |
| 5 | です, が | 6 | 52 | 24 | 125 |
| 6 | と, ね | 6 | 49 | 21 | 130 |
| 7 | や, よ | 2 | 56 | 22 | 139 |
| 8 | から, forms of い-adjectives | 4 | 64 | 27 | 147 |
| 9 | まで, を | 0 | 62 | 22 | 140 |
| 10 | とか, に for a time | 5 | 67 | 32 | 147 |
| 11 | に for a goal, に for a place | 5 | 61 | 23 | 146 |
| 12 | と for company, に for how often | 3 | 66 | 26 | 149 |
| 13 | へ, に for whom | 0 | 74 | 27 | 146 |
| 14 | を for a way, the verb stem | 1 | 70 | 24 | 142 |

Eight new words fit in a day; the places missing here go to starter words missed at their first check. The words come in the spelling the library has most: 成る, 然う, 言う, 無い, 其の on day 1, 彼, 思う, 事, 此の, 物 on day 2. Reading comes on top, five to ten minutes at a beginner's pace. `docs/journey.md` has about twenty minutes a day in mind; it is more from the first week on.

**What works.** Every screen of the fourteen days came up without a fault. Each lesson begins from nothing and prints readings over its kanji. On day 14, 68 of the 78 reviews waiting hold nothing the person hasn't met, and of the chats they get about half the lines: "食べました？", "おお、私もすきです！", "なにがすきです？".

**What doesn't:**
- **New words come in sentences the person can't read.** A word is met in the one sentence its page has, whoever the learner is. In the first week nothing else is unknown in 7 of 100 of them, and at most one thing in 27; in the second month that is 54 and 89. On day 1 その comes in 其の仕事は正午前に終えねばならない, 彼 in 彼は忘れっぽい. 004 asks for "a sentence where it is the only unknown".
- **Gap questions start on the first morning.** The words marked as known are asked in a gap at once, ten a day. In the first week 10 of 100 have nothing else unknown: トムの為に＿＿んでしょ？.
- **The verb lessons of days 14 and 15 speak of godan and ichidan verbs.** They sort their examples under the two names, but nothing up to then says what the names mean or how to tell which a verb is. That is in Verb classes, one of nine background pages that never come up as a step: the pages that need them are to explain them (009), and these two don't. 38 lessons use the names. The numbers from one to ten are in another of the nine, Counters, while the lesson on に for a time has 三時 and 七時 on day 10.
- **The first day's reading is scraps.** Real texts open once twenty of them have three lines in a row that can be read, and on day 1, 22 have. So of 52 lines 20 say what another said, seven times 私は, at 2.7 words a line. From the fourth day on it is good.
- **Today can name other lessons than New gives.** On day 3 it announces と and ね, and once the reviews are answered New teaches も and the forms of だ, which a review has let through.
- **Getting in** takes a command for the account, and a search in the Dictionary for each of the 100 words known. Nothing says what the app is or that it needs kana. A new account's day begins at 4 in the morning in UTC, 7 in Istanbul. And the app runs on the owner's own computer, so somebody else has nowhere to open it.

## The long way

| | A month | 3 months | Half a year | A year | 18 months | 2 years |
|---|---|---|---|---|---|---|
| Words met | 318 | 785 | 1,516 | 3,322 | 5,132 | 6,948 |
| Of 100 words on the N5 list, known | 31 | 48 | 65 | 82 | 87 | 90 |
| N4 | 7 | 28 | 46 | 72 | 82 | 88 |
| N3 | 2 | 11 | 26 | 57 | 76 | 85 |
| N2 | 0 | 1 | 4 | 16 | 30 | 41 |
| Grammar of N5 and N4, of 192 | 57 | 179 | 192 | 192 | 192 | 192 |
| N3, of 71 | 0 | 0 | 70 | 70 | 70 | 70 |
| N2 and N1, of 82 | 0 | 0 | 82 | 82 | 82 | 82 |
| New words without a page, by then | 1 | 2 | 17 | 150 | 590 | 1,603 |
| Cards a day | 84 | 97 | 127 | 167 | 180 | 186 |
| Minutes a day before reading | 32 | 34 | 36 | 29 | 30 | 31 |
| Words read a day | 149 | 208 | 355 | 457 | 698 | 920 |
| Of 100 lines of real Japanese, everything known | 4 | 16 | 27 | 41 | 51 | 58 |
| One thing missing | 13 | 25 | 30 | 30 | 29 | 27 |

**The N2 words come late because New goes by how common a word is in our library,** page or no page. Our library is chats, novels, SCP stories, talk at work, manga and Tatoeba. So 財団 (foundation) comes on day 13, while 西 (west), 切手 and five of the seven days of the week stand past place 3,000, as do 89 of the N5 words and 156 of the N4 words. Half of the N2 list is reached at word 8,000 or so, 86 of 100 at word 22,000: six years at ten a day.

**With the words that have a page first,** everything else as it is, all 6,525 are met by day 686. For a year the two orders are nearly the same; after 18 months N2 stands at 37 of 100 instead of 30, and after two years:

| Known, of 100 on the list | N5 | N4 | N3 | N2 | Of 100 lines, everything known | Days of the last 91 with reviews full |
|---|---|---|---|---|---|---|
| Today's order | 90 | 88 | 85 | 41 | 58 | 4 |
| Words with a page first | 93 | 96 | 95 | 88 | 54 | 18 |

Four lines of 100 are the price, words that novels are full of and no list has, and a few more reviews.

**The N5 list first, then N4,** was tried too. After three months the person knows 93 of 100 N5 words instead of 48, but everything in 8 lines of 100 instead of 16; after half a year 22 instead of 27. Reading is what the app is for, so it isn't proposed.

**At 15 new things a day** N2 is nearer sooner: 52 of 100 after 15 months, against 26 at ten a day in the same order. But the day's 200 reviews are full from the ninth month on and answers fall behind: when the last page comes, some 800 of the words met are no longer known. It would need more reviews a day than 200.

**The grammar runs ahead of the words.** Two lessons a day end the whole course on day 172. The 82 lessons of N2 and N1 come between day 132 and 172, to somebody who has met 1,100 to 1,400 words. Their questions can be read all the same: in 99 of 100 nothing else is unknown.

## Four gaps closed

Gaps 1, 7, 8 and the gap questions of 2, on 31 December 2026, simulated together for the same person. Old figure, then new:

| | 3 months | Half a year | A year | 2 years |
|---|---|---|---|---|
| Of 100 words on the N5 list, known | 48, 48 | 65, 66 | 82, 83 | 90, 93 |
| N4 | 28, 28 | 46, 48 | 72, 74 | 88, 96 |
| N3 | 11, 11 | 26, 28 | 57, 60 | 85, 95 |
| N2 | 1, 1 | 4, 5 | 16, 17 | 41, 88 |
| Of 100 lines of real Japanese, everything known | 16, 16 | 27, 27 | 41, 40 | 58, 54 |
| Cards a day | 97, 99 | 127, 128 | 167, 173 | 186, 203 |
| Minutes a day before reading | 34, 34 | 36, 31 | 29, 29 | 31, 34 |

- **The prices:** at two years 4 lines of 100 fewer, 17 cards a day more, and 21 of the last 91 days with reviews full, against 4 before and 18 foreseen.
- **The last lesson** comes on day 247 and not 172. N2's and N1's grammar isn't through at half a year: 15 of 82.
- **The first day** reads 33 whole sentences of 3.1 words, none twice (それ、新しい車？, 高いですね。), where it read 52 lines of 2.7 words, 20 of them said before. Real texts open on the second day. One of its texts, the story scp-i-am, says 私は 19 times, as it did on the first day before.
- **Gap questions:** all have at most one other thing unknown. In the first week nothing else is unknown in 15 of 100, against 10. 72 of the 5,358 wait until past the last word with a page, since two or more words of their sentence have none; another sentence would free them.
- **New words were met in the same sentences as before:** in the first week at most one other thing was unknown in 27 of 100. That half of gap 2 was closed on 1 January 2027: 82 of 100 in the first week, 90 in the second, 97 from then on (`docs/words.md`, Easier first sentences). Most of the rest are words met in kanji first (其の, 此の), which few sentences write so.

**Somebody who brings 1,400 words** of the 2,500 most common and 85 of 100 points of the N5 and N4 grammar, as the owner about does, after a year in the old plan and the new:

| Known, of 100 on the list | N5 | N4 | N3 | N2 | Of 100 lines, everything known | Cards a day |
|---|---|---|---|---|---|---|
| Before | 87 | 79 | 73 | 27 | 49 | 185 |
| Now | 88 | 82 | 76 | 31 | 48 | 185 |

333 of the words met in the second half of that year had no page before, none now. The lessons from N3 on end on day 219 and not 143.

## All eight

On 1 January 2027, with all eight in and the library compiled with the linking words and numbers, the same person for a year. After the four gaps of 31 December, then now:

| | 3 months | Half a year | A year |
|---|---|---|---|
| Of 100 words on the N5 list, known | 48, 48 | 66, 66 | 83, 83 |
| N4 | 28, 28 | 48, 48 | 74, 74 |
| N3 | 11, 11 | 28, 28 | 60, 60 |
| N2 | 1, 1 | 5, 5 | 17, 17 |
| Of 100 lines of real Japanese, everything known | 16, 15 | 27, 27 | 40, 40 |
| Cards a day | 99, 100 | 128, 126 | 173, 169 |
| Minutes a day before reading | 34, 34 | 31, 30 | 29, 29 |

- **What got better** is the first weeks: the sentence a new word is met in can be read with at most one other thing unknown in 82 of 100 in the first week, against 27 (`docs/words.md`, Easier first sentences).
- **What did not:** the year's figures. Easier sentences change what is read on a word's first day, not which words come or when, and the new words of gaps 3 to 5 stand too far down to count in a year. The lines known at three months are one fewer, within what a run moves by.
- Not run: two years, and the first fortnight screen by screen.

## What the library can't teach

The first two were closed on 1 January 2027 (`docs/words.md`, Linking words, numbers and days).

- **Numbers, days and most counting.** 36 words of the N5 list, 一つ and 二日 among them.
- **Words that link sentences.** ところが, ところで, そこで, すると, したがって, なぜなら, または and それなのに are taken apart, ところが into ところ and が, so none is a word here. ところが, ところで, または and それなのに have a line in the notes of some lesson, which the study page hides; the other four have nothing. A tap on ところで says "place". They are on the N4, N3 and N2 lists, and an argument can't be followed without them. だから and だけど are taken apart too, but have their part in the lessons on から and けど, and 常に, 急に and 非常に stand on the pages of 常, 急 and 非常.
- **ふりをする** (pretend) has a lesson that can never come, since the library files its sentences under a set phrase. The phrase has a page, so the learner misses little.

## What N2 asks that the app doesn't do

From the exam's own guidebook and sample paper (jlpt.jp).

- **Listening** is 50 of the exam's 155 minutes and 60 of its 180 points. Below 19 of these the exam is failed, whatever the rest is. The app has no sound anywhere.
- **N2's kinds of text.** The reading part has newspaper and magazine articles, commentaries, essays, notices and business mail, up to about 900 characters. We have none of these. For the same reason the grammar of reports has no lesson: にわたって, をめぐって, に基づいて, に際して, を問わず.
- **More words than the lists have.** Of 31 words asked in the official sample 22 have a page, and of 69 words that carry its texts 51. 競う, 配慮, 価値観, 顧客, 利用者 don't. Of our 8,000 commonest words 2,464 have none.
- **The exam's own exercises:** which kanji a word is written with, how words are put together, a sentence's parts put in order, comparing two texts, finding one thing in a notice, and all of it against the clock.
- **Questions on what a text says.** Those written so far are a trial (`docs/understanding.md`).

**For reading at N2** the second and third are what is missing. **For passing the exam** all five are, and sound comes first.

## The plan

In the order that matters most to this person. "Owner" says whether it matters to the owner too, who knows about 1,400 words and most of the everyday grammar.

| | Gap | What it takes | Changes | Compile | Owner |
|---|---|---|---|---|---|
| 1, done | N2's words come too late | Words with a page first, by how common they are; then the rest. `docs/words.md`, New in which order | 009, Rank; `core/candidates.py`, told by `api/library.py` which words have a page | no | yes, most of all |
| 2, done | New words and gap questions in sentences they can't read | An easier sentence chosen for the pages of the first 500 words; a gap question waits until at most one other thing in it is unknown | `content/ja/words/`; 013 and `core/plan.py` for the gap | no | hardly |
| 3, done | The two names of verbs, and the numbers | A section in the lessons on the verb stem and on て and た: what the names mean and how to tell. One to twelve in the lesson on に for a time | the lessons, as 009 has it | with 4 | no |
| 4, done | Words that link sentences | The eight above and their like as words, where they open a sentence, and their pages | 007, 013; the analyser, `phrases.tsv` | yes | yes |
| 5, done | Numbers, days, counters | As `docs/words.md` has it: number and counter joined where the word is read in its own way, some 40 pages | 007, 013; the analyser | with 4 | a little |
| 6, done but for a place to run it | Getting in | Start: what the app is, that it needs kana, a list of words pasted and ticked at once; the time zone taken from the browser (`docs/start.md`). And a place to run it, once somebody else is to use it | v1, 005, 013, 014; `web/`, `api/` | no | the zone, to check on You; I knew this in New |
| 7, done | The first days' reading | A text counts toward opening the Library by lines that differ | 009; `core/stretches.py`, `core/reading.py` | no | no |
| 8, done | Long days in months 4 to 6 | One lesson a day from N3 on. Tried: some five minutes a day less, and the same lines read | 009; `core/plan.py` | no | no |
| 9 | N2's kinds of text | Articles and essays that may be shown, with their English, and the grammar of reports. `docs/sources.md` has some: 政府広報オンライン, modern essays on Aozora, Wikipedia | the pipeline, a reader for each source | yes | yes, later |
| 10 | More words than the lists | 1,500 to 2,000 pages, chosen after 9, since the articles change which words are common | none | no | yes, later |
| 11 | Listening | A voice for every word and sentence, and a step for listening. 001, 004 and 011 foresee it and `core/` has the card | which voice is a decision of its own | no, but the sound has to be made and kept | for the exam, or to understand speech |
| 12 | The exam's exercises | Nothing here. The official papers, in the last two months before it, do it better | none | no | for the exam |

3, 4 and 5 share one compile, some 25 minutes on the laptop. 9 needs a second.

**What to do first: 1.** It is the most for the least work, needs no compile, and loses no history. A beginner feels it in the second year. The owner feels it at once: with 1,400 words known, some 5,100 words with a page are left, about a year and a half at ten a day. Then 3, 4 and 5 with one compile, which the owner has use for too. 2, 6, 7 and 8 before anybody but the owner starts, 2 first: it is what a beginner would meet on the first morning.

**Before 9 to 12, one thing is the owner's to say:** whether the goal is to read at N2 or to pass the exam. Reading needs 9 and 10. The exam needs 11 as well, the largest job of all.

## What this can't tell

- The simulator answers by a rule. It forgets as people do on average, never stops for a month, and doesn't find a lesson hard.
- How long a real beginner takes for a lesson, and whether two a day are too many: nobody has tried.
- "Known" is the app's word for it, not a test of understanding.
- What the plan's steps 3 to 6 bring was not simulated. Easier sentences were measured on the first 60 days only (`docs/words.md`). Of 6, whether a pasted list spares a beginner's first weeks shows only in use.
