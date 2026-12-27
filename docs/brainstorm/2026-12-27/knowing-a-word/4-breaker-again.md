All five break. The worst are 3 (one sentence in rule 7 can put 390 to 1,968 reviews on one day) and 5 (rule 2 gives opposite verdicts depending on who builds it).

**How I tested**
- I used the app's own scheduler, its 1,978 word pages, and the test copy of the library (1 passage in 125). All the sentences below are from that copy.
- I read the code, the glossary, `docs/status.md` and a little of the other docs. I did not open the 27 December talk or the notes folder on this plan.
- The load figures are my simulation: one card a word, 1,400 words plus 8 new a day, and a learner who forgets exactly as the scheduler expects. The shrink figures are a single run.
- "Often" is my estimate unless I say it is counted.

## 1. A right answer that it fails

**ひどい** (page: "awful, terrible"). Check: 彼は**ひどく**疲れた様子だった。 The library's English: "He looked quite tired."
1. The learner understands it and types "very".
2. The list has the dictionary's words (cruel, violent, intense, terrible…) and the translators' words. In the five ひどい sentences I have, those are "pretty bad", "hard", "quite" and "bad", and one has nothing. "Very" isn't there.
3. "Very" is exactly the page meaning of とても, so the "another word's meaning" line applies: a fail. "Same idea?" is never reached.
4. Cost: back in 4 days, then on days 132, 154, 201 and 261. That is five extra reviews. The word also counts as hard from then on: after day 261 it waits 159 days, where a pass on day 119 gave 315.

**How often:** I typed answers for 60 random words. Three were at risk. The translators' words or the meanings file saved two (すごい, 違う) and one failed. That is 1 to 2% of checks, or about one a week at 12 checks a day.

**A second way, through rule 3:** この本によって私の人生は**変えられて**しまった。 The learner knows 変える but not the られてしまった ending. They press "I didn't get this" on the word, and 変える fails.
- With the commonest 1,400 words and the first 29 grammar points, only 14% of translated sentences are wholly known. With all 201 points it is 53%.
- For someone short on grammar I'd expect this most reading days.

## 2. A wrong answer that it passes

**自由, believed to mean 無料 (free of charge).** Check: サラダをご**自由**にどうぞ。 "Please help yourself to the salad."
1. The learner thinks "the salad costs nothing" and types "free".
2. The page for 自由 says "free, freedom". It is on the list, so it passes and waits 315 days.
3. The next check could be そこは**自由**です ("We're free to do that"). They type "free" again and it passes again. The check can never find this mistake.

**The same hole elsewhere:**
- One English word covers both halves of 13 verb pairs: change, move, gather, match, turn, give (くれる and あげる), start, break, hide, open, stop, continue, grow.
- It also covers about ten other groups, such as light, cold, kind, close, hard and fall. Together that is about 50 of the 1,978 words.
- Rule 5 calls 割れた and 割った different words, but the check takes "break" for either.
- **How often:** few words, but the mistake lasts for good.

**Through "Same idea?":** 彼は地位に**満足**だ。 The learner types "secure". The app shows "He enjoys his position." They say yes, and "secure" is right for 満足 forever.
- The English often doesn't contain the word at all. Averaged per word, 26% of translations use none of its dictionary words in any sense (counted over 8,015 cases).

**By guessing:** the plan's own example, 行く＿＿はいいか？, gives "ready" without 用意. This is rare in effect: about 5% are forgotten by day 119 and 1 in 5 can be guessed, so about 1 pass in 100.

## 3. A day that buries the learner

**Rule 7, on the day the waits shrink.** On day 365 of my run the learner has about 4,300 words and 67 reviews due a day. If the shrink applies to dates already set:

| Shrink | Due that day | Next two days | Days with more than 200 due |
|---|---|---|---|
| 10% | 390 | 263, 140 | 5 |
| 20% | 694 | 568, 426 | 12 |
| half | 1,968 | 1,824, 1,695 | 183 |

**It can go off for nothing.** I compared the longest-waiting third with the rest, for a learner whose memory is exactly as expected.
- The longest third looks worse in 47% of months by luck alone.
- It looks worse by five points or more in 6% of months, so in 78% of two-year spans it happens at least once.
- The plan gives no threshold and no step size.

**Reading isn't in the plan's load figures.** Rules 3, 4 and 6 aren't counted.
- Each press on a held word costs about five reviews over five months.
- Ten presses a day comes to about 50 more reviews a day, before rule 4's extra questions.

**Two weeks away** (happens to everyone): 680 to 720 due on return, about four days at the 200 cap. On each of the first two days, 112 to 129 of the 200 are typed checks, not 12.

**The owner's first week.** The load figures start "once your pile is gone".
- The pile is 1,072 fading words. Any of them last seen over two months ago comes back as a typed check. I don't know how many that is.
- At 200 a day and 20 seconds each (my guess), that is over an hour a day for five days.

## 4. A word it can't handle

**かける.** The dictionary gives it 25 senses. The five plain uses in the test copy have five different meanings:
- 音楽を**かけて** (play music)
- 火災保険が**かけて**ある (be insured)
- アイロンを**かける** (iron)
- 電話を**かける** (phone)
- お金**かけた** (spend money)

None of them is the first sense, "hang".

1. A meaning starts only once the one before has passed its check on day 119. So the fifth starts on day 476 and is checked on day 595.
2. In the first month the learner reads 私の家には火災保険が**かけて**ある and presses "I didn't get this". The line isn't marked.
3. A week later the app asks the one meaning they've learned, "hang". They know it, so "the next meaning starts". That might be "phone", not "insured".
4. They meet insurance again and press again, and get another wrong meaning. Each press also pulls every meaning they do know back to two months.
5. Meanwhile かける counts as known, so it can sit in the "rest of it known" of another word's check.

**How often:** 282 of the 1,362 page words I could count (21%) have five or more dictionary senses, and 46% have three or more. 出る, 取る, つく and 上がる will behave the same way. Expect it weekly.

**Also:** お and ご have word pages ("polite prefix"). In おすすめおしえてください there is no meaning to type.

## 5. Where two people build two different things

1. **"Another word's meaning" (rule 2): any word, or one the learner knows?** Take 彼は地位に満足だ。 with "proud" typed.
   - *Any word:* 得意's page says "good at, proud", so it fails and is back in 4 days.
   - *Known words, 得意 not learned yet:* it asks "Same idea?", they say yes, it waits 315 days and "proud" is right forever.
   - This matters often: 1,101 of the 1,978 pages share a meaning with another page.
2. **"All waits shrink" (rule 7): dates already set, or only new ones?** With a 10% shrink that is 390 reviews or 70 on the day.
3. **Rule 2 against rule 6.** The learner types "borrow" for 貸す. Rule 2 says fail, back in 4 days. Rule 6 says ask both in a week, "nothing is failed".
4. **Rule 5's message.** For 誰がガラスを＿＿の？ they type われた. The plan calls that "another word", and another word gets "That works too". It doesn't, so the app teaches an error. The plan also never says what a miss here leads to.
5. **Meaning right, reading wrong.** Rule 2 asks both but only says what the meaning does.
6. **When a new meaning starts.** Rule 4 says after the previous check passes, and also at once when a marked line shows it.

## What I tried that held

- **The plan's arithmetic.** Days 59, 119 and 434, 163 cut to 60, 4 days after a miss, and 16 months today all match the scheduler.
- **The two-month stop itself.** It adds only about 5 to 10% more reviews.
- **Typos.** 575 pairs of meanings are one slip apart (wear/hear, talk/walk), but a random slip lands on another word's meaning only 0.7% of the time. The plan should still say which test comes first.
- **Enough sentences for common words.** Even at 29 grammar points I estimate about 30 usable ones per word at ranks 1,000 to 1,400. That estimate runs high, and I can't speak for rarer words.
- **甘い.** Both check sentences separate the two meanings as claimed.
- **準備 for 用意 in rule 5.** The second try handles it.

I changed nothing in the repository.
