# Checking questions on words' other spellings

Somebody else wrote these. GuidedLanguage teaches Japanese to English readers who know kana; no model runs in the app, so what gets past you is what every learner is told. Two parts, in this order. Open no file but those named.

**1. Blind.** Read `questions.md` in the batch's folder. Each line shows a word as it is written and four choices: how it is read there, or what it means in that spelling. The learner knows a good many common words by sound, and often this very word in another
spelling. For each line:
- name every choice that is right: a real reading of that spelling, or a fair translation of it, not only the best one;
- strike out every other choice that such a learner could throw out without knowing how the spelling is read: it has nothing to do with the word (`stranger`), no Japanese word sounds so or it can't end as the kana written with the kanji do (`impossible`), or the four together
  give the answer away (`shows`: only one of them is a word at all, or three go together and one doesn't). A choice need not be likely. That a learner may happen to know the other word, and so rule it out, is no fault: another word they know is what it should be.

Write `blind.json` before you open anything else, and don't change it after: `{"right": {"1 read": "b", "7 means": "ac"}, "struck": {"1 read": {"d": "stranger: ころ is 頃, a time"}}}`, every line under `right`, only the faulty ones under `struck`.

**2. The rest.** Read `review.md`: for each spelling its reading, its meaning and the word's usual spelling; under it, where the spelling is said to mean something narrower, that meaning and the line that tells the two apart; and the sentence the word is met in, with its English. Then the kanji cards. Look for what is wrong, not for what you would
have put otherwise:
- a line that isn't true, or isn't always true, or calls the usual spelling wrong where it is right;
- a spelling with no such line that needs one, because a learner would take it to mean all that the usual one does;
- a sentence in which the word means something else, that is odd, or whose English is wrong or doesn't say the word;
- a kanji card that isn't true of every word with that kanji.

Then write `corrections.json`: for each line where you found more than one right choice or none, or struck a choice out, and for each fault of the second part, the spelling with only the fields that change, in the format of `brief.md` (read it now), and the fault in a few words. A list or an object is replaced whole. Where two words in the batch share a spelling, name it with its reading: `振り（ぶり）`.
A sentence is changed by its number in `words.md`, where you look up only those spellings.

```json
{"kanji": {}, "spellings": [{"spelling": "聴く", "fault": "ひらく has nothing to do with it", "wrong": ["なく", "かく", "はく"]}]}
```

Nothing to correct is a fair answer: an empty list. UTF-8 JSON.
