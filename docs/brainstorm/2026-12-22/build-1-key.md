# Building, set 1 (22 December 2026) — spoilers for the owner

Question: when the learner builds a sentence from given words, how often could plain code tell whether it is
right? Not a test of learning. The six are mine, not from the data, all from 母, 手紙, 書く and at most one more
word, so neither the words nor a repeated pattern gives the form away.

| # | English given | Expected | Also right |
|---|---|---|---|
| 1 | I wrote my mother a letter. | 母に手紙を書いた。 | 私は in front; 書きました; 手紙を母に |
| 2 | This is the letter my mother wrote. | これは母が書いた手紙です。 | 母の書いた手紙; だ |
| 3 | I had my mother write a letter. | 母に手紙を書いてもらった。 | 私は; もらいました |
| 4 | I like writing letters. | 手紙を書くのが好きです。 | 書くことが好き; だ |
| 5 | My mother wrote me a letter. | 母が手紙を書いてくれた。 | 母が私に手紙を書いた; 母は; くれました |
| 6 | I want to write my mother a letter. | 母に手紙を書きたい。 | 書きたいです; 私は |

Sort each answer, before looking at whether it is right:
- A: the same as the expected one once 私は, politeness and word order are set aside. Code can pass it.
- B: right, but built another way (5 is the likely one). Code would fail it wrongly.
- C: wrong, and a joint differs from the expected one. Code can point at the joint.
- D: wrong in a way code could not see.

If B and D are rare, code can judge. If B is common, the English does not pin the Japanese down and the sentences
have to be chosen for that, or the learner judges with the real one beside theirs.
