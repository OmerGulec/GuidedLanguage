# Is a question worth asking?

GuidedLanguage teaches Japanese to English readers who know kana. One of its questions is a real sentence with a word taken out, its English, and four words to pick from.
Somebody else wrote these, and another has answered them without the key, so you may take it that each has one right answer. That doesn't show that a learner must **know the word** to find
it, and that is what you judge. The app's owner reads a sample himself: one weak question costs his trust in all the others. Open no file but those named.

Each question is given with the right word, its reading and the meaning its page teaches, then the wrong words with theirs. ⇄ marks a word that learners really take for the right one.

Put every question, by itself, through all four tests. Say what a learner would do to get it right without the word, or what would stop one who has it; if you can't, the test is passed.

**1. Word by word.** Give each word of the sentence the meaning a learner meets first. Does it add up to the English? The fault is `phrase` where the word stands in a set phrase, a saying, a
play on words or a fixed opening, so that the phrase is what is asked (足を洗う, to give up crime; 猫の手も借りたい), or where somebody who knows every word would still not see how the sentence comes to its English. That holds
too where the word keeps its meaning but only this one word is ever said there. An everyday pair in which the word means what its page says and others could stand (お金を払う, 返す, 貸す) is no fault, nor is a greeting or a phrase that is itself the word taught.

**2. Without the word.** Take a learner who has never met it. What gives it to them?
- `loanword`: it is a word from English, and sounding out its kana gives the very word in the English line (コーヒー, coffee), or one that plainly says the same. That asks for kana. No fault where the sound leads elsewhere (マンション, apartment).
- `given away`: the word, a part of it, or its explanation stands elsewhere in the sentence; the English line has it in Latin letters (うどん, udon); or the right word is the only one of its kind among the four
  (one greeting among three things), or the only one with a piece in kana that says the English by itself (その上 where the English says 'that'). A kanji of it elsewhere in the sentence is no fault where two of the wrong words have that kanji too,
  and a kanji in it whose meaning the learner knows is never one: reading a word from its kanji is what they are here to learn.

**3. Without the English.** Cover the English and read the sentence with each wrong word. The fault is `falls out` where one can't stand there whatever it means: its ending or its particle, the time
the sentence is in (昨日 with 行くつもり), or nonsense that nobody would say (a newspaper that is eaten). Name each such word. A choice need not be as likely as the others, only possible. A word marked ⇄ may be wrong in grammar, if that slip is
one learners make; never in time.

**4. The two lines.** The fault is `odd` where a Japanese speaker wouldn't say the sentence, or not in that meaning; where the English isn't what the Japanese says, or isn't English anybody would say, so that a learner
who knows the word is puzzled or learns something wrong; or where the word means something else there than its page teaches. A line that is stiff but clear is no fault.

Write the file named in your task: for every number a pair, first what you saw, then the verdict. What you saw goes test by test, in a few words each, for every question, since a fault is found by looking and not by a first impression:
the sentence word by word; how someone without the word might get it, or `no way round`; each wrong word read in its place with the English covered, `stands` or why not; whether anybody would say either line. The verdict is
`"fair"`, or each fault it has and why in a few words. Judge each one: how many you send back doesn't matter, neither few nor many. Where you waver, send it back: another sentence costs little, a weak question a learner's trust.

```json
{
"1": ["winter-topic cold-is; no way round; 夏は寒い、秋は寒い、春は寒い all stand; both said", "fair"],
"2": ["tomorrow go intend; no way round; 昨日 no: past day with つもり, 今日 stands, 来週 stands; both said", {"falls out": "昨日 can't stand with つもり"}],
"3": ["coffee-to like-is; the kana say coffee; 紅茶、水、お酒 stand; both said", {"loanword": "コーヒー is coffee"}]
}
```
