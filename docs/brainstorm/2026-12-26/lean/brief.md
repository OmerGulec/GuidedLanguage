# What to write for a batch of words

GuidedLanguage teaches Japanese to English readers who know kana. Each word gets a page, then is asked two ways: the word alone, for its reading and its
meaning; and a real sentence with a gap and its English, for the word. The learner answers in their head, then picks. No model runs in the app, so what you
write is what every learner sees.

A script has chosen real sentences for each word in `words.md`. Read it, and write beside it `written-1.json`, `written-2.json` and so on, about 50 words to a file, so that together they have every word, in order.
Each file has this form, on one line a word:

```json
{
  "kanji": {
    "情": {"means": "feeling", "word": "感情", "reading": "かんじょう", "word_means": "emotion"}
  },
  "words": [
    {"word": "冬", "hook": "...", "wrong": ["夏", "秋", "春"]},
    {"word": "飛ぶ", "hook": "...", "wrong": ["歩く", "泳ぐ", "走る"], "answer": "飛んで", "forms": ["歩いて", "泳いで", "走って"]},
    {
      "word": "貸す",
      "hook": "I hand you cash: 貸す (かす), I lend. You carry it off: 借りる (かりる), you borrow.",
      "shown": 4,
      "asked": 1,
      "mixed": [{"word": "借りる", "reading": "かりる", "means": "to borrow", "apart": "The one who gives it out 貸す, the one who gets it 借りる."}],
      "wrong": ["借りる", "返す", "売る"],
      "answer": "貸して",
      "forms": ["借りて", "返して", "売って"],
      "why": {"借りて": "That asks you to borrow a book. The one you ask has the book, so they 貸す."}
    }
  ]
}
```

**kanji.** One card for each kanji listed at the top of `words.md`, shown with every word that has it, so it must be true of all of them: what the kanji
means in a word or two, and the most familiar word it is in, with that word's own reading and meaning.

**wrong.** Three words, as a dictionary lists them. They are the wrong choices in both questions: their meanings beside this word's meaning, and the words themselves in the
gap. A learner who doesn't know the word must not be able to rule them out, so they are close: the same kind of thing (winter: summer, autumn, spring; bread: rice, meat,
egg; to fly: to walk, to swim, to run), the opposite, or a word it is really taken for by look or sound (世界: 視界). The same part of speech, and words a learner meets
early. Yet with that sentence and that English, only this word may be right, and no wrong word's meaning may be a fair translation of this one: if a Japanese reader could
accept it in the gap, take another. Two are enough where no third is fair.

**shown and asked.** The numbers of the sentences used: `shown` on the word's page, `asked` with the gap. They are 1 and 2 unless you say otherwise. Read them all, and choose others where one is odd, or its
English doesn't show the word, and always for a word marked SLIPPERY or CHOOSE. `shown` best shows what the word means by itself. `asked` is null where no listed sentence is fair. Never the same for both, nor nearly
the same, and the gap asks for the meaning the page gives, not another one of the word.

The gap must need the word. Another agent judges each by `fair.md` and sends it back where the word stands in a set phrase (基本のキ, 実を言うと), where the rest of the sentence or a loanword's sound gives it
away (日本語 beside 「日本」; トマト, tomato: `asked` is null, as for every word that is its English word sounded out), where a wrong word can't stand there even without the English (昨夜 with つもり, 車を払う), or where the sentence or its English is odd.
Most of what came back lately was `odd`: English that nobody would say, that leaves out or adds something, or that uses the word in a meaning the page doesn't give. Read each line you ask as its first reader would, and take another if anything catches.
At least two of the wrong words must be other than plain katakana, which a learner sounds out.

**answer and forms.** What stands in the sentence in brackets is taken out. Where that is not the word as listed, give `answer`, the word with its endings exactly as it stands in the sentence,
as far as a wrong word would change (飛んで, not 飛ん), and `forms`, the wrong words in the same form, in the order of `wrong`. If only the spelling differs (凄い for すごい), neither is needed.

**hook.** One line, at most about 20 words, that makes the word stick: a sound, what its kanji add up to, a word surely known with the same kanji, a scene. Silly is
fine, and often better. It must lead to the meaning, and better still to the reading; watch long and short vowels and voiced sounds, so that it doesn't teach a wrong reading.
The reader knows kana: a word's reading goes after it in kana, 冬 (ふゆ), a word in kana needs none, and rōmaji stands only where the sound is the joke (shiba-raku). All of it must be right Japanese. Never tell a made-up origin as if it were true. Where nothing good comes, or the word is so basic
that a line would only get in the way, write null. Talk like a person: no "think of", no "imagine".

**mixed.** Only for a word marked SLIPPERY: the words it is really mixed up with, one or two, three at most; those named beside the mark are a guess. `apart`: one line that tells the
two apart in use, true every time, in plain words. They go first in `wrong`, unless they would be right in the gap too.

**why.** Only where the English doesn't make it plain why a wrong word is wrong here: one line, by its form.

**means.** Only where the meaning given would mislead: a better one, as short.

**wrong_means.** The meanings of wrong words come from a dictionary; `review.md`, which the check writes, shows them. Where one is not the meaning you had in mind, give it, by the word: `{"あの": "that (over there)"}`.

**wrong_readings.** Only for a word marked READINGS, where the script found too few; keep those it names if they are good. Three readings a learner could take for the right one, none of them a
real reading of it: a slip (きょうり for きょり), another reading of one of its kanji (にほんにん for 日本人), the reading of the word it is mixed up with (つよい for 弱い). Never the reading of a word that has
nothing to do with it, which gives itself away.

Everything about Japanese must be true. UTF-8 JSON. Then run the check named in your task, and correct what it names.

## Mending

`mend.md` lists the questions that were sent back, by batch: each with its sentences and wrong words as they stand, what was found, and every sentence there is for the word. Give each another sentence, other wrong
words, or both, so that nothing named is left and nothing new comes in: hold the new question to all of `fair.md`. `asked` is null only where no sentence listed can be made fair, not to be done sooner. Where a
judge is plainly mistaken, change something small all the same, or the question can't be put again.

Write in the folder of each batch the file your task names, with only the words you change and in them only the fields that change, but `wrong` always with its `forms`, and `answer` with a new sentence:

```json
{"words": [{"word": "昨日", "asked": 4, "answer": "昨日", "wrong": ["今朝", "一昨日", "先週"], "forms": ["今朝", "一昨日", "先週"]}]}
```
