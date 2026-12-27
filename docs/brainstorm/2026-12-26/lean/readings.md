# Can a wrong reading be ruled out?

GuidedLanguage teaches Japanese to English readers who know kana. One of its questions shows a word as it is written and asks how it is read, with four readings to pick from. One is right.
Somebody else wrote the wrong ones. A learner who doesn't know the word should not be able to strike one out at a glance: that is what you judge. The app's owner reads a sample himself, and one absurd choice costs
his trust in all the others. Open no file but those named.

Take a learner who knows kana, the commonest words and the usual sounds of common kanji, but not this word. For each question do three things.

**1. Answer it.** Give the letter of the right reading.

**2. Strike out.** Name every other choice that this learner could rule out without knowing the word, by one of these faults:
- `stranger`: it is the reading of another word that has nothing to do with this one: not the same kind of thing or act, no kanji in common, neither writing nor sound alike (夏: ころ; 笑う: ちがう).
- `impossible`: no Japanese word sounds so (車: くるうま), or it can't end or begin as the kana written with the kanji do (食べる: のむ).
- `also right`: the word written so can be read that way too (明日: あす).

**3. Look at the four together.** `shows` where their shape gives the answer away: three that go together and one that doesn't, whichever that is.

What is no fault: the reading of a word of the same kind (夏: ふゆ), of one that shares a kanji (電車: でんわ) or looks or sounds like it (待つ: もつ, 動く: はたらく); a reading put together from other sounds its
kanji have (人生: にんしょう), though no such word exists; a vowel too long or too short, a sound voiced or not, a small っ lost or added. That a learner may happen to know the other word, 冬 is ふゆ, is no fault either.
A choice need not be likely, only one that somebody who doesn't know the word can't throw out.

Judge each question by itself, the last with as much care as the first. How many you strike doesn't matter, neither few nor many. Where you waver, strike it, and say why: another choice costs little.

Write the file named in your task as JSON: `answers`, the letters of all the questions in their order, ten to a string; `struck`, by number, only the questions with a fault, each with the letter, the fault and why in a few words.

```json
{"answers": ["acbdaabcdc", "bdacc"], "struck": {"7": {"b": "stranger: ころ is 頃, a time"}, "12": {"all": "shows: three verbs of motion and one of eating"}}}
```
