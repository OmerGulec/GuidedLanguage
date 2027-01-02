# Listening

Status: a plan, 2 January 2027. Nothing of it is written, and no decision is changed. Tables, scripts and the agents' findings: `docs/brainstorm/2027-01-02/listening/`. Where the voice comes from: `docs/voices.md`.

**The goal,** in the owner's words (1 January): "listening to a whole sentence(s) and understanding it in one go". Hearing a single word "is only relevant to teach you pitch", and the check must not be "prone to guessing".

**In short.** Each day's first text is heard before it is read, and the learner types how a few of its lines ended. It takes about 4 minutes, adds no cards and needs nothing written. Two tests by ear come before any code: the voices first, which is ready on the stick, then 20 sentences in the voice that wins.

## A day

Today has one more step, **Listening**, between New and Reading.

1. **New words first.** Words of the text not known yet stand there with their reading and meaning.
2. **Heard once, right through:** the first text of the day's reading, 120 words at most, without its text. Each speaker has a voice of their own.
3. **Heard again, with up to four stops.** The sound stops after a line, and you type in kana how it ended: なくてもいいですよ, てくれなかった. Japanese says there whether it happened, whether it must and who does it for whom, which is what gets lost when you guess from nouns and verbs.
4. **The answer:** the line with what you typed beside it, its English on a press, and the line plays once more.
5. **Then you read it,** in Reading, with everything as it is now.

**The app's side.** It knows each line's reading, so code can judge the ending, from the last verb or adjective on. は for わ, long vowels and a missing ね or よ are forgiven. It stops where the ending's grammar is known by eye and not yet by ear, at one line in three at most, and nowhere if nothing fits. Right on three different days counts as known by ear. A miss brings another line with the same ending on a later day, and never fails a card, since the eye did nothing wrong. Once all endings are proven, one or two stops a day stay as a check.

| | The owner, about 1,400 words | A beginner |
|---|---|---|
| Heard | A chat or a scene, two or three speakers | Single sentences; texts from the second week on |
| Typed | 2 to 4 endings | 1 to 3, from the tenth grammar form on |
| Minutes, our estimate | about 4 | 2 to 3 |

On a day whose reading is halved, this is too. Of a text that comes back with new lines, only those are asked.

**Everywhere else,** sound is a key and never a question. A new word's page says the word with が after it, its pitch drawn beside it, and then its sentence. Lessons, the backs of cards, the Dictionary and the lines in Reading have the key.

**Without sound** (a switch on Today, remembered by the device) the step isn't there, its text is read as now, and nothing piles up.

## What it costs

A year of each learner was simulated, at 9 seconds a card.

| How much listening | Cards a day after half a year: beginner, owner | After a year | Minutes more a day |
|---|---|---|---|
| **The step above** | 119, 162, as without it | 157, 170 | 2 to 4 |
| **Cards by ear as well,** one for each word | 142, 181 | 193, 186 | 4 to 9 |
| **Only the keys** | 119, 162 | 157, 170 | what you press |

Cards by ear can cost reading too, since a day with over 150 cards due has half of it: the owner reads a fifth less all year, a beginner up to two fifths less around the half year. The owner has called asking single words by ear pointless, and nothing found here speaks for it, so no goal should have such cards.

## Why endings are typed, and not one meaning of four picked

The first idea was four English sentences: the right word and one that sounds close, each with the right grammar and another.

- **It can be guessed.** We wrote 50 such sets on real sentences. An agent that heard nothing got 36 of 50 right from the choices alone, where chance is 12 or 13. Told the nouns and verbs, it got 43.
- **Typing closes that.** From the same nouns and verbs another agent got 8 of the 50 endings.
- **Our library can't fill the sets.** It has 217,600 pairs of sentences with the same words and other grammar, like 行かないでください and いけるんですね, but of 40 drawn at random about 11 were fair. Of complete sets of four, 47 have three words or more, and none of the 12 we read was usable. All would have to be written, for N5 as much as N3.
- **What typing can't show** is that the meaning was understood. One can write down なくてもいい and not take it in. The test below says how large that hole is. If it is large, a few sets get written, and the app voices any of the four by chance: then the choices alone give 25 of 100, and catching only the verb 50.

**What the opponent changed.** An agent was told to argue for another use of the minutes. Hearing the text before reading it, and typing the endings, are its ideas; the plan had been to hear yesterday's reading again, where memory helps and nothing can be checked. In the longest trial found (69 learners, 39 weeks) those who listened, some of them reading along, came to follow harder and faster speech, and those who only read did poorly [1]. Whoever wrote down a gap rightly usually also picked it rightly, and not the other way round [2]. Against it: judging whether a heard word fits its sentence goes more closely with listening than knowing words one by one [3], which speaks for meaning. All of this is on learners of English, and none of it compares before with after.

## The 20 sentences, before any code

They come after the voices' test and are heard in the voice that wins it. Twenty sentences in `test.tsv`: 15 single ones, most of them altered by us so that the likeliest meaning isn't always the right one, and 5 real exchanges between two people. About twenty minutes, once. You hear each one time, then:

1. type how it ended, from the last verb or adjective on;
2. write what it means, in any language;
3. see four meanings and pick one;
4. see the text, and say whether it is clear now.

Claude reads what you wrote afterwards.

| If | Then |
|---|---|
| of the meanings you got wrong in 2, half or more are picked right in 3 | picking is out for good |
| 4 or more endings are typed right while the meaning is wrong | typing alone isn't enough, and a few meanings are asked as well |
| most of what you missed is clear once you see it | the ear is the gap, and the step is worth writing |
| most of it still isn't | words and grammar come first, and only the keys are written |
| 17 or more meanings are right in 2 | too easy: the same again with longer ones, before deciding |

Twenty can only show large differences.

**Their sound** is made on the stick by the program that wins, which takes the readings from `test.tsv`; the pitch of each phrase is still to be set. Only if none of the programs can be used would Edge read them out, with Microsoft's voice and internet. If nearly all 45 sentences of the voices' test are understood at one hearing, these 20 are too easy, and harder ones are chosen first.

## The voice, and how much sound

Three free programs, VOICEVOX, AivisSpeech and chibi-tts, ran on the laptop from the stick, and the listening test that settles it by ear is ready there, about half an hour (`docs/voices.md`). It has one voice of each. This plan needs a second that goes with the winner, a woman's and a man's, and endings that are clear.

| | Hours | Size |
|---|---|---|
| **First:** words with a page, their sentences, the lessons' examples | 27 at most | 0.4 GB |
| **Then:** all 9,847 texts with English | 390 | 5.5 GB |
| Later: Tatoeba's sentences in the 1,500 commonest words, for beginners | 65 | 0.9 GB |

- **Where it is made:** the laptop can do it, from the stick. Worked out from its seconds a clip in `docs/voices.md`, measured without its graphics card; lines longer than those clips take longer:

| On the laptop | Seconds a clip | First row, 44,000 clips | Second row, 339,000 |
|---|---|---|---|
| chibi-tts | 0.07 | 1 hour | 7 hours |
| VOICEVOX | 0.4 | 5 hours | 38 hours |
| AivisSpeech | 0.7 | 9 hours | 66 hours |

The PC at home was not measured. By another user's figures for the same graphics card, VOICEVOX would do the second row there in 12 to 16 hours.

- **What comes before the second row:** rules for the pitch inside a sentence. VOICEVOX's own guess was put right by hand in 32 of the 55 sentences of the voices' test. And a reading our library has wrong is spoken wrong.
- **How it is kept:** in one big file with an index by sentence and voice, since thousands of small files would fill the stick. The stick needs some 7 GB free.

## What gets written, in order

| | What | Changes | Compile |
|---|---|---|---|
| 1 | The voices' test, ready on the stick, and your choice | nothing | no |
| 2 | The 20 sentences in that voice | nothing | no |
| 3 | The first row of sound, the keys, a word's pitch drawn on its page | 011, Audio: one file, not files named by a hash; `pipeline/`, `api/`, `web/` | no |
| 4 | Rules for the pitch of sentences, the second row of sound, and the step, for every goal | 004: no `listen` card. 005, 009, 013: the step, what it stops at, that a missed ending fails no card, and that a word is known by ear as it is by eye. `core/`: events, state (which endings were right on which days), values, plan, cards. A new check in `langs/ja/typed.py`, since today's passes any form of the right word | no |
| 5 | Real voices, 20 lines a month from YouTube talk with captions, typed the same way | `pipeline/`; the clips have to be found and checked | no |

3 is useful without 4. 5 shows, over half a year, whether the step carries over to real people. If it doesn't, the step goes.

**Not known yet:** how long typing takes, whether reading gets dull after hearing, and whether made voices carry over.

## For the owner

1. **Which voice?** The test on the stick answers it.
2. **Should the 20 sentences be got ready meanwhile?** I'd say yes: their sound waits for the voice, the rest doesn't, and they decide what gets written.
3. **Hear the text before you read it, or after?** I'd say before. The price is that it's no longer new when you read it.

A yes to the plan itself comes after both tests.

## Sources

Read on 2 January 2027; the opponent's others are in `opponent.md`.

1. Chang, Millett and Renandya 2019: https://eld.bl.uk/catalog/100094507418_0x000001
2. Partial dictation, written and by choice, Japanese students: https://www.jstage.jst.go.jp/article/jltajournal/19/0/19_66/_article/-char/en
3. Saito and others 2023, 126 Japanese learners: https://discovery.ucl.ac.uk/id/eprint/10179170/
