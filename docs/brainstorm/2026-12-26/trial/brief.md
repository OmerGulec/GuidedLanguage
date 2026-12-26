# What to write for each word

GuidedLanguage teaches Japanese to English readers who know kana. A new word gets a page: the word, its
reading and meaning, a line to remember it by, its kanji, a real sentence, and the words people mix it up with.
Then it is asked two ways: the word, for its reading and meaning; and a sentence with a gap, for the word. No
model runs in the app, so what is written here is what every learner sees. The learner it is tried on has missed
each of these words 14 to 26 times: whatever they were told before did not stick.

`words.md` has the words. For each: its meanings, the words a computer finds near it, common words its kanji
are in, and real sentences with their ids. The computer goes by shared kanji, sound and English words. It is often wrong, and
it misses what any learner knows (貸す and 借りる). Think like somebody learning Japanese, not like a dictionary.

Write `entries.json`: a list, one object a word, in the order of `words.md`.

```json
{
  "id": "w:1234567",
  "word": "表情",
  "means": "facial expression",
  "hook": "情 (feeling) that has come to the 表 (surface): the look on your face.",
  "kanji": [
    {"kanji": "表", "means": "surface", "word": "表", "reading": "おもて", "word_means": "the front of a thing"},
    {"kanji": "情", "means": "feeling", "word": "感情", "reading": "かんじょう", "word_means": "emotion"}
  ],
  "sentence": "e5e8d5cdb751312a",
  "wrong_readings": ["ひょうせい", "おもてじょう", "ひょうじょ"],
  "wrong_meanings": ["information", "condition", "emotion"],
  "mixed": [{"word": "感情", "reading": "かんじょう", "means": "emotion", "why": "same 情, same ending in sound", "apart": "感情 is what you feel, 表情 is what others see of it."}],
  "gap": {"sentence": "172386ce658f2014", "answer": "表情", "options": [{"word": "感情", "form": "感情", "not": "A dog has emotions too, but the English says expressions."}]},
  "picture": "three faces: happy, angry, sad"
}
```

**means.** The one meaning to learn first, short.

**hook.** One line, at most about 20 words, that would make it stick for somebody who has failed it many times. Whatever works
best for this word: a sound ("Please eat at the *taberu*" for 食べる is the best loved one on another site; don't use it), what its kanji
add up to, a word they surely know with the same kanji, a scene. Silly is fine, and often better. It must lead to
the meaning, and better still to the reading too. Don't tell a made-up origin as if it were true. If nothing good comes, write
null: no hook is better than a weak one. Talk like a person. No "think of", no "imagine that", no slogans.

**kanji.** Each kanji of the word as written there: what it means in a word or two, and the most familiar other word it is in, for a beginner.
Empty for a word in kana.

**sentence.** The id of the sentence listed that best shows what the word means by itself: somebody who covers the word could
nearly guess it. Not simply the shortest. Skip odd or stiff translations.

**wrong_readings.** For a word with kanji: three readings a real learner might give it, all wrong: another reading of the
same kanji, a long vowel cut short or a short one drawn out, a voiced sound for a plain one. None may be a real reading of the word. For a word
in kana: an empty list.

**wrong_meanings.** Three meanings a learner might really choose, those of words it is mixed up with first. None may be a fair
translation of the word.

**mixed.** The words a learner really mixes it up with: up to three, often one, and none (an empty list) when there is no such word.
The reason may be the look, the sound or the meaning. `apart` is one line that tells the two apart in use, true every time, in plain words.
A word that only shares a kanji is not mixed up for that alone.

**gap.** A trick question that is fair. The sentence, one of those listed, is shown with the word taken out and its English below; `answer` is the word
exactly as it stands in the sentence (貸して, not 貸す). `options` are one to three words from `mixed`, in the form that would stand there
(借りて). A learner who half knows them should hesitate, and only the answer may be right: if a Japanese reader could accept an
option with that English, take another sentence. `not` says in one line why it is wrong here. If no listed sentence gives a fair question, write null.

**picture.** What a simple line drawing could show that would be taken for this meaning and no other, in a few words; else null. Most of these words can't be drawn.

Everything about Japanese must be true. Use only the sentences listed, by id. Write the file as UTF-8 JSON, with double quotes inside
strings avoided.
