# Start: from opening the app to the first lesson

Status: agreed by the owner and built on 1 January 2027 (As built, at the end). It is gap 6 of `docs/beginner.md`. The drawings and how they were made: `docs/brainstorm/2026-12-31/start/`. One fresh reader has gone through both (`review.md` there).

**Why.** Before it, an account took a typed command. Nothing said what the app is or that it needs kana. Each known word had to be looked up in the Dictionary and marked there, a hundred times for a hundred words. And a new account's day began at 4 in the morning in UTC, 7 in Istanbul.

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

- **What it reads.** One word on each line, in kanji, in kana, or in Latin letters as it sounds where the whole list is so (neko). A reading may follow in brackets, after a slash, a space or a tab, or as Anki keeps it (食[た]べる), or stand before the kanji as in textbooks and dictionaries (はし 橋, はし【橋】), and is taken for one only where the dictionary reads the word so: 水、おちゃ、パン are three words. English and further columns are skipped. A form is taken for its word: たべます is 食べる.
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

A dozen lines in the shapes above were read as they should be. No real export of Anki or Renshuu was at hand, nor when this was written: see As built. An Anki note that starts with a sentence would land under Not found.

Of the beginner's 100 words the first pick was right for 98; き was meant as 木 and ひ as 火, and both show under Could be another word. Of 850 N5 and N4 words typed in kana alone, it was right for 811.

**An empty box** says so and stays where it is; so does a list in English. **A long list** is taken whole up to 20,000 lines, and the rest is said to be left over. All of its words count as known at once, but Reviews ask 200 a day at most, so checking 4,585 takes about a month.

## I knew this, on New's own pages

Lessons and the Dictionary had a key I know this, and New had none. So whoever knew a word that wasn't on their list, or the first fifty grammar points, spent a day's places on them. In New the key marks a word known by hand in the spelling shown, and a grammar point as Lessons does (reason `lesson`), to be checked within three weeks, and the next one comes up in its place. Tried on the test pack: neither took a place. With `hand`, a grammar point would come back in Lessons.

It says **knew**, there and in Lessons, because it is read after the lesson: I know this would also fit somebody who has just learned it, which 014 keeps off the Dictionary's lessons for that reason.

It takes the place of two things: v1's list of all grammar to tick through before the first day, and I know this on a hundred pages of the Dictionary. Nobody has to judge themselves up front, only say so when the thing is in front of them.

## What it changed in the decisions

- **v1.** Accounts are made on the first screen; the command stays, and also gives an account a new password, since nothing here sends mail. Start's three steps become these screens: no Renshuu key, no grammar list, no result page.
- **005, First run.** "Beginners start with kana" becomes: beginners are told that they need kana first. Importing cards from another app stays there, for later.
- **014.** Words come from a pasted list too. I knew this stands on every page of New, and Lessons' key is worded so too (steps 4 and 5). Its first question, its reading check and its list stay for later.
- **013.** Events: Marked with the reason `lesson` comes from New too. Settings: the time zone is the browser's when the account is made, and changes only under You.
- **Glossary.** Word list: words a learner pastes because they know them already; each is marked known by hand.

No change to `core/`, no new kind of event, no new pack, no new dependency.

## What it took, as planned

- **Server:** making an account with its zone and its first session; reading a list and matching it, which moves from `integrations/wordlist.py` to `langs/ja/`, where the API may use it. The marks go in as events, by the route there is; taking a list back retracts them.
- **Web:** a folder `features/start/` with four screens; two new primitives, a box for many lines and words to tick; the key in New; From your list over the check of a word marked known; the box on You.
- **Tests:** lists as Anki, Renshuu and textbooks write them, each with what must be found; a list pasted twice; an account made at 1 AM in Istanbul has Istanbul's day; I knew this in New takes no place, and its lesson doesn't come back. One scene in the walkthrough.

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

## As built (1 January 2027)

- **Where it is.** The screens are in `web/src/features/start/`, the box for many lines and the words to tick in `ui/Lines` and `ui/Ticks`. The server has `api/sign_up.py`, `api/word_lists.py` and `store/word_lists.py`; a list is read by `langs/ja/wordlist.py`. No change to `core/`, no new kind of event, no new table, no new dependency.
- **The box under You has a page of its own,** `/you/words`, which You leads to: what was found needs a screen and its keys, and You is long already. The lists themselves, each with Take this list back, stand on You.
- **A list's marks carry its name in their ids** (`word-list/LIST/WORD`). That is how From your list knows its words from one marked in the Dictionary, and how a list is taken back.
- **A word met here before** keeps its tick, greyed, with Yours already beside it, where its line could mean another word too. Lines with nothing new are only counted.
- **A word written out is always taken,** whatever an earlier line may have meant: はし, then 箸, ticks the bridge and the chopsticks. And はし after 箸 still asks. A line is told under In your list twice where an earlier one was taken for the same word.
- **Several words on a line** are each taken, with English beside them or without: 猫 cat, 犬 dog. Of a line with tabs, only the first cell with Japanese.
- **In Latin letters** the English may stand behind the word or in another column (neko cat), several may share a line, and long vowels may be doubled (koohii).
- **What the learner ticked or unticked holds** when they change the list and have it read again.
- **Another word is offered** by how our texts mostly write it, not by the dictionary's first spelling: 彼 no longer offers あれ.
- **A form in kana** (たべます) takes 30 ms to find, so of one list 500 are tried at most. Pasting a book by mistake takes some 20 seconds, not ten minutes, and no single line holds the server up, however long. Forms with kanji have no such limit.
- **The browser remembers** that somebody was signed in, and nothing of whom.
- **Sign in has a link New here?** to the first screen, for a second person on a browser that is known here.
- **The screen with the box, `/start/words`,** opens for whoever is signed in, as somebody new already is there. The three before it lead them to Today.
- **An unknown time zone,** which some browsers name, leaves the account in UTC, as the command does.
- **The command** `api.accounts EMAIL` gives an account that is there a new password, and signs it out everywhere.
- **A saved copy** put back into an account made on the first screen brings its settings too, as it does into one made by the command (`docs/you.md`).

**Who can make an account:** whoever can open the app's address. Started with `--localhost`, that is this computer alone. Started without, it is everybody on the same network. A new account sees and changes nothing of another: a test holds every screen of one against that of an account on an empty server.

**Tried on 1 January 2027,** on the full library of 31 December and a copy of the owner's database, in Edge:

| List | Lines | Words found | Could be another | Not found | Read in |
|---|---|---|---|---|---|
| The beginner's, in kana | 104 | 101 | 11 | 3 | 0.1 s |
| Every word with a page, in kanji | 6,527 | 6,444 | 60 | 2 | 1.2 s |
| 20,300 lines, 300 of them left over | 20,300 | 2 different | 0 | 0 | 0.9 s |

- **With a keyboard** (1 January 2027, after a walk through it in Edge) Enter presses the main key of the first screen and of what was found, and the email and the list take what is typed at once. What was found is left by the list's own entry in the browser's history, so that Back from Today or You leads to a screen.
- **Marking 6,443 words** takes 1.2 seconds, opening Reviews after that as long, and taking them back a third of one.
- **With its reading and its English beside it** a word with a page is taken for the right one in 6,517 of 6,527 lines; in kana alone, 963 of the first 1,000, and 23 more show it under Could be another word.
- **The owner's own screens** were compared before and after, on two copies of their database: Today with its nine lists, the three steps, the Library, the Dictionary with all its lists, You and the settings; then again after thirty answers, and nine days on. Nothing differs but that a card now says it is from no list.
- **Anki and Renshuu:** the shapes their exports have, with Anki's head lines, its decks and tags, its furigana and its HTML, are read in the tests. A real export of either is still to be tried.
- **A fresh agent** held it against this page and the owner's rules, and found twelve things: words of a list lost where an earlier line could mean them, or where several shared a line with English, the learner's ticks forgotten by Change the list, and a key left dead after one failed request were the ones that mattered. Those are mended, each with a test or a scene, and so are the smaller ones, but that `/start/words` stays open to whoever is signed in.
- **The walkthrough** has two scenes for it (`web/tests/start.spec.ts`). On a day that is nearly over the Reviews after a list may hold none yet: the first words come by chance over three weeks.
