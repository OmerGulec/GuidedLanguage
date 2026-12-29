# What to write for words' other spellings

GuidedLanguage teaches Japanese to English readers who know kana. Many words are written in more than one way: わかる and 分かる, 見る and 観る. Each spelling here gets a question: the app shows it alone and
asks how it is read, with four readings to pick from. The learner answers in their head first. Most of them **know the word already**, in its usual spelling. No model runs in the app, so what you write is what every learner sees.

Read `words.md` in the batch's folder, and write `written.json` beside it with every spelling, in order, one to a line. Where two words in the batch share a spelling, name both with the reading: `"spelling": "振り（ぶり）"`.

```json
{
  "kanji": {
    "貼": {"means": "to stick on", "word": "貼る", "reading": "はる", "word_means": "to stick, put up"}
  },
  "spellings": [
    {"spelling": "分かる", "wrong": ["かかる", "うかる", "あずかる"], "sentence": 2},
    {"spelling": "観る", "wrong": ["みせる", "にる", "しる"], "narrower": {"means": "to watch (a film, a match)", "wrong": ["to look for", "to listen to", "to show"], "apart": "観る is for what you sit and watch: a film, a play, a match. 見る is for any seeing, and is never wrong."}}
  ]
}
```

**wrong.** Three readings that the learner can't throw out. They know many common words by sound, so if the right one is the only reading that is a word they know, it gives itself away. So:
- at least two of the three are how common words are read, words a learner meets in their first two years;
- each has something to do with this one: a kanji in common, the same kind of thing or act, a near meaning, or a kanji it is taken for; the third may be put together from other sounds its kanji really have;
- each ends in the kana written after the kanji (分かる: かかる, never わける), and has any kana written before or between them (お金: お…);
- they are of a length with the right one, and no three go together against the fourth;
- never a real reading of this spelling: those are listed, and you may know others. Never the same as each other but for a small slip.
The wrong readings listed for the usual spelling may be kept where they are good by these rules; many are not.

**sentence.** Where sentences are listed: the number of the one the learner meets the word in. It shows this meaning of the word plainly, is said the way people talk, is short and easy, and its English is good and says the word's
meaning. The word isn't part of a set phrase. Null only where none will do.

**narrower.** Only where this spelling says less than the word does, or something a little different, so that a reader learns something true from being told: 観る is watching, 速い is fast and never early. Leave it out where the two spellings
mean the same (私達, 気付く, 出来る) or differ only in tone; about 20 of the first hundred have it. Spellings that begin a word (those with sentences) nearly never do.
- `means`: the meaning in this spelling, short. What it or a wrong one says in parentheses is never shown, and often only its first part is, so write nothing there or later that the question needs; `apart` is what the learner reads with the answer.
- `wrong`: three meanings, close in kind, none of them a fair translation, and none the usual spelling's meaning.
- `apart`: at most 25 words in one or two sentences that tell the two spellings apart in use, true every time, in plain words. Say so where the usual spelling is right for both.

**kanji.** One card for each kanji named at the top of `words.md`: what it means in a word or two, and the most familiar word it is in, with that word's reading and meaning. It must be true of every word with that kanji.

Everything about Japanese must be true. UTF-8 JSON, written with one Write call. Then run, from `server/`, `uv run python ../docs/brainstorm/2026-12-28/spellings/spellings.py ask BATCH` with the batch's name, and correct what it names.
