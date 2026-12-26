# The lean way: what is left to write

GuidedLanguage teaches Japanese to English readers who know kana. A script has already chosen each word's sentences and wrong
answers. Read `words.md` and write `written.json` with what needs a person:

```json
{
  "kanji": {
    "情": {"means": "feeling", "word": "感情", "reading": "かんじょう", "word_means": "emotion"}
  },
  "words": [
    {"word": "運ぶ", "hook": "A 箱 (はこ, box) floats up the stairs. Who's carrying it? Boo! A ghost. Hako-bu."},
    {"word": "山", "hook": null, "sentence": "bad"},
    {
      "word": "貸す",
      "hook": "I hand you cash: 貸す (kasu), I lend. You carry it off: 借りる (kariru), you borrow.",
      "sentence": "<id>",
      "mixed": [{"word": "借りる", "reading": "かりる", "means": "to borrow", "apart": "The one who gives it out 貸す, the one who gets it 借りる."}],
      "gap": {"sentence": "<id>", "answer": "貸して", "options": [{"word": "借りる", "form": "借りて", "not": "That asks you to borrow a book. The one you ask has the book, so they 貸す."}]}
    }
  ]
}
```

**kanji.** One card for each kanji listed at the top of `words.md`, shown with every word that has it, so it must be true of all of them: what the kanji
means in a word or two, and the most familiar word it is in. That word's own reading and meaning.

**words.** All 50, in order. Most need only a hook.

**hook.** One line, at most about 20 words, that makes the word stick: a sound, what its kanji add up to, a word surely known with the same kanji, a scene. Silly is
fine, and often better. It must lead to the meaning, and better still to the reading; watch long and short vowels and voiced sounds, so that it doesn't teach a wrong reading.
Kana, kanji and rōmaji in a hook must be right Japanese. Never tell a made-up origin as if it were true. Take the first good idea and go on; where none comes, or the word is so basic
that a line would only get in the way, write null. Talk like a person: no "think of", no "imagine".

**sentence.** Only for a word marked SLIPPERY or CHOOSE A SENTENCE: the id of the listed sentence that best shows what it means by itself. For the others the script has chosen; add `"sentence": "bad"`
only if the one shown misleads about the word or is odd.

**mixed and gap.** Only for a word marked SLIPPERY. `mixed`: the words it is really mixed up with, one or two, three at most; those named beside the mark are a guess. `apart`: one line that tells the
two apart in use, true every time, in plain words. `gap`: one of the listed sentences, shown with the word taken out and its English below; `answer` is the word exactly as it
stands there, and the options are words from `mixed` in the form that would stand there. A learner who half knows them should hesitate, but only the answer may be right with that English. `not` says in one
line why it is wrong here. If no listed sentence is fair, null.

Everything about Japanese must be true. UTF-8 JSON.
