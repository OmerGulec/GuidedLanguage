# Checking a batch of words

Somebody else wrote these. GuidedLanguage teaches Japanese to English readers who know kana; no model runs in the app, so what gets past you is what every
learner is told. Two parts, in this order. Open no file but those named.

**1. Blind.** Read `questions.md`: a real sentence with a word taken out, its English, and the choices. For each, name every choice a careful native reader could accept in that
gap with that English, not only the best one. Write `blind.json`: `{"1": ["冬"], "2": ["飛んで", "走って"]}`. Do this before you open anything else, and don't change it after.

**2. The rest.** Read `review.md`: all that a learner sees, the gap questions with their answers in brackets. Look for what is wrong, not for what you would have put otherwise:
- a kanji card, a reading, a meaning or a line under `mixed` or `not` that isn't true, or isn't always true;
- a hook that teaches a wrong reading (long for short, voiced for plain), has wrong Japanese, tells a made-up origin as fact, or doesn't lead to the meaning;
- a wrong reading that is a real reading of the word;
- a meaning under `wrong` that would be a fair translation of the word, or is not what that word means;
- a sentence whose English misleads about the word;
- a gap that asks for another meaning than the page gives, or in nearly the same sentence as the page's: take another listed in `words.md` (`asked`, by its number, with `answer` and
  `forms`), or null where none is fair;
- a gap whose answer comes from a set phrase, or from the rest of the sentence, and not from the word. Another agent judges every gap for this by `fair.md`; name what you see, and make sure that what
  you change would pass there.

Then write `corrections.json`, looking up in `words.md` only the words that need another sentence: for each fault, and for each question where you accepted more than one choice or none, the word with only the fields that change, in
the format of `brief.md`, and the fault in a few words. A list or an object is replaced whole. Taking other wrong words means `wrong`, and `forms` where it has them. Where a wrong word is good but the meaning given for it is not,
keep it and give the meaning in `wrong_means`. Where the sentences don't hold the word at all, since the analyser took another for it (1日, read いちにち, listed
under 日, か; 帰る listed under 返る), the word is not taught: give `"left_out": "why"` and nothing else.

```json
{"kanji": {}, "words": [{"word": "世界", "fault": "社会 could stand there too", "wrong": ["宇宙", "視界", "国"]}]}
```

Nothing to correct is a fair answer: an empty list. UTF-8 JSON.
