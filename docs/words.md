# Learning words

Status: built, 26 December 2026; 6,455 words have a page (**As built**, **The run**, **The next thousand**, **Words 2,001 to 3,000**, **Words 3,001 to 4,000**, **Words 4,001 to 5,000**, **The missing N5 to N3 words** and **The N2 words**, below); 465 words are asked in another spelling too (**Other spellings**). Decisions 004 and 013 say the same since the owner's yes that day.

## Why

The owner, 26 December: "our vocab learning system is plainly inferior to renshuu. so i dont even want to use our app currently. that is not a good sign."
Today a new word has a page with its reading, meaning and one sentence, and then one kind of card, seen and marked by the learner: Pass or Fail.

What the owner values in Renshuu:
- "the most useful part of renshuu are the vectors. i do go a bit overboard with them and i havent been able to ascertain what is the sweetspot". They run four: Kanji to Kana, Kana to Kanji,
  Japanese to Meaning, Meaning to Japanese; sentence questions on; 7 new words a day.
- The choices stay hidden: "i have to answer in my head first".
- They named a picture and a mnemonic for the word; then, on our drawing: "thats pretty good i think. pitch accent would be good to have."

## The design, as drawn

`docs/brainstorm/2026-12-26/word-round.html` (opens by itself; Enter, 1 to 4, d, g):

1. **New word:** the word, its reading with the pitch accent drawn over it, its meaning, a line to remember it by, its kanji through words already known, a real sentence, and
   the words it is mixed up with, if any.
2. **Kanji to reading and meaning,** one card, two picks. "Answer in your head first", then Show choices.
3. **Meaning to Japanese:** a real sentence with a gap and its English; which word goes in.
4. **After each answer** the whole entry. The app marks the pick; "I guessed" turns a right one into a miss.
5. **Missed a lot:** the word is set beside its relatives with what tells them apart, then asked against them from its kana.

Two ways to ask every word, more only for words that keep being missed. A right answer one way should put off the other, or two cards a word double the reviews.
The app could also keep which wrong answer was picked and ask that pair again: it needs no model and learns this learner's own mix-ups.

## What the owner's history says

From their Renshuu answers, 27,529 reviews (in `data/users.sqlite`; without Kana to Kanji, which the import leaves out):
- Asked from its meaning for the first time, a word was right 81% of the time if its kanji side was last right, 63% if not; 86% over all practice. Knowing it one way gives most of the other.
- Shown in kanji 79% right, in kana 87%, from the meaning 86%.
- A tenth of the cards make 48% of the misses. Of the 45 words missed most about five could be drawn, so pictures will not save them.
- Two-kanji words that share a kanji with many learned words go better, not worse. Yet from the meaning, when a word is missed one sharing its kanji is missed the same day 29% of
  the time, against 21% for an unrelated one. So: lead with the kanji already known from another word, and warn of a mix-up only for a real pair.
- Learning relatives within three weeks of each other made no difference.

Then, the same day, what a right answer one way is worth for the other, from the same reviews replayed through the scheduler. A card is overdue when its own answers put its recall chance under 80%:

| Overdue, and asked from | the other side had kept it at 90% | it had not |
|---|---|---|
| its meaning | 88% right (890 reviews) | 68% (1,232) |
| its kanji | 64% right (870) | 61% (2,796) |

So being asked from the kanji keeps the meaning side alive, and being asked from the meaning does nothing for the kanji side. One memory for both ways, fed by every answer, predicts the meaning side a little better than its own answers do (log loss 0.368 against 0.382) and the kanji side much worse (0.568 against 0.497).

## As built

What a learner meets, for a word with a page:
1. **New word:** the page of the drawing, without the picture and the sound. A word without a page keeps what the dictionary gives.
2. **From its spelling** (the card `recognize`): the reading and the meaning, both picked, both right for a pass; a word in kana is asked its meaning alone. The choices open on Show choices. A meaning is offered without what it says in parentheses and often as its first part alone; the answer shows it whole (**The choices of a question**, below).
3. **From its meaning** (the card `gap`, new): the word is picked for a gap in a real sentence. It is first asked three days or more after the last answer, once the spelling card has graduated, in Reviews.
4. **After an answer** the whole page, with why a word picked wrongly does not fit where that was written, and when the card comes back. "I guessed" and "I don't know" are misses. What was picked is kept with the answer, so the pairs a learner mixes up can be asked again; nothing uses it yet. The sentence is a fresh one, as for every card, or the gap's own.

5. **In another spelling**, once the word is well known: 分かる for わかる, asked for its reading (**Other spellings**, below).
6. **Before it goes away for long** (27 December): once two months have passed, the word is typed into the sentence of its gap question, and read some days later (`docs/typing.md`).

An answer from the spelling counts for the gap card too, right or wrong, and not the other way round. While the spelling card is due, the gap card waits. A gap card starts from the memory the spelling card has.

Reviews a day in the sixth month, simulated on one text in ten with every word asked both ways (two learners at 10 new items a day, one at 7; the learner forgets as the table above says):

| New items a day | One way | Two ways, each on its own | As built |
|---|---|---|---|
| 10 | 108 | 168 | 131 |
| 7 | 75 | 118 | 93 |

`uv run python -m sim.report` has a learner asked both ways.

Where it is: the pages in `content/ja/words/` and a card a kanji in `content/ja/kanji.json`, read when the server starts (`api/word_pages.py`), so a page can be changed without building the pack; how they are made is under **Making the content ahead of time**. す, ソ and オブジェクト are left out, since they should not be taught.

On the owner's account (26 December, read only, when 99 words had a page): Today asks 205 reviews, 17 of them words with a page and 5 of those gap questions. 18 of the 99 are there in a kanji spelling nobody writes (屹度 for きっと, 更に for さらに), since the Renshuu import gives a word shown in kana the dictionary's first kanji; the page is not written for those, so the owner still marks them. The import was fixed on 26 December, and `integrations.renshuu mend` puts right an account filled before (29 December; **Other spellings**).

Not built: "Missed a lot" as drawn (a word missed eight times shows its page again, with its look-alikes, as before), pictures, sound, a hook in the reader's entry.

**What it changed in the decisions** (approved by the owner on 26 December):
- 004: the ladder of a word gains `gap`, second, in every goal: from its meaning, the word picked for a gap in a sentence (typed `cloze` stays Complete's). Grading: a word with a page is answered by picking and marked by the app; "I guessed" is a miss.
- 013, Memory: a card's memory comes from picked answers too; an answer to `recognize` also counts for the word's `gap` card, which starts from its memory. Cards: a rung that unlocked waits the set spacing as the item's other cards do, and `gap` waits while `recognize` is due. Passages: a gap card shows its question's sentence.

## Making the content ahead of time

No model runs in the app, so hooks, mix-ups and trick questions are written once and checked. Two trials, both playable. The owner on their hooks, after playing them (26 December): "they are alright". So a hook is one line on the page, and nothing else is built on hooks:

| | 50 most missed words | 50 ordinary words, lean |
|---|---|---|
| Folder in `docs/brainstorm/2026-12-26/` | `trial/` (`trial.html`) | `lean/` (`lean.html`) |
| Written by Claude | everything | a hook a word, a card a kanji, extra lines for slippery words only |
| Agents' tokens | 360,000 | 170,000 |
| Faults found by the checker | 34 | 10 |
| Trick questions answered blind | 50 of 50, no second answer accepted | 46 of 46, the same |

The owner then read some of them in a table (26 December) and we saw what the lean way had got wrong: for a word not marked slippery the script chose the wrong answers, by shared kanji and rank, so 冬 stood beside 紅, 分 and お店, and about 15 of the 38 such gap questions could be answered without knowing the word. The owner: "Yes, fix them first". So a person's judgement chooses them now, for every word: three wrong words, close in meaning (冬: 夏, 秋, 春), which make the wrong meanings of the first question and the wrong words of the gap. Words with endings stand in the gap with them (飛んで beside 歩いて), so the app no longer says that the choices are in their dictionary form. A word too plain to need a line to remember it by may have none.

Making a batch, from `server/`, each `uv run python` with the script's path in `docs/brainstorm/2026-12-26/lean/`; each batch is a folder there and a file in `content/ja/words/`:
1. `material.py list` writes the commonest words, 5,000 now (`LISTED`). Agents named the slippery ones among them, some 1,180: `slippery.tsv`. For later words `LISTED` is raised and the slippery ones added before a batch is cut.
2. `material.py cut BATCH NUMBER` takes the next words without a page, with sentences chosen by rule and readings a rule makes, for the writer to choose from. Batches can be cut ahead and written side by side.
3. An agent writes `written-1.json` and so on, 50 words to a file, from `brief.md`, `fair.md` and the batch's `words.md`, and runs `build.py BATCH`, which names the faults a script can find.
4. A new agent follows `check.md`: it answers the gap questions blind, naming every choice it could accept, then checks the rest and writes `corrections.json`. It can't be dropped.
5. Two more agents, each by itself, follow `fair.md` with the batch's `judge.md`: must a learner know the word to find the answer? They write `fair.json` and `fair-b.json`, for each question what they saw and then the verdict. Neither wrote the questions nor answered them.
6. `build.py BATCH` again takes the corrections in, compares the blind answers with the key and names what a judge sent back. `build.py mend BATCH...` lists those of several batches in one file, with every sentence there is, and an agent gives each another sentence or other choices in `corrections-2.json`, or `asked` null where none is fair. The script then puts the changed ones again, in `questions-2.md` and `judge-2.md`, for agents that haven't seen them, and so on until none is left. Of what they pass, 20 questions a batch, drawn at random, are read here. `build.py BATCH keep` writes the pages the app reads, and refuses while there is a fault or a question that wasn't answered blind as meant and passed by both judges as it now stands.

7. `readings.py check BATCH` names the wrong readings a script can fault; `readings.py ask BATCH` puts them all in one file for one new agent, who follows `readings.md`: which could a learner rule out without knowing the word?

The writer, the checker and the judge are agent types in `.claude/agents/`, with only the tools they need. A session started in the repository's folder finds them; in another, a general agent is told to follow the file.

**The run** (26 December 2026). Ten batches, 907 words; with the trials 993 words have a page, and 586 kanji a card. Of 868 gap questions 864 were answered blind as meant; three could take a second word (そう beside こう) and were given other words or another sentence, and one had no such word in its sentence and is left out. The checkers wrote about 140 corrections: a wrong meaning that was right too, a line that tells two words apart but isn't always true, a hook that taught a long vowel for a short one. A writer took about 150,000 tokens for 100 words and a checker as many. All of it, with the rework before it, took 59 points of a 5-hour limit and 9 of the week's.

71 words have no gap question, nearly always because the easiest sentences listed for them are the same sentence over again (温泉, 公園, 静か): `by_rule` in `material.py` should list sentences that differ. 14 have no hook, being too plain to need one.

13 words were left out, because the library filed another word's sentences under them (`left_out` in each batch's `corrections.json`). That is mended, and they are in batch `words-11`.

## Past the first 1,000

The app's path aims at the 5,000 commonest words (001), and N2 is put at about 6,000. So 4,000 to 5,000 pages are still to write. Measured on 26 December over the list `material.py` works from:

| Words, by how common | With two clear sentences | With one | Kanji without a card |
|---|---|---|---|
| 1 to 1,000 | 955 | 10 | 0 |
| 1,001 to 2,000 | 878 | 46 | 365 |
| 2,001 to 3,000 | 775 | 86 | 271 |
| 3,001 to 4,000 | 719 | 102 | 200 |
| 4,001 to 5,000 | 644 | 134 | 147 |
| 5,001 to 6,000 | 563 | 150 | 130 |

- **What it costs:** the first run took about 60 points of a 5-hour limit for 1,000 words and 9 of the week's. So the next 4,000 are about two and a half such windows and well over a third of a week; the words up to 6,000, a little over three and nearly half.
- **How soon it is needed:** a new learner has met about 1,000 words after four months. The owner's account already holds 772 of the 993, so it has 221 left to meet, about four weeks at eight words a day; and 650 of the words it holds have no page yet. So a thousand at a time is enough, 1,001 to 2,000 first: 406 of the owner's words are there.
- **Before cutting more:** the words the library files wrongly are fixed and the pack is built (`status.md`, Next), and `material.py` points at that pack and its kept library is made anew (`data/dev/lean-library.pickle`).
- **What the scripts need:** `LISTED` raised and the slippery words of the next thousand named, as `slippery.tsv` has for the first; sentences that differ from one another, not only the easiest (this is what 71 words lack a gap question for); and, since the rarer a word the fewer Tatoeba has, sentences from the chats and stories that have English too, not Tatoeba alone.

## The next thousand

Begun on 26 December, in the evening, on a pack built elsewhere: without the 2,200 or so SCP stories that have no English yet, whose Japanese is not in the repository. So the order of the words differs a little from the app's: 844 of the old list's first 1,000 are in the new one's.

What changed in `material.py`: a word's sentences differ from one another (two that share half their other words are one), so nearly every word has a fair gap; lines from chats and stories fill in where Tatoeba runs out; sentences in the spelling taught come first; a word met nearly only in stories (魔王, or 静音, a name) waits; a wrong reading comes from a word that shares a kanji or is a slip, and else the writer gives it.

**Batch `words-11`:** 104 words, 33 kanji cards, 101 hooks, 102 gap questions. Answered blind, all 102 as meant and no second answer accepted. The checker corrected 2 lines. Read through here, 33 words had a wrong reading that gave itself away (毎年: じゆう), chosen by the script as in every batch before: replaced, and the script no longer does it. The pages of the first 1,000 still have such readings. The writer took 285,000 tokens and the checker 201,000, about 4,700 a word together, against 3,000 in the first run.

**The judges** (the same evening). The owner read nine of the 102 and asked why 基本のキ was weak, then: "i will give the yes if the process catches things like that". Blind answers show that a question has one right answer, not that a learner must know the word to find it. So steps 5 and 6 above. What came of it on this batch:
- The first judge, not told which were known to be weak, sent back 34 of 102, among them the three named to the owner (基本, トマト, 日本語). A second, given what it had passed, the mended ones and eight known weak ones mixed in, found all eight and 12 more. One judge misses what another sees, so there are two.
- In all 43 of the 102 were sent back, by their main fault: a wrong word that falls out by itself 15 (来年 with いました), a loanword 14, an odd sentence or English 6, given away 4, a set phrase 4. Seven more were changed here, three of them because two of the wrong words could be sounded out, which `build.py` now refuses.
- 83 are left, 31 of them changed, each answered blind as meant and passed by both. 19 have no gap question now: 15 loanwords, and 実, そうめん, 対策 and あの人, for which no sentence was fair. Whether loanwords should have one is the owner's to say.
- The six agents took 807,000 tokens, but one that reads 14 questions takes 118,000, nearly all of it its start: so judge 200 or more at a time.

**The rest of the 2,000 commonest** (the same evening, with the owner's yes). Batches `words-12` to `words-15`, 893 words cut: 881 pages, 310 kanji cards, 747 gap questions.
- Of 764 questions the judges sent back 53 (7%, against 42% in `words-11`), since the writer now works from `fair.md` and has five sentences to choose from. 42 of them were mended with another sentence or other words, and 11 dropped; 6 more went with words left out or cut twice, or by the checker.
- The judges were tested without knowing it: clear faults of `words-11` were hidden among the new questions, and the judges found 31 of 36. All 747 were answered blind as meant and passed by both as they stand. 80 of them, drawn at random, were read here, and none was plainly weak.
- 134 words have no gap question: 101 are katakana, nearly all the English word sounded out; the rest had no fair sentence (なさる, ほう, 味噌汁).
- Seven words were left out, for what the library files under them: お家 (read おうち, filed under おいえ), 鬼 (鬼滅), 島 read とう (淡路島), かん (なんでもかんでも) and テン (１０年); あの and さ, among others, were cut twice, which the script no longer does.
- What it took: one agent of 151,000 tokens for the slippery words; for each 200 words or so a writer (270,000 to 290,000), a checker (200,000) and two judges (150,000 to 160,000 each); one agent to mend and three to ask again, 550,000. About 116,000 of each is its start, read from the cache when agents follow each other within five minutes.

**The first 993 words** (the same night, with the owner's yes). Their 922 gap questions were written before there were judges. All went through both; 880 are left, 310 of them changed, each answered blind as meant and passed by both as it stands.
- 338 were sent back (37%), 291 of them by both judges. The faults, some questions having two: a wrong word that falls out by itself 254, an odd sentence or English 53, a loanword 29, given away 24, a set phrase 14. Of 317 put again after mending, 20 came back.
- 42 have no question now: 29 loanwords; あっ, ああ, お (a cry), うわ, ふふ, 寿司, 台風 and 円, which the English line gives away; and その, うち, 過ぎる, 的 and まだまだ, for which nothing was fair.
- 16 questions of the first trial offered one wrong word only, so a guess was right half the time; all have two or three now. That trial is a batch like the others, `lean/trial-1`, but for the wrong meanings it had chosen apart (`wrong_meanings`); `trial/` stays as the record.
- 80 of the finished ones, drawn at random, were read here, 20 from each group of batches, and none was plainly weak.
- Seen on these pages and left: some 290 have a wrong reading that belongs to an unrelated word and gives itself away (夏: ころ), counted by a script; and 描く is taught as えがく while most of its sentences read it かく. Both mended since, below.
- What it took, each agent's start of 114,000 tokens counted in: eight judges 1,480,000, three menders 750,000, and six to answer and judge again, twice, 950,000.

**The wrong readings of the first 993 words** (27 December, the owner: "Fix the readings too"). 753 of the pages ask a reading. A script chose the wrong ones, and it was worse than the 290 counted before:
- 430 pages had a reading of a word with no kanji, meaning or shape in common, by a script that counts a few fair ones too (待つ: もつ); 169 had a vowel drawn out as in no word (車: くるうま). 513 had one or the other.
- In 455 of the 753 the right reading was the one most like the others, since the wrong ones were slips of it: to pick the one in the middle was enough. Now it is so in 67.
- So nearly all were written anew, by the rule that stands in `brief.md`, and held against JMdict: 752 pages changed, only choices, no id and no card.
- One agent judged all 753 blind, with 40 known bad ones and 60 of the later pages hidden among them (`lean/readings/`). It answered every one as meant, no wrong reading was a right one but もうひとたび for もう一度, and it sent back 22: 10 for a word with nothing in common, 11 for a sound no word has (しんる for 寝る), and that one. It found 33 of the 40; most of the seven it passed are weak rather than absurd (僕たち: ひとたち). The 22 were given other choices, held against the dictionary and read here; 20 of them passed when they were judged with the later pages, and 呼ぶ and 眠る have others since. It took 186,000 tokens.
- Of the 60 later pages 28 were sent back, 18 of them for a drawn-out vowel, so those were mended next.
- 描く stays えがく. JMdict gives that first, and the app prints it over every sentence, so to teach かく the app would contradict itself until its pack is built with another reading. Its sentence is now 彼はよく風景を描く, where えがく is natural; its gap question, 円を描いてくれ, was so already; and the page says that 描く is often read かく too, above all in 絵を描く. かく is never offered as wrong.

**Those of the later 985 pages** (27 December, the owner: "Fix those too"). 716 of the pages ask a reading; all have new wrong ones, by the same rule and held against JMdict.
- The right reading was in the middle in 555 of the 716. Now it is so in 85, in six of them by more than a kana.
- One agent judged all 716 blind, with 40 known bad ones and the 22 replaced before hidden among them. It answered every one as meant, found 38 of the 40, and sent back 22, and two of the 22 from before (呼ぶ, 眠る): 20 for a word with nothing in common, two for a reading that is real too (我が: われが; 捕まえる: とらまえる), two for what the four show together. It took 180,000 tokens.
- A fresh agent judged the 24 replacements, with eight known bad ones: it found all eight and passed 23. It wavered over 我が (three pronouns with が beside it), which has others again, passed by a third agent. It took 130,000 tokens.
- **死ぬ** asked 死にたかったんです, "I wanted to die", and its batch listed no neutral sentence. It asks another of Tatoeba's now, リンカーンは１８６５年に死んだ, beside 生まれた, 勝った and 負けた: answered blind as meant and found fair by two judges (`lean/words-03/`, round 5). The second liked it better than the plainer 彼は一年前に死んだ, since 死んだ of somebody one knows is blunt.

## Words 2,001 to 3,000

The evening of 27 December, in the cloud, on the pack built that day; the owner: "we need to use the limit up. lets get a move on". Batches `words-16` to `words-20`, 952 words cut: 938 pages, 257 kanji cards, 807 gap questions. With them 2,916 words have a page, 2,517 of them a gap question.
- **How it was run:** one agent named 237 slippery words. Each batch was cut in four parts of 48 words, a file each. One writer did the first part, which was read here before the rest began, then ten did two parts each side by side. Five checkers, ten judges and two readers of the wrong readings then worked at the same time, not one after the other: what a checker changed was put again with what the judges sent back. 36 minutes from the first command to the last page.
- **The judges** sent back 33 of 818 questions (4%): an odd sentence or English 16, a wrong word that falls out by itself 7, given away 5, a set phrase 3, a loanword 3, one for two reasons. 22 were mended with another sentence or other words, 9 have no question now, 主 was left out, and よろしくお願いいたします was sent back three times and has none either. They were tested without knowing it: of 124 known faulty questions of earlier batches, hidden among the new, they found 121.
- All 807 were answered blind as meant and passed by both judges as they stand. 100, drawn at random, were read here, and none was plainly weak.
- **The checkers** corrected 50 words: five questions in which a second word could stand or nearly (いつまでも beside いつも, 博物館 beside 美術館), a meaning given for a wrong word that was another one of its meanings (代表, 甘い), a line telling two words apart that isn't always true (者 and 人).
- **The wrong readings** were written by the rule from the start, and the writers' script named a right reading that stood in the middle, so of 732 it does in none. The judges sent back 15 of them, and three of their replacements; all were answered as meant in the end (two only when asked again) and passed. They found 55 of 56 known bad ones.
- **131 words have no gap question:** 93 are katakana, nearly all the English word sounded out; the rest are given away by their English line (柴犬, 抹茶, 漢字), are a cry (うふふ, ふう), or have no fair sentence (周, 対, 我, 迫る).
- **14 words were left out,** for what the library files under them. Eight have another reading's sentences: 抱く is いだく but every sentence is だく, 間, filed as かん and again as ま, is あいだ, 市場 is いちば and not しじょう, 米 こめ and not べい, 家 け or いえ and not か, 巻 かん and not まき, 主 あるじ and not ぬし. The others are フィフティー (５０), おくち (おうち), くすのき (くすっ), いでる (おいで), おお (the cry) and リング (a title). Past them, 73 of the 3,000 commonest wait because they are met nearly only in stories or have no sentence (騎士, 魔物).
- **What it took:** 36 agents, 6,000,000 tokens, of which some 4,200,000 are their starts, read from the cache when agents begin together. Fewer agents with more words each would take fewer tokens and longer.
- **What changed in the scripts:** a word left out before and taken up again was cut into every batch until the first was checked (笑い); a katakana word that doubles itself (ドンドン) no longer counts as one that is sounded out from English.

## Words 3,001 to 4,000

The same evening, straight after, by the same steps and scripts. Batches `words-21` to `words-25`, 981 words cut: 968 pages, 169 kanji cards, 778 gap questions. With them 3,884 words have a page, 3,295 of them a gap question. 24 minutes.
- **What was told to the writers this time:** what the judges had sent back in the thousand before, and the meaning the page gives for each of their wrong words, which their script now lists. 258 words were named slippery.
- **The judges** sent back 26 of 785 questions (3%): a wrong word that falls out by itself 13, an odd sentence or English 12, a set phrase 2, one for two reasons. 21 were mended, three have no question now (ひょっと, お姉, 収める), and two had been changed by a checker already. Of 124 known faulty questions hidden among them they found 121 again.
- All 778 were answered blind as meant and passed by both judges as they stand. 100, drawn at random, were read here, and none was plainly weak.
- **The checkers** corrected 51 words. New among the faults, since rarer words have fewer sentences: in 17 the sentence shown and the one asked were nearly the same (じっくり考える twice); four lost their question for that or for want of another sentence (スタイル, 爪, 削る, 成果).
- **The wrong readings** of 730 words: four sent back, replaced and passed; three words were misread by the judge and answered as meant when asked again. 45 of 48 known bad ones were found. In none does the right reading stand in the middle.
- **190 words have no gap question:** 130 are katakana, nearly all the English word sounded out; the rest say it in English themselves (お好み焼き, わさび), stand in one phrase only (甲子園, 一気), or have no second fair sentence.
- **13 words were left out:** 性 (せい, but every sentence is しょう or さが), いかれる (行かれる), わ (a cry), ざ (the English "the"), いな (や否や), チェッ (a stammer), フォーティー (40), and six that are only names: ツリー, マザー, シー, スカイ, 楽天, 無印. 91 of the 4,000 commonest wait because they are met nearly only in stories or have no sentence.
- **What it took:** 35 agents, 5,800,000 tokens, some 4,100,000 of them their starts.

## Words 4,001 to 5,000

The night of 27 December, in the cloud, by the same steps; with it the 5,000 commonest words of the path (001) have their pages. Batches `words-26` to `words-30`, 969 words cut: 939 pages, 133 kanji cards, 735 gap questions. With them 4,823 words have a page, 4,030 of them a gap question. The scripts and the tasks of the agents are now in the repository, with their order: `docs/brainstorm/2026-12-27/word-run/`.
- **The judges** sent back 24 of 745 questions (3%), eight of them both: an odd sentence or English 10, a wrong word that falls out by itself 7, given away 4, a loanword 2, one for two reasons. 14 were mended with another sentence or other words, and ten have no question now: 拘束, たやすい, フッ, 寝, バレー, 親子丼, 祝福, リュック, and 名乗る and 大げさ, which were sent back a second time. All 96 known faulty questions hidden among them were found.
- All 735 were answered blind as meant and passed by both judges as they stand. 100, drawn at random, were read here, and none was plainly weak.
- **The checkers** corrected 35 words: three questions in which a second word could stand (一応 beside 一通り, 進める beside 試みる, 誠実 beside 忠実), hooks that gave a kanji a reading it hasn't there (化 in お化け is not け), a wrong reading that is a real one (しょうばく for 小麦). Only one pair of sentences was nearly the same (点数), since the writers had been told that this was the commonest fault before.
- **The wrong readings** of 702 words: 13 were replaced, ten faulted by the readers and five by the checkers; four of the new ones were faulted again, and 見とれる, whose とれる stands there in kana, a third time. Every reading was answered as meant, and all 64 known bad ones were found. In none does the right reading stand in the middle.
- **204 words have no gap question:** 147 are katakana, nearly all the English word sounded out; the rest say it in English themselves (しいたけ, とんかつ), stand only at the end of other words (寺 じ, 制), or have no second fair sentence.
- **30 words were left out,** for what the library files under them:
  - Another reading: 味 (み, but most lines have あじ), 盛り (もり: さかり), 体 (たい: からだ), 何時 (なんどき: なんじ), 殿 (でん: どの).
  - Another word: コーン (the cone, but every line has corn), ワン (one: a dog's bark), まい (a dance: マイ, my), おめでたい (おめでとう), すっ (すっと), やけ (やけに), 汗かき (the verb), 重 (二重, 重い), 付け (日付け), ひえ (the cry), このご (この and ご時世), こ (っこない, 個), っちょ (ちょ, and pieces).
  - Only names, or nearly: トップガン, イオン, ウルトラ, キングダム, グリーン, プライム, クック, パッド, さみ.
  - Taught as grammar, with hardly a line of its own: から, ので, がる.
- 118 of the 5,000 commonest wait because they are met nearly only in stories or have no sentence.
- **What it took:** 34 agents, 6,300,000 tokens, some 4,000,000 of them their starts, in 36 minutes.

## The missing N5 to N3 words

The night of 27 to 28 December, in the cloud, by the same steps. The study lists of N5, N4 and N3 hold about 800 words that our common 5,000 lack; the owner, 27 December: "i am inclined to say yes since it is under 1k to add up to n3 for completion's sake". Batches `words-31` to `words-35`, chosen by id (`word-run/n5-to-n3.tsv`): 658 pages, 120 kanji cards, 524 gap questions. With them 5,481 words have a page, 4,554 of them a gap question. All but five of the 658 stand past place 5,000 of our count, and the Dictionary now counts every word with a page.

| Of the whole list | Before | Now |
|---|---|---|
| N5 | 88% | 93% |
| N4 | 83% | 96% |
| N3 | 68% | 95% |

What is still missing of N5 is nearly all numbers, days and counters (**Numbers, days and counters**, below). Without those, names and grammar it is 99%, 99% and 96%.

- **Which words.** The owner: "i assume and hope that the words are at least somewhat relevant still right?" So one is in only if a learner reading today's Japanese would be glad of it.
- **Dated words.** The owner: "out of the 23, only those who are superseded by new words should be omitted", since the reason to leave a word out is "to prevent the user from outputting archaic language and embarrassing themselves". This holds for later lists too: a word is left out as dated only where a newer one has replaced it. So 背広 (now スーツ), 飛行場 (空港), 電灯 (電気), 家内 (妻) and 停留所 (バス停, which has a page) are out, with 字引 (辞書) and 生長 (成長); ワープロ, 電報, 下宿 and the rest are in, and their pages say where they are still used.
- **The judges** sent back 18 of 530 questions (3%), ten of them both: an odd sentence or English 8, a wrong word that falls out by itself 7, given away 2, a set phrase 1. 12 were mended, with 予習, which a checker had faulted; 建て, 畳, 茶碗, 助詞, 精巧 and 綴じる have no question now. 111 of the 112 known faulty questions hidden among them were found.
- All 524 were answered blind as meant and passed by both judges as they stand. 80, drawn at random, were read here, and none was plainly weak.
- **The checkers** corrected 25 words.
- **The wrong readings** of 575 words: 24 were replaced. Every reading was answered as meant, and all 56 known bad ones were found. In none does the right reading stand in the middle.
- **134 words have no gap question:** mostly katakana that is the English word, the rest with one sentence or no fair second one.
- **145 words of the lists were left out:**
  - Made of words that are taught already, so the library keeps no entry of its own for them: すぐに, こんなに, 男の人, なぜなら, 何でも and some 35 more. Six of these a learner would want: どうも, おめでとう, いただきます, いらっしゃい, 知らせる, 市場 (いちば); all but いただきます can be had since 30 December (**Words the library mixed up**, below).
  - Only parts of words: 員, 局, 学, 性, 無, 都 (と), 町 (ちょう) and nearly 30 more.
  - Another word or reading under them in the library: 抱く (だく and いだく), 大家 (おおや: たいか), 帰す (きす), 筆 (万年筆), 映える (ばえる), 渦 (コロナ渦), する (擦る), なる (生る), わた, 私用 and a dozen more.
  - Taught in their everyday form: 湯, 茶, 菓子, 土産, 祝い, 尻, 従姉妹, 見舞い, 射す, 申し訳, 蒔く, 年寄り.
  - Too few sentences, or none usable: 銅貨, 暮れ, 卸す, 宛てる, 友好, 溶く, 磁器, 季刊 and some 20 more.
  - The seven replaced by a newer word, above.
- **Checked besides:** each of the 524 typed as its sentence has it and as that is read is right, and none of the 1,571 wrong words beside them passes. The Dictionary was read through the server on the app's own pack: 5,675 words, the last part "past 5,000" with 675. Not looked at in a browser.
- **What it took:** 37 agents, some 6,000,000 tokens.

### New in which order

Since 31 December 2026 New brings the words that have a page first, the most common first, and then the rest in the same way (009; the owner, that day: "Fix all eight", `docs/beginner.md`). Before it, a page made no difference. On the library of that day 103 of the 3,000 most common words have none, 545 of the 5,000, 2,464 of the 8,000 and 8,815 of the 15,000, while 2,070 pages are of words past place 5,000. So a learner that far marked mostly words without a page, and in effect never met the rarer N3 and N2 ones.

A page written later puts its word ahead of all that have none from the next start of the server on. The Dictionary still lists words by how common they are, page or no page.

### Numbers, days and counters

Until 1 January 2027 no number could be taught: the analyser kept a number apart from its counter, and a number is never a word, so the library counted no 一つ though 5,000 of its lines have it. Since then those are words (007, 013; **Linking words, numbers and days**, below).

### The readings over numbers (28 December)

二日 stood as ふたか, 一回 as いちかい, 30分で as ぶん, since the analyser reads a number and its counter each alone. They are now read together (`langs/ja/numbers.py`), and only the printed reading changes: tokens, links, items and occurrences are as they were.
- **`content/ja/counters.tsv`** lists 287 counters: how each is read, how behind 三, 何, 千 and 万, and the numbers read in their own way with it (二日, 四時, 七色). The small っ of いっかい is a rule.
- **A longer word with a number in it** is read as JMdict lists it: 四天王, 一日中, 三日坊主.
- **The words around settle** what has two readings, a rule for each in `langs/ja/number_contexts.py`: 十分 (ten minutes, enough), 一日, 一月, 何時 (なんじ, いつ), 対, 一足, 一行. Without a sign, 一日 is いちにち, 一月 いちがつ and 十分 じゅうぶん. Where two are right, the usual one stands: さんがい, しちじ, じゅっぷん, and はたち for 二十歳, as the counters lesson teaches.
- **何** is なん before だ, で, と, の, て and な. Its entry lists only なに, so 何の stood as なにの.
- **言う** is いう, no longer ゆう, which the analyser gives behind some words (`content/ja/readings.tsv`): 1,833 places on the pack of 28 December, and 42 in the lessons. ゆう in kana and 結う are as they were.
- **Over digits** a reading is printed only where number and counter are one word: 2[ふつ]日[か].
- **`content/ja/reading-checks.tsv`** holds a sentence for each case; the pack build fails when one is printed otherwise.

Measured on the pack of 27 December: 17,403 places in 16,731 of its 829,340 passages are printed otherwise, 942 of them only with a reading added over digits, and 450 of the 25,630 runs of Japanese in the lessons. Of the 76,749 places where the library has a word that JMdict lists beginning with a number or 何, 65,906 were printed as listed and 76,050 are; most of the rest are right too (何時ごろ is listed only as いつごろ). Two agents that hadn't seen the rules read 580 places drawn by script, not told which had changed, with 40 old readings among them: 266 of the 270 changed places are right over the number, and none of the 270 unchanged ones is wrong there.

Still wrong or a guess:
- 十分 for ten minutes with no sign of time: 十分は祈っていた, 十分休む.
- 一月 for a month with none: 一月に一つか二つ.
- 何で where it asks by what means (何で食べますか) is なんで, which is said too.
- 三重 is みえ, the prefecture, also in 三重の虹; 五分 in 五分の実力 is ごふん; 三方六, a cake, is さんぼうろく.
- Beside a number the analyser takes some words for others, and these stay: 一日中雨 (う, 36 places), ２度行ったことがある (おこなった), 一日家にいた (や).
- 何時 and 何人 were filed under いつ and なにじん till 30 December (**Words the library mixed up**, below).

## The N2 words

Written on 29 December 2026, on the stick, on the pack built that morning, by the same steps as **The missing N5 to N3 words**. The owner, 28 December: "do we have a plan to bridge the gap from 5k to 6.5k?" Batches `words-36` to `words-40`, 993 words chosen by id (`word-run/n2.tsv`): 974 pages, 138 kanji cards, 754 gap questions. With them 6,455 words have a page, 5,308 of them a gap question.
- **The judges** sent back 21 of 765 questions (3%), eight of them both: an odd sentence or English 9, a wrong word that falls out by itself 5, a loanword 3, given away 3, a set phrase 1. 12 were mended, two of them (醜い, 規律) only at the second try, and nine have no question now: ミシン, ビニール, コンセント, マフラー, 武士, 座布団, 強気, 回数券, 初旬. 110 of the 112 known faulty questions hidden among them were found.
- All 754 were answered blind as meant and passed by both judges as they stand. 100, drawn at random, were read here, and none was plainly weak.
- **The checkers** answered 763 of the 765 as meant; in the other two a second word could stand (訓練 beside 規律, 縦 beside 南北). They corrected 100 words, more than half of them because the page didn't say that the word is stiff or old-fashioned.
- **The wrong readings** of 823 words: 28 were replaced, one of them (家主) three times. Four words were misread by a judge and answered as meant when asked again. 62 of the 64 known bad ones were found. In none does the right reading stand in the middle.
- **220 words have no gap question:** 74 are katakana, nearly all the English word sounded out; the rest have one sentence, or no fair second one.
- **Checked besides:** each of the 754 typed as its sentence has it and as that is read is right, and none of the wrong words beside them passes. Not looked at in a browser.
- **What it took:** 37 agents, some 3,900,000 tokens, in 40 minutes: 63 points of a 5-hour limit and 10 of the week's, the session that ran them counted in.

**How stiff a word is** stands at the end of its memory line: 用途, "Stiff: in speech 使い道 (つかいみち)." The writers and checkers had put it in the meaning, but that is shown among three wrong ones, where the only one with such a remark is the right one. Some 150 were moved; `writer.md` and `checker.md` say so now.

**Mended since:** the same held for any parenthesis. On 1,054 of the 6,455 pages, 254 of them new, the right meaning was the only one of the four with one (**The choices of a question**, below).

**19 words were left out,** for what the library files under them:
- **Another word:** おめでたい (おめでとう), のり (glue, but nearly always 海苔), かな (言わずもがな and the ending かな), こん (紺, but nearly always コン, as in セミコン), かま (が and まもなく, cut wrongly), しま (縞, but nearly always お願いします cut short), いど (緯度, but ソロイド), げんさん (原産, but a man called ゲンさん), さじ (サジー, a fruit), くるむ (くるん, and 来る with みたい), 好き好き (すきすき, "I love it", and not すきずき), 腰掛け (the verb 腰掛ける).
- **Another reading:** 目下 (めした: もっか), 臍 (へそ: ほぞ), 生花 (いけばな, but written so it is せいか, fresh flowers; flower arranging is 生け花).
- **Only inside longer words:** 自治 (学生自治委員会), 煎る (炒り方, 浅煎り).
- **Only the title of a novel,** or nearly: 坊ちゃん.
- **No usable sentence:** 斬る.

**To put right before the next pack,** so that these can be taught: 緯度, 紺, 縞, 原産 and 生け花 in kanji, and のり apart from 海苔. And two words are printed with their other reading over every sentence or nearly: 白髪 (しらが) as はくはつ, 船便 (ふなびん) as せんびん. Both are right, and their pages say so, but the app seems to contradict itself; a line each in `content/ja/readings.tsv` would do. **Done on 30 December** (**Words the library mixed up**, below), 生花 and 縞 aside.

Which words these are was settled on 28 December. Of 1,237 on the lists without a page 244 stay out:
- **Too few sentences,** under two with English (160), or no entry of their own in the library (14): greetings that are made of taught words (おかげさまで, かしこまりました, お大事に), それなのに, とっくに, 応ずる, 五十音, 北極. What a learner would want of them could come as phrases, before a pack is built.
- **Parts of words** (49): 再, 非, 最, 諸, 料, 費, 史, 団, 圏, and 民主, 高等, スクール, ウーマン, which stand nearly only in longer words.
- **Taught in another form** (11): 水曜 (水曜日), 命ずる, 生ずる, 信ずる, 通ずる (the じる forms), めでたい (as おめでたい, which was left out above), 逆さ (逆さま is in), 手洗い, 盆, お帰り, ついで.
- **Replaced by a newer word** (8), the owner's rule above: スチュワーデス, 便所, 助教授, インキ, ちり紙, 貸間, オートメーション, 祭日.
- **Another word under it in the library** (2): バイバイ (売買), 塩辛 for "salty" (塩辛い is in).

## Words the library mixed up

30 December 2026. The lists above left words out one after another because the library files another word's sentences under them, or prints another reading. The owner dislikes mending such things singly ("any reason why youre piecemealing the fix like this?"), so all 1,045,809 passages were gone through for the kind and mended in one change.
- **Kanji that write two words** (homographs): the analyser reads nearly all of them one way wherever they stand, 空く always あく, 額 always がく. `content/ja/homographs.tsv` says for 41 of them which it is by the words around it: a stomach is すく, sweat is on a ひたい. Among them all of those named above: 抱く, 間, 市場, 米, 家, 巻, 主, 性, 味, 盛り, 体, 何時, 殿, 何人, お家, 島.
- **Usual readings of whole words** (`readings.tsv`): しらが, ふなびん, おととい, ふじさん, とりにく and some 60 more, also where the word is made of parts. A form of a word keeps the sound that changed: 注意深く is ちゅういぶかく.
- **Kana that only sounds alike:** a foreign word or a name is no native word (トム was 富む, エコ 依怙, アラタ 新た), a sound is the word it makes with its と (さらっと was 皿), and 10 in figures is no テン. `links.tsv` names the rest: のり is seaweed, コーン corn, オタク, コク, サビ.
- **Words of their own now:** どうも, おめでとう, いらっしゃい, 知らせる, おいで, やけに, たかが, くれぐれも, なんだかんだ, ほっとく, 放っておく.
- **`link-checks.tsv` and `reading-checks.tsv`** hold a sentence for each kind; the pack build fails when one goes wrong.

Measured on two packs built from the same sources, before and after: 17,359 places in 15,482 passages are filed under another word, and 12,236 readings in 11,402 passages are printed otherwise. The passages are the same, and what moved is what the rules name. No sentence on a word page lost its word, and 28 of them are printed as their page reads the word now, which they were not. An agent that hadn't seen the rules' making read 220 of the places drawn at random: 203 right, 11 no better, 7 wrong; the faults it named are mended, and so are five sentences of pages that the first build had taken a word from (そっか, パッと).

Left as they are:
- いただきます, said by itself in 12 places only.
- 生花 and 生け花, one entry in JMdict.
- 縞: 30 of its 42 places are the しま of お願いしま～す, cut off by the mark behind it (mended on 1 January 2027).
- A native word in katakana stays with its kanji: アリ is mostly あり, ヒレ is 鰭.
- A few of the rules guess: 米 before a name or a word of the news is America, 側 is そば only before に, で and へ, 辛い is からい near food.
- Pieces of names written in katakana are no word now, and a few native words written so with them (オカネ).
- Numbers, days and counters (words since 1 January 2027, below).

**Their pages** (31 December, in the night, on a library built with these mends): batches `words-41` and `words-42`, 74 words chosen by id (`word-run/freed.tsv`): 72 pages, 3 kanji cards, 50 gap questions. With them 6,527 words have a page, 5,358 of them a gap question.
- **The judges** sent back 3 of 53 questions, two of them both; asked again with two that the checker had changed, two passed and two did not. 家 (け), どうも and ちょびっと have none now. 31 of the 32 known faulty questions hidden among them were found, and 15 of 16 the second time. All 50 were answered blind as meant and passed by both as they stand, and 40 were read here.
- **The wrong readings** of 33 words: all answered as meant, none replaced; 19 of 20 known bad ones were found. In none does the right reading stand in the middle.
- **22 words have no gap question:** 間 (ま), とうに, 実, 家, ナン, からっと, ふっと, たかが, 軽々, 艶やか, チヂミ, 糊, どうも, 通り, 漁る, マイ, コーン, ひび, エコ, 闇夜, キュッと, ちょびっと: loanwords, or without two fair sentences that differ.
- **Left out:** 主 (しゅ), only in 主として and 主たる; ばつ (×), whose two sentences are of a divorce; 殿, 皇女 and 以て, nearly only in stories; 心中 (しんちゅう), 原産, 角 (つの) and おいでになる, without two usable sentences; ベット, ベッド misspelled; ドキッと, ピリッと, ニコッと and other sounds past the 14,700 commonest; pieces of names (サン, レイ, オブ, メイ); and 巻 (かん), 何時 (なんじ), 何人, 何分 and 一足, which wait with the numbers and counters.
- **Mended on the way,** where the writers found another word's sentence: 米 is べい before 消費者 and some 20 more words of the news, どのくらい was under 殿 behind a noun, 昨日通りで is the street, a child in somebody's 腕 is だく, and とうに is spelled in kana.
- **What it took:** nine agents, some 1,300,000 tokens.

## Linking words, numbers and days

1 January 2027; the owner, 31 December: "Fix all eight", gaps 4 and 5 of `docs/beginner.md`. One change for all of them, tried on all 1,045,809 passages before the library was compiled.

**Linking words** are set phrases (`content/ja/phrases.tsv`), most of them only where they open a clause, which a ^ says there. So ところが is "but" in ところが、違う and a place in いいところがある.
- **Words now:** ところが, ところで, そこで, すると, したがって, よって, なぜなら, なぜならば, または, ならびに, それなのに, しかしながら, かといって, それでは, では, それと, 要は, というのも, ていうか. And いくつか ("some"), 今一つ ("not quite") and 真っ二つ ("right in two"), which the numbers would have cut.
- **そこで, それと and というのも** only with a comma behind them: without one, そこで is as often "there".
- **Left to their lessons,** which teach them by name: でも, だから, だが, だけど, だって, ですから, なので, それなら, それどころか, それにしても, ゆえに, いずれにせよ.
- **Left out:** ってか, つか and というのは, wrong too often even where they open a clause; そうして, そのため, その結果, そうしたら, なのに, でないと, which say what their parts say.
- **A phrase listed in a form of its own** is found in no other: 別だ stood under 別に and 滅多な under めったに, 96 places.

**Numbers** are words with what they count where the two are read in their own way, 47 of them in `content/ja/number-words.tsv`, found however they are written (2日, ２日, ひとつ):
- 一つ to 九つ, 一つ一つ, いくつ and 何一つ;
- 一日 (ついたち, いちにち), 二日 to 十日, 十四日, 二十日, 二十四日, 数日, 一日中, 二日酔い, 三日坊主, 一晩, 一晩中;
- 一人, 二人, 四人, 何人, 二十歳 (はたち);
- 一月 (ひとつき), 四月, 七月, 九月, 四年, 四年生;
- 四時, 七時, 九時, 何時 (なんじ).

Any other is a number and its counter, as before: 六時, 三人, 五月. 20歳 in figures is as often にじゅっさい and stays one too. A reading stands over the whole word now: 2日[ふつか], where it was 2[ふつ]日[か]. In 二、三日 the 三日 is a number still, and 三つ目 is read みっつめ.

**Measured:** 23,513 places in 22,554 passages are filed anew, and nothing else moved but 別だ and its like and the しま of お願いしま～す. No id is gone, so every card resolves. Two agents that hadn't seen the rules each read places drawn at random. The first found 151 of 160 right, and なぜだか under なぜなら, 寄ってみない under よって, 今一つ under 一つ. Those were mended, and the second, with a new sample, found 194 of 200 right, 2 no better and 4 wrong; of five of each linking word, 99 of 100.

Still wrong or a guess:
- それでは for "with that": それでは満足できない.
- 何時 without a particle, which may be いつ: 何時お戻りになりますか.
- 二つ名 (an alias), and 二つ折り and 一人暮し, whose number is taken for itself.
- A sentence pasted into the Dictionary is taken apart without the set phrases, old and new: ところが、 is listed there as ところ. Typed alone the word is found, and a tap in the Library names it.

**Their pages:** batch `words-43`, 65 words (`word-run/linking-and-numbers.tsv`): every word above that had no page but ならびに and なぜならば, which hardly occur, and 縞, which the mend of しま～す has made a word. 3 kanji cards (六, 七, 九), 44 gap questions. With them 6,592 words have a page, 5,402 of them a gap question.
- **No gap question** for 21: 16 numbers whose sentence has the answer in figures (３日, three days), なぜなら, それなのに and というのも, which their own kana give away or for which no wrong choice stands, そこで and 縞, which have one good sentence each.
- **The judges** sent back 5 of 48, and 2 again of the 4 asked anew. All 44 were answered blind as meant and passed by both.
- **Wrong readings:** the judge struck choices of 4 in 46; they are replaced, and weren't judged again.
- **A fresh reader** of all 65 found 61 right. しま, したがって, 九日 and そこで show another sentence since.
- **Three older pages** showed a sentence whose word is now a number's: 時, 日 and 中 show another. つ and 日 (か) keep theirs, being hardly words by themselves any more.

## Easier first sentences

1 January 2027; the owner, 31 December: "Fix all eight", the half of gap 2 of `docs/beginner.md` that was left. Scripts in `docs/brainstorm/2027-01-01/sentences/`, on the library compiled that day with the linking words.

**The sentence a new word is met in** is chosen anew for the first 500 words New brings somebody who starts from kana and 100 words, in the order it brings them now: `easier.py` follows that beginner and, on the morning each word comes, lists the sentences that hold it in the spelling it is met in, by the rules the pages were first chosen by (translated, 8 to 26 characters, standing by itself, the word once, its meaning in the English), the fewest unknowns first. Where one has fewer unknowns than the page's, a reader picked among the best four, or kept the page's, if none was natural, in the page's sense and rightly translated.
- **Changed:** 281 of the 500 sentences a beginner meets: 256 pages, and 25 of the other spellings a word begins with (`content/ja/spellings.json`, 其の, 成る and their like). 35 pages more of words met in kanji first, whose own sentence is shown only where the kanji's isn't.
- **Kept:** 21 where the readers found no easier sentence good; 67 where the library has none easier at all, 31 of them words met in kanji first, since few sentences write 其の or 此の. Of the 500, 26 are met in a sentence with more than one other thing unknown, where 147 were.
- **Read afterwards:** a fresh reader, blind, had 30 of the changed sentences and the 30 they replaced. Readable by a beginner on that day: 27 of the new, 23 of the old. In the page's sense: all. Natural: 29 of each. Two it faulted are mended since (あまり keeps its old sentence, 上がる has another).
- **Measured,** with `meets.py` of `docs/beginner.md`:

| Days | Words | At most one other thing unknown, before | Now | Nothing else unknown, before | Now |
|---|---|---|---|---|---|
| 1 to 7 | 55 | 27 | 82 | 7 | 42 |
| 8 to 14 | 48 | 50 | 90 | 25 | 75 |
| 15 to 30 | 118 | 78 | 97 | 34 | 87 |
| 31 to 60 | 227 | 89 | 97 | 56 | 86 |

- **The same sentence on several pages:** 今日、何食べる？ is now the sentence of both 何 and 食べる, and 今日は何食べる？ that of 今日, all three on the first day.

**Gap questions that waited for years,** since two or more words of their sentence have no page (73 with the new pages): `gaps.py` lists sentences that hold the word in the very form its answer has, so that its wrong choices fit as they are, with at most one word without a page. A reader answered each blind among its four choices and took the plainest where only the right one fits. 52 have another sentence; 21 keep theirs and wait, 16 for want of any sentence, 5 where none was fair (姫 is a nickname in each, 全員 fits beside 各自). A fresh reader found 12 of 12 drawn at random fair, natural and in the page's sense.

**Nothing else changes for a learner:** no id is gone, and an answer keeps the sentence it showed. A page whose sentence the library lacks shows the library's clearest, as before, so the pages run on an older library too.

## The sentence under an answer

1 January 2027. After an answer a word's card shows a sentence of the library's (013, Passages), and about 1 in 16 held another word than the one asked (`docs/status.md`, the walk of 1 January): うみ (sea) in 傷口からうみが出た (pus), 死 in 死ね！, 空 as a name. Among sentences equally readable the shortest was taken, and the shortest lines are where the analyser slips most.

**Now a sentence whose English uses one of the word's meanings comes first,** after the rest known and before one not shown yet, for the sentence under an answer and for a word's examples (`core/passages.py`). Whether it does is worked out as the library is read (`store/pack.py`, about 8 seconds on the full one): the words of the English against those of the dictionary's meanings, each without its ending (swims and swimming meet, went and go don't). 57 of 100 places of a word in a translated sentence pass. Grammar is left as it was, since its English seldom names it.
- **Measured:** `answers.py` took 160 words of somebody who brings 1,400, after a month, half asked in kanji and half in kana, and a reader who didn't know which was which said of each sentence whether it holds the word. Before, 9 of 147 held another word; now 2: えいが in 米英が and 様 in お互い様, where no other sentence of theirs says the meaning either.
- **Left:** sentences for grammar. だ is still first asked in だーれだ？ and です in ですです (the walk's point 7): no English tells those apart. The card for 身体 still shows カラダがふれる once its sentences in kanji are all shown: 013 rotates to the word in kana then on purpose, and a test says so (the walk's point 8). 観る no longer shows 観ました。 "I have.", nor 見る 見ます。 "I do.".

## The choices of a question

**The shape of a choice should not say which is right.** The right one is written with care for its page and the wrong ones are kept short, so it had remarks in parentheses, semicolons, more parts and more letters. On 29 December 2026 the owner asked why these were mended one at a time, so all three kinds of question were measured for every shape at once.

`docs/brainstorm/2026-12-27/word-run/shapes.py` does it, for all pages or for one batch. Its one figure is how often somebody would pick right who sees only the shapes, having learned from other questions what right ones look like. A guess is right in 25%.

| Question, with four choices | Before | Now | The longest choice alone, before and now |
|---|---|---|---|
| Meaning (6,435) | 52% | 34% | 49%, 31% |
| Word for the gap (5,259) | 37% | 35% | 42%, 32% |
| Reading (5,031) | 33% | 33% | 19%, 19% |

Hiding what a meaning says in parentheses had brought the first from 52% to 47%.

**A meaning is cut to fit the others** (`as_choices` in `api/word_pages.py`). The four are offered without what stands in parentheses, their asides, with commas for semicolons, and each with only as many of its parts, from the first, as bring them nearest to one length: 恐れる is "to fear", beside "to forget", "to doubt" and "to laugh", and not "to fear, to be afraid of". No page is changed for it, and new ones need nothing. The answer shows the page, with the whole meaning; a wrong choice that was picked is named as it was offered. The narrower meaning of another spelling is shown nowhere but among the choices, so neither its aside nor a later part that is cut ever is; the line that tells the spellings apart says the same.

**So the first part of a meaning has to say it alone.** Two agents answered 5,983 questions blind as they are now offered, every one that wasn't read so before. In all but one they picked the one meant, and they sent back 102, which were mended, 68 by another wording of the meaning itself:
- **Too short to say it:** "to miss" for 欠かす, "paper" for 論文, "to put up" for 泊める and 差す. Now "to do without", "academic paper" and "to put someone up".
- **A wrong choice that was right too:** "to run away" beside 逃れる, "shiny" beside キラキラ, "to be fixed" and "to get well", which are both なおる.

**A wrong meaning that the dictionary gives for the word itself** can be found by a script: 221 were, and 175 of them are replaced (安心 had "safety", ごまかす "to deceive", 混雑 "confusion"). The 46 left tell a pair apart, as 変える "to change something" and "to change, become different", or are a rare use that nobody would think of (立つ "to run"). `mid.py` names them in a new batch.

**What could not go was written into the words** when the asides were first hidden, in 256 pages: 変える "to change something" and not "to change (something)"; 一切 "not at all", where "(not) at all" would have been offered as "at all"; 潰す "to crush, to pop; to kill (time)".

**237 gap questions have a new wrong word,** in 214 of them at least as long as the right one, which had been the longest or the only one in kana: たいてい stood beside たまに, 毎日 and 時々, and now beside たまに, ゆっくり and 時々. Of 269 so changed, 32 did not pass the blind answers and the two judges, and have their old words back.

**What is left, counted:**
- **Meanings:** where one choice has fewer parts than the others, 309 questions, it is the right one in 45%: 傘 is "umbrella" beside three with a comma.
- **Gap words:** in 473 the right word is still the longest. The shortest choice is the right one in 11%, so it can be ruled out, and a word that shares a kanji with two others is more often right (祖父 beside 祖母 and 叔父). Only other wrong words would change that, and each new one has to be judged in its sentence. Of the 237 new ones 125 have no page of their own (しぶしぶ, 言いふらす), against 10 of those they replaced, so a learner who knows all the others could tell them by that.
- **Readings:** the wrong ones are made from the right one, so where one is the most like all the others it is the right one in 38% (401 questions). Exchanging a wrong reading for one from another word with the same kanji brought the figure to 31%, but with readings anybody would throw out (ひとりひとり beside じんぶんかがく); they stay as they are.

**What holds it:** a test fails when the longest choice is the right one in more than 35%, in meanings or in gaps. `tell_meanings_apart` refuses a page with "(not)" in a meaning, or on which a choice without its asides is empty or says only what another says: the server doesn't start with such a page, and the tests and the scripts that make a batch name it. Whether a choice still means what it should only a reader can tell: `writer.md` and `checker.md` ask for it. The Dictionary finds a word by the dictionary's English too, which has "to change" where the page says "to change something".

## Other spellings

**Why.** A word learned as わかる left 分かる unknown wherever it stood, and a page of such words was not offered. The owner, 28 December: "just a bit confused why wakaru is taught before the kanji version in the first place", then "Kanji first", and "it is very useful to know the kanji of all the kana common ones, as old timey text very commonly uses the 'less common' variants too. sheena ringo lyrics come to mind". The rules are in 002, 004, 009 and 013; the proposal and its measurements are not in the repository.

**What a learner meets:**
- A known word counts in its other spellings while its reading is printed over it.
- A word mostly written in kana, not met yet, begins with its kanji: the page is headed 分かる and says "Mostly written わかる". It is asked its reading and its meaning, as any word in kanji. A word that came with the learner from another app stays in kana, asked there or not.
- A word met in kana already, or learned in another kanji (聴く beside 聞く), gets a card for the other spelling once it is well known, two a day at most: "You know this word in another spelling. How is it read here?" Where the spelling says less than the word, its meaning is asked too, and the page says what tells them apart. Until it is asked, the word's page leaves it out. A spelling the learner didn't get in a text is asked in the reviews from that day.
- Words in Latin letters (YouTube) count as known.

**The content** is `content/ja/spellings.json`, read when the server starts, so it needs no pack: a word's id and spelling, its reading, three wrong ones, whether the word begins with it (`first`), where it says less than the word its meaning, three wrong ones and the line that tells it apart (`narrower`), and a sentence to meet it in. It stands in the order the cards come, the most used first.

**Making a batch**, in `docs/brainstorm/2026-12-28/spellings/` by `spellings.py`, whose head says how: `chosen.tsv` lists the spellings with how often each stands in our library and in how many of 4,000 old works; `cut` gives a writer the word, its real readings and sentences in that spelling (`brief.md`); `ask` puts the questions without their answers to a checker, who answers them blind, strikes out what gives itself away and then reads the rest (`check.md`); `keep` writes the content. `two-readings.md` says, for the spellings that are two words' (君 is きみ, and くん after a name) or mostly say something else than the word's page (兼ねる), what the line that tells them apart is about. A wrong reading is a word the learner knows by sound, since the right one is: beside かかる, うかる and あずかる, わかる has to be read from its kanji.

**The first 106** (29 December): every spelling met 100 times or more in the library whose word is among the 6,500 commonest and which isn't more often another word. 76 words now begin with it, 30 are asked in it later; 16 say less than their word. All 122 questions were answered blind as meant; five wrong readings that no one would take for a word, or that all looked alike, and four entries were mended. 未だ is asked as いまだ, not まだ: two in three of ours are 未だに. 明かり begins its word, whose commonest spelling in our library, 灯, is nearly always the name of a girl in a novel.

**Simulated for 300 days** as built (one regular learner, 10 new a day, nothing known at the start), what they could read of the library at the end and the reviews of the last 30 days:

| | Stories a third readable | Chats a third readable | Reviews a day |
|---|---|---|---|
| Before | 11% | 44% | 148 |
| Counted while the reading is printed | 33% | 61% | 144 |
| And the 106 | 32% | 60% | 150 |
| And every kana word's kanji | 32% | 60% | 146 |

The cards open no more texts, since a printed reading does that already. They are for reading without it: with none printed 28% of the stories open a third, against 11% without the cards. Beginning with the kanji costs nothing that shows: 2,707 words met against 2,738.

**An account filled from Renshuu before 26 December** has kana words filed in kanji (更に for さらに), from answers given in kana. `uv run python -m integrations.renshuu mend EMAIL`, from `server/`, copies the database beside itself and moves those answers to the kana, a day with a wrong one staying a miss; every event is kept, and so is what was answered here in that spelling. The kanji then comes as any other spelling does.

**The kanji of the other kana words** (29 December): all 464 with a page are settled, 359 with a card and 105 left out. With them 465 words are asked in another spelling.
- **Sorted by `sort.md`,** since a script had chosen the spellings in `waiting.tsv`: 出汁 for だし and not 出し, 只管 for ひたすら and not 一向. A second reader went through all 464 without the reasons and would have settled 12 otherwise; six were followed (何時 is in as いつ; どれ位 is out).
- **Left out, in `left-out.tsv` with the reason:** mostly longer forms with nothing new to read (其れでも beside 其れ), spellings that alone are another word (今日は, 本の), and curiosities (米突 for メートル). Seven went only when their questions were checked, since the kana in them leave nothing to choose from: 小っちゃい, じゃが芋, 居らっしゃる, 呆んやり, 行きなり, 縫いぐるみ, 疾っく.
- **306 words begin with their kanji** and 53 are asked in it later, する among them, whose 為る is never written after a noun (勉強する). 60 have a line that tells two readings or two senses apart, and are asked their meaning too: 吐く is つく after 嘘, 振り is ぶり after 三年.
- **Checked:** four batches, each written by one agent and answered blind by another, all 424 questions as meant. Struck out were 32 choices in 18 questions. Mended were 30 entries and 9 kanji cards; every question whose choices changed was answered blind again, 溜める twice. 136 kanji have a card that had none.
- **The cost:** the four writers took 506,000 tokens, the four checkers 373,000, the second reader and the last blind answers 217,000: with the session, 26% of a 5-hour window and 4% of the week.

**Settled: kanji first stays** (the owner, 30 December 2026), for these too. Of the 100 commonest words, 31 now begin with a kanji, and 10 of those in one that today's texts hardly use: それ as 其れ, その as 其の, この as 此の, そう as 然う. That is "Kanji first" to the letter, and the page says "Mostly written それ". The other way was to begin these in kana and ask the kanji once the word is well known, as for the 53.

The cards need no pack, only a pull and the server started again.

## Where the rest could come from

- **Pitch accent:** already in UniDic, which the analyser uses (`aType`): 85% of the 6,000 commonest words have it. A verb read alone in kana can take another verb's (かける).
- **Sound:** none yet. WaniKani's old recordings are said to be open under CC BY-SA 4.0 (their announcement; the repository was not opened). Renshuu's API gives no sound.
- **Pictures:** Renshuu's API gives links, but no terms for reusing them were found, and this repository is public: ask its developer first. Free sets exist for things that can be
  drawn (OpenMoji, Mulberry). The entries name a drawing where one would work.
- **Mnemonics:** not in Renshuu's API as documented (a word has an unexplained `notes`). We write our own.

## Next

In `docs/status.md`. For the words themselves: a gap question for the 71 the first run left without one.

Still open: sound; pictures; asking again the pairs a learner mixes up.
