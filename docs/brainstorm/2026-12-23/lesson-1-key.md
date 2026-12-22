# Teach, build, read, whole and in one sitting: てもらう (23 December 2026) — spoilers for the owner

The owner: "we wont do a cold read tomorrow. no time for that. do it now". So the read comes straight after the building.
It can say whether the lesson and the building work at all, not whether anything lasts.

Written before any answer. All Japanese is from the data, unedited (`choose-morau.py`), and in no earlier round, except the
building, which is ours. Checked against Tofugu (くれる・あげる・もらう) and Imabi (lesson 100): both have the に person doing it and the subject
receiving it; Tofugu has it as a favour, often asked for; Imabi allows duty and "disfavor", so the lesson says "usually".
Neither sets a plain verb with に beside it; that contrast is ours. Tae Kim's page did not load.

## The lesson, in order

1. もらう is "get", and に marks who it came from: これらの古いコインは彼女にもらった。
2. A deed in place of the thing: 私はある人に家を建ててもらった。
3. The same に, the other direction: 私は、母に手紙を書いた。 / 私は母に白い服をつくってもらった。 Only the end of the sentence tells.
4. Nobody named: 彼は髪を切ってもらった。
5. Two questions to ask: who is getting this, who is doing it.

## Building

Words, with readings: 父, 妹, 車, 写真, 洗う, 撮る, 見せる.

| # | English given | Expected |
|---|---|---|
| 1 | I washed my father's car. | 父の車を洗った。 |
| 2 | I had my father wash the car. | 父に車を洗ってもらった。 |
| 3 | I showed my sister a photo. (start with 妹に) | 妹に写真を見せた。 |
| 4 | My sister showed me a photo. (start with 妹に) | 妹に写真を見せてもらった。 |
| 5 | My father had my sister take a photo. | 父は妹に写真を撮ってもらった。 |

3 and 4 differ only at the end, and 4's English does not say "had", so it can't be built by copying the English. The bet: 2 and 5
come out right, 4 is the one that slips. Sort the answers by hand first, then give them to `../2026-12-22/judge.py`,
its rules unchanged.

## The read, straight after

| # | Sentence | English | Tests |
|---|---|---|---|
| 1 | 彼にかばんを運んでもらった。 | I had him carry my bag. | てもらう |
| 2 | トムにたくさんのお金を渡した。 | I gave a lot of money to Tom. | plain に |
| 3 | その子供は、その医者に面倒を見てもらっている。 | The child is being taken good care of by the doctor. | てもらう, someone else getting |
| 4 | 彼女は家にエアコンを付けてもらった。 | She had an air conditioner installed in her house. | てもらう, nobody named, に a place |
| 5 | 彼は娘にドレスを買った。 | He bought his daughter a dress. | plain に |
| 6 | 彼に払ってもらっておいしい食事をした。 | I had a good dinner at his expense. | てもらう inside a longer sentence |

The bar: three or four of 1, 3, 4 and 6 land, with 2 and 5 still read the right way round, and the lesson did what a mention,
pairs and building alone did not. None or one, and it didn't. Two says nothing either way. If 2 or 5 turns round, the
lesson taught "に is the one doing it" too widely.
