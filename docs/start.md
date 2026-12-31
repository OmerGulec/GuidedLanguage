# Start: from opening the app to the first lesson

Status: a proposal, 31 December 2026. Drawn, not built, and not yet agreed by the owner. It is gap 6 of `docs/beginner.md`. The drawings and how they were made: `docs/brainstorm/2026-12-31/start/`. One fresh reader has gone through both (`review.md` there).

**Why.** Today an account takes a typed command. Nothing says what the app is or that it needs kana. Each known word has to be looked up in the Dictionary and marked there, a hundred times for a hundred words. And a new account's day begins at 4 in the morning in UTC, 7 in Istanbul.

## The screens

1. **The first screen** says what the app does, how long a day takes and that there is no sound. Then it shows three words in kana and asks whether you can read them out loud. **Yes, I can** goes on, and Sign in stands at the top for whoever has an account.
   - **Not yet** says why the app can't do without hiragana and katakana, and when to come back. It keeps nothing.
2. **Make an account:** email, and the password twice. Passwords that differ, and an email that has an account here, are told so on the spot, the second with a link to Sign in. The browser's time zone is kept with the account and nothing is asked about it.
3. **Words you know:** one box to paste or type into, a word on each line. **Skip** goes straight to Today; the box stays under You.
4. **What was found:** how many words, which follows the ticks, and what happens to them.
   - **Could be another word** stands open: the most common word is ticked, with the others it may be under it. The learner ticks every one they know, はし the bridge and the chopsticks. Each box counts by itself: a tick takes no other off, and the common one stays ticked until it is unticked. The page can be left as it is, since a wrong one left ticked is caught by its first check.
   - **Not found** names the lines that are left out.
   - **Found** is closed, and opens to take a tick off.
   - **Start learning** marks everything ticked as known, in one press. **Change the list** goes back with the list still in the box.
5. **Today,** as it is. After a list its Reviews hold the first few words to check, each headed From your list. Without one it begins with New.
6. **The first lesson,** だ, and the first new words, as they are, with one key more: **I knew this.**

Whoever is signed in sees none of this. Signed out, a browser that has signed in here before opens on Sign in, and any other on the first screen. Whoever leaves after making the account finds Today next time, and the box under You, as Words you know. There a list can also be taken back: its words that no question has asked yet are new again.

## The list

- **What it reads.** One word on each line, in kanji, in kana, or in Latin letters as it sounds where the whole list is so (neko). A reading may follow in brackets, after a slash, a space or a tab, or as Anki keeps it (食[た]べる), and is taken for one only where the dictionary reads the word so: 水、おちゃ、パン are three words. English and further columns are skipped. A form is taken for its word: たべます is 食べる.
- **What it picks where several fit.** The word written or read exactly so; among those the one whose meaning is on the line (はし bridge is 橋), else the most common in our library.
- **What it shows as doubtful.** Only another word that is mainly written or read so, is one of the 6,000 commonest, and is at least a tenth as common as the one taken. Without that rule 68 of 100 everyday words typed in kana had another match, nearly all of them words nobody means: 人 beside 匪徒, bandit.
- **Marked known by hand (014),** with no spelling told, so each is asked as our texts mostly write it (013): ひと as 人, それ as それ, with 其れ as a card of its own later, as for any word known already. Each comes up within three weeks. One missed is taught, takes one of that day's new places, and stays in Reviews like any word. So a wrong pick brings a common word a little early and costs nothing worse, and the learner may leave the page unread.
- **A word met here before** is not marked again, and is counted as already yours.

Tried on the full dictionary, with the library of 27 December (`match.py`):

| List | Lines | Different words found | Could be another | Not found | Time |
|---|---|---|---|---|---|
| A beginner's, typed in kana, with two names and a sentence | 104 | 101 | 11 | 3 | 1.4 s |
| N5 and N4, in kanji | 1,254 | 1,225 | 17 | 0 | 1.5 s |
| N5 to N2, in kanji | 4,785 | 4,585 | 25 | 2 | 1.6 s |

A dozen lines in the shapes above were read as they should be. No real export of Anki or Renshuu was at hand: one of each is to be tried when this is written. An Anki note that starts with a sentence would land under Not found.

Of the beginner's 100 words the first pick was right for 98; き was meant as 木 and ひ as 火, and both show under Could be another word. Of 850 N5 and N4 words typed in kana alone, it was right for 811.

**An empty box** says so and stays where it is; so does a list in English. **A long list** is taken whole up to 20,000 lines, and the rest is said to be left over. All of its words count as known at once, but Reviews ask 200 a day at most, so checking 4,585 takes about a month.

## I knew this, on New's own pages

Lessons and the Dictionary have a key I know this, and New has none. So whoever knows a word that wasn't on their list, or the first fifty grammar points, would spend a day's places on them. In New the key marks a word known by hand in the spelling shown, and a grammar point as Lessons does (reason `lesson`), to be checked within three weeks, and the next one comes up in its place. Tried on the test pack: neither took a place. With `hand`, a grammar point would come back in Lessons.

It says **knew**, there and in Lessons, because it is read after the lesson: I know this would also fit somebody who has just learned it, which 014 keeps off the Dictionary's lessons for that reason.

It takes the place of two things: v1's list of all grammar to tick through before the first day, and I know this on a hundred pages of the Dictionary. Nobody has to judge themselves up front, only say so when the thing is in front of them.

## What it changes in the decisions

- **v1.** Accounts are made on the first screen; the command stays, and also gives an account a new password, since nothing here sends mail. Start's three steps become these screens: no Renshuu key, no grammar list, no result page.
- **005, First run.** "Beginners start with kana" becomes: beginners are told that they need kana first. Importing cards from another app stays there, for later.
- **014.** Words come from a pasted list too. I knew this stands on every page of New, and Lessons' key is worded so too (steps 4 and 5). Its first question, its reading check and its list stay for later.
- **013.** Events: Marked with the reason `lesson` comes from New too. Settings: the time zone is the browser's when the account is made, and changes only under You.
- **Glossary.** Word list: words a learner pastes because they know them already; each is marked known by hand.

No change to `core/`, no new kind of event, no new pack, no new dependency.

## What it takes

- **Server:** making an account with its zone and its first session; reading a list and matching it, which moves from `integrations/wordlist.py` to `langs/ja/`, where the API may use it. The marks go in as events, by the route there is; taking a list back retracts them.
- **Web:** a folder `features/start/` with four screens; two new primitives, a box for many lines and words to tick; the key in New; From your list over the check of a word marked known; the box on You.
- **Tests:** lists as Anki, Renshuu and textbooks write them, each with what must be found; a list pasted twice; an account made at 1 AM in Istanbul has Istanbul's day; I knew this in New takes no place, and its lesson doesn't come back. One scene in the walkthrough.

About as much as You was: one chat.

## Left out

- **Teaching kana.** Not now (the owner, 28 November). The screen names no app or chart either, since we vouch for none.
- **A list of common words to tick,** for somebody without a list. I knew this does it as they come.
- **Grammar at the start.** The reading check of 014 needs a set of checked sentences that isn't written.
- **Importing from Renshuu or Anki with its history.** The command is there; a list needs no key.
- **How much you can read already,** v1's third step. You has it from the next day on. On the first it is nearly nothing, since no grammar is known yet.
- **A tour of the four places.** Today says what to do.
- **Mail, a forgotten password on the screen, a check of who may join.** On a home network whoever opens the address can make an account, and sees only their own. Before the app stands on the web, that has to be settled.
- **A place on the web to run it.** Not part of this.

## Not known

- **Whether a teenager reads the first screen.** If not, the three words in kana are what stops them, or doesn't.
- **How the first day feels after a list in kana.** Most of its words come back in kanji, so many of the first checks will be missed, and then taught. At the moment ten questions in a gap come on top of the three in the drawing; gap 2 of `docs/beginner.md` holds those back until they can be read.
