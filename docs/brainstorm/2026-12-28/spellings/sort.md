# Sorting the words that still lack their kanji

`waiting.tsv` holds the 464 words taught in kana that have a kanji spelling and no question yet. A script chose the spelling by its counts alone, so every line has to be read. What comes out goes to the end of `chosen.tsv`, in its columns (`id`, `spelling`, `reading`, `first`, `library`, `old works`), and what stays out to `left-out.tsv` (`id`, `word`, `spelling`, `why`).

The owner decided what it is for (29 December 2026): "i think it is very useful to know the kanji of all the kana common ones, as old timey text very commonly uses the 'less common' variants too. sheena ringo lyrics come to mind", and of a split between common and rare ones: "此処 and 其れ are very common in songs.. so... im not sure about the 290." So a spelling being rare today, or tagged `rK`, is no reason to leave it out.

**The columns.** `library`: how often the spelling stands in our texts of today. `old works`: in how many of 4,000 works of Aozora Bunko the string stands, empty where it wasn't counted. That was a plain search, so it is far too high for a string that is also something else (本の, 正しく, 今日は, 止める, 吐く). `tags`: JMdict's, where `sK` is a spelling it only finds words by and `io` a wrong ending. `others`: the word's other spellings with the same two counts.

**1. The spelling.** The one a reader will meet most, in today's texts, in old ones or in songs, and that is read as this word. The script's choice is often not it:
- not a spelling tagged `sK` or `io` where another is met as well (為 or 為に, not 為め; 極, not 極く; 矢張り, not 矢張);
- not one half in kana where the whole word is met in kanji (上手く行く, not うまく行く);
- not one that is another word (こもる is 籠もる, not 隠る; まして is 況して, not 増して; ひたすら is 只管, not 一向).
Take the counts of the spelling you chose, from `others`.

**2. Left out,** with the reason in a few words:
- nobody writes it, now or then, but as a curiosity: 米突 for メートル, 洋袴 for ズボン, 空オケ for カラオケ, 沈菜 for キムチ, 薔薇薔薇 for バラバラ;
- alone it is nearly always read as another word, so the question would teach the wrong one first: 今日は (きょうは), 本の (ほんの), 正しく (ただしく), 家 for ち;
- it is a longer form of a word that is in, with nothing new to read: 其れでも and 其れなり beside 其れ, 有難うございました beside 有難う. Keep the one most met.

**3. One spelling, two words** (居る いる and おる, 振り ふり and ぶり, 如何 どう and いかが, 何れ どれ and いずれ, 何方 どちら and どなた, 捲る めくる and まくる, 御 ご and お, 家 うち and ち; 貴方 has its question as あなた and 様 as さま, so あんた and よう would be the second). The word it mostly stands for gets the question. The other has one only where texts really write it so and the page can say what tells them apart; else it is left out.

**4. `first`** is 1, so a learner who hasn't met the word begins with the kanji; 0 only where the spelling says less than the word does, or where the word is mostly met in another kanji.

Doubtful from the first count, so look twice: 本の, 今日は, 止まる (とどまる), 止める (やめる), 退く (どく), 空く (すく), 吐く (つく), 何の (どの), 彼の (あの), 私 (あたし), 家 (うち), 何 (なん), 左右 (とにかく), 君 (くん), 開く, 臭い, 下 (もと), 気 (げ), 毎 (ごと), 骨 (こつ), 応, 否.

Then a second reader, who hasn't seen the reasons, goes through both files against this page and names every line they would settle otherwise. Whoever sorted decides, with a reason for each.
