# The learner's journey

Status: draft for the owner, 28 November 2026. Every screen and every mechanism serves this journey; what serves none of it goes.

## Who and what

A teenager who reads hiragana and katakana and nothing else, and wants to read Japanese, aiming at about N2. Not technical; does not plan; does not read instructions. Opens the app, does what it says, for about twenty minutes a day.

The app decides everything: what to learn, in what order, when to practise, what to read. Nothing outside the app is needed; if something ever is, the app names it and says why.

What only this app does: it picks each next word and grammar point by what the next real sentences need, and from the first day the learner reads real Japanese sentences they understand entirely or but for one thing.

Each part must be at least as good as the app that does it best:

| Part | Best today | Our bar |
|---|---|---|
| Remembering | Anki | The same scheduler (FSRS), with nothing to tune |
| Grammar teaching | Bunpro, Imabi | Every point explained plainly, with real sentences at the learner's level, before it is practised |
| Words | Renshuu | Every word met inside a sentence the learner can otherwise read |
| Not having to plan | Bunpro's path, Renshuu's schedules | Nothing to choose: one Continue key |
| Reading | none of the four guides it | Every passage readable but for one thing; any word can be tapped |

## A day

Today lists three steps. Continue runs the next one; each is one screen and ends back on Today.

1. **Reviews.** Practice of what was learned on earlier days, and nothing else. Each card asks its question in words ("What does this word mean, and how is it read?") and its back says when to pass ("Pass if you had the reading and the main meaning").
2. **New.** Learning. Each new item has one page, headed "New word" or "New grammar": the Japanese large, its reading and meaning, and real sentences with translations, the new part marked. Grammar pages explain the point (see Grammar teaching below). When all of today's items are met, a check: each once, in the order met, so each has the others between it and its check. A miss comes back at the end, until passed; everything else comes back on later days.
3. **Reading.** Three real sentences the learner understands entirely or but for one thing. The translation stays hidden until asked; any word can be tapped. Being redesigned from its purpose since 5 December 2026: real, modern text in stretches of sentences that grow with the learner (`docs/reading.md`, right in outline for the owner; the first weeks still read Tatoeba sentences).

A learner who brought grammar from elsewhere has a step before these while any of it waits: **Lessons**, three points a day, each one's page and then its question (`docs/lessons-first.md`).

Then: done for today, and how much of the library the learner can now read. Read more opens the Library.

Listening, when it comes, is a fourth step and a sound key on every page, card and passage. Nothing else on these screens moves for it.

## First run

One screen says what the app does and what it needs: "This app teaches you to read Japanese. You need to read hiragana and katakana; the app does not teach them yet." Then: "Do you know some Japanese already?" Import from Renshuu or a word list, or tick the grammar you know, or start from the beginning. Then Today.

## How it goes

From the simulator: a learner starting from nothing, 10 new items a day (at most 2 of them grammar), answering as people do. Times assume about 9 seconds a card, 30 seconds a new item with its check, 30 seconds a sentence read.

| | Words | Grammar | Reviews a day | Sentences fully readable | With one unknown | Time a day |
|---|---|---|---|---|---|---|
| Day 1 | 9 | 0 | 0 | 12 | 918 | 7 min |
| Day 7 | 57 | 10 | 33 | 304 | 6,178 | 12 min |
| Day 30 | 241 | 56 | 73 | 11,498 (5%) | 57,182 (25%) | 18 min |
| Day 90 | 787 | 108 | 88 | 48,230 (21%) | 127,369 (55%) | 20 min |
| Day 180 | 1,659 | 134 | 118 | 82,881 (36%) | 166,397 (71%) | 25 min |

These numbers predate the chats in the library and the authored grammar order (6 December 2026); what learners can read now is under Findings in `docs/status.md`. Of 232,824 library sentences with translations. Day 1 in the simulator spent a grammar place on a system page; with systems gone (built 28 November), day 1 has its first grammar.

What reading looks like: on day 1, 私よ！ (It's me!); in the first week, 行くよ。 (I'm going.) and とっても好きよ。 (I like it very much.); at a month, 何してるの？ (What are you doing?); at three months, 私は眠らなければなりません。 (I have to go to sleep.).

## Grammar teaching

A grammar point reaches the learner only with a page that teaches it: what it is in one plain sentence, how it is built, three or more real sentences at the learner's level with translations, the point marked, and what it is easily confused with. Written before the learner meets it, in the order learners meet them, by the lesson process (010): sources compared, a draft, a check by a second model, and the owner's verdict on samples. Background ideas (word order, verb classes) are explained on the pages of the points that need them, never as steps of their own.

By day 30 a learner has met 56 grammar points, so the first 60 come first.

## Toward N2

What the path still lacks to reach it:

- **Words.** N2 is about 6,000 words: at 10 new items a day, about two years.
- **Grammar.** The grammar list has about 200 items, roughly N5 and N4. It runs dry around month six (134 of 190 taught by day 180, 146 by day 365; the rest are rare or wait for sentences that settle them). N3 and N2 grammar has to be added.
- **Texts.** Tatoeba gives short everyday sentences. N2 reading is paragraphs: stories, articles, essays, and real speech. Modern sources that may be shown were found and measured on 5 December 2026 (`docs/sources.md`, and Findings in `docs/status.md`): chats, YouTube captions, a forum, fiction, speeches, news and Wikipedia.
- **Kana.** Not now (the owner, 28 November).
- **Listening.** Later, where it lands is under A day.

## Where the app falls short of this today

1. Day 1 itself: systems shown as steps, new items without examples, practice and learning mixed in one session, code names and source numbers on cards, a word tested seconds after it is shown. Fixed 28 November; `npm run walkthrough` checks each of these.
2. Grammar teaching: only ている has a lesson. Every other point has a one-line summary.
3. Formations (the verb forms) have no practice card that works. Until they do, their page teaches them, and the grammar built on them practises them.
4. Reading: the Library was built on 5 December as one Tatoeba sentence at a time, the shortest known ones first, and the owner reopened it the same day: reading is meant to be the core of the app. Measured since: a simulated learner reads real chats in stretches of five to seven messages from the first month, ten or more from the second, and a page by about month six (`docs/status.md`, Findings).
5. First run: not built. The Dictionary was, on 27 December 2026 (`docs/dictionary.md`); of You, the settings.
6. Grammar and texts beyond N4.

## Open

- Pace: 10 new items a day gives about 25 minutes a day by month six. Is that the right load for this learner?
