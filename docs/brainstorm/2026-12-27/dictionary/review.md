# Review of the Dictionary, before it is built

27 December 2026, at the owner's word ("Review it first"). Two fresh reviewers who had not seen the reasoning behind it. The breaker read the plan, the components, the server and the decisions, and ran what it could on the test pack with made-up learners. The outsider said what it would make from the owner's words alone, then went through the seven pictures with a learner's errands. The session that drew it checked each finding. The plan as first written is in this branch's history (dd8c68d).

## What held, and what was changed

| Found by | What was wrong | Now |
|---|---|---|
| Breaker | "I know this" on grammar not met would have pulled that lesson, and up to nine it builds on, into Lessons ahead of the reviews | Not offered there |
| Breaker, outsider | "I forgot this" did nothing for words and grammar known only by a mark, piled up when pressed again, and looked pointless on a word already in the reviews | A failed answer to the card, offered only on what stands as Known; tried on the test pack |
| Breaker | The rule for where an item stands was wrong for nine cases, such as a word asked only in kana, or a page seen and not yet asked | A table of every case in the spec, a test for each |
| Breaker | Misses would have counted typing and listening cards this app never asks, and the 50 most missed would hardly ever change | Only cards the app asks, and the last ten answers |
| Breaker | The Words column would not add up with words past the 5,000 | They get a part of their own |
| Breaker | The 9 background lessons could never stop being "to come" | In no count |
| Outsider | They looked like headings | Underlined, and called "background" |
| Breaker | Learn this lacked the reader's limits | The reader's own rule |
| Breaker | Search lacked the step from an analysed word to the dictionary's | In the plan, with what the server has to do |
| Breaker, outsider | Five of the ten numbers opened lists that were not drawn, the words to come among them | Every list has its component; the words to come and all learned are drawn |
| Breaker | Two columns read down, not across; the menu scrolled away on a laptop; Back would lose the place on a phone | The first two mended, the third in the plan |
| Breaker | "Next" would vanish once the day's lessons were read | Its rule is in the spec |
| Outsider | "Next" on だ, which counts as learned, read as the course starting over | "Lesson next" |
| Outsider | Nothing said 1,415: Known 251 looked like two years lost, and grammar was 12 in one place, 29 in another | A Learned row above the three |
| Outsider | "You are starting to forget these" above する is a guess said as a fact | "You may have forgotten these", the likeliest first |
| Outsider | The lists had no way back on a phone, no key to the marks, and nothing that looked as if it opened | All three |
| Outsider | Words it is mixed up with stood below the sentences, far from "missed 6 times" | Right after its kanji, above the sentences |
| Outsider | "copula" and "noun modifier" say nothing to a learner choosing a lesson | 13 plainer names, for the owner to judge |
| Breaker | The other uses of a form were all listed, against 006 | The met ones, and how many are to come |
| Breaker | Marks were missing from lists of one standing, against 005 | On every row |

## Turned down

- **Why each miss happened, answer by answer** (outsider). An import does not say what was picked; the app has kept it only since 26 December. The words a word is mixed up with are on its page meanwhile.
- **A line under each key saying what it does** (outsider). The two keys that needed one are gone or offered only where they do what they say.
- **First items on a beginner's front page** (outsider). To come opens on them.
- **The owner's yes for a wider meaning of "I didn't get this"** (breaker). Not needed: "I forgot this" is a failed answer, which is what it says.

## Held up

Opening a page needs no event and changes no plan. The analyser takes a ten-thousandth of a second a query, and 手伝ってもらった comes apart as drawn. The state is rebuilt from events, so the addition to it needs no migration. Section names can stay in `seed-order.txt`. The outsider had not thought of taking a form apart in search, and found it, the sections, and the parts by commonness better than its own design.

Both answered "what is missing": the breaker, nothing; the outsider, the list of words to come, drawn since.

## A third reader, on the pictures after the mending

A third fresh reader went through the mended pictures as a learner would. One such round was the limit.

| What was wrong | Now |
|---|---|
| "Lesson next" on grammar counted as learned read as the course starting over | A line above the grammar list says such lessons wait in Today, under Lessons; only while there are some |
| "Missed most / of the last 10" read as one sentence, and a word's page counted all its answers ("6 of 13") | A line says what the number is; the page counts the same last ten ("Missed 4 of the last 10 times", "3 of 7" before there are ten). So `State` need keep only the last ten answers and the last day |
| Known, Fading and Missed looked like rows beside Learned, not parts of it | Set in under it |
| No mark was not explained, and "background" said nothing | "No mark: not met yet" in the key where a list holds such items; "just to read" |
| "New brings..." read as broken English | "You get this lesson in Today, under New", and the same for Lessons and the words to come |
| Fading said the top ones were likeliest, though each group is sorted on its own | "The top ones in each group" |
| A list's way back was a small label, a word page's a Back key; a search could not be cleared | Lists have the same Back key, held at the bottom on a phone; Clear under the search box |

Turned down: the word underlined in example sentences, which is how the study screens show it. Still open from the first round: why each miss happened, which an import does not say.

## A fourth reader, on the code

One fresh reader went through the finished code against the spec, on the full pack with two made-up learners. All 15 findings held and are mended.

| What was wrong | Now |
|---|---|
| "Its page" in the reader opened a blank screen for the words of a text that the dictionary lacks | No link on those; an address with a slash in it is answered |
| Only the list of all grammar said that some came with the learner and had no lesson yet. The front, the other lists and a point's own page called it learned or missed and left it there | Every list that holds some says it, the front says how many, and the page says it first |
| That line could be missing while such lessons waited, because the next three were of what they build on | The server says whether a list holds any |
| Plain words in kana were "a form of" unrelated ones (がくせい: 額, せい), 230 of the 1,500 most common | 16, each a form that is really said so (いたい: 居たい) |
| "A form of" was said of words side by side (東京駅), and a name in it was dropped in silence | "Made of"; nothing where a part is not listed |
| Everyday forms in kana missed their verb: のみます found nothing, おきました only 置く | See As built, Search |
| 3,000 letters pasted held the server for four minutes | 100 letters at most, in the box and on the server |
| Tシャツ, don’t and tōkyō were not found as typed | Either width of letter, either apostrophe, accents or none |
| After a reload on an item's page, Back went to the front and not to the list | It goes to the list |
| "I forgot this" on a word with a kana and a kanji card counted as two misses | One (013) |
| Words to come "in this order", which a chosen word is not in, and one chosen past the 5,000 in no list | "Words you chose, then the most common"; it is in the last part |
| Search results on a laptop had marks and no key | The key stands with them |
| "1 grammar points" | "1 grammar point" |
| "Waiting in your reviews" for up to three days of a word just typed in the other app | Its day, as the plan has it |
| Five rules that no test held | Each has one |

Drawing the finished screens found two more. On a phone the front marked Grammar as the list open beside it, where nothing is; and on a laptop the table was wider than its column, in the pictures the owner saw too, which a browser would have made scroll sideways. The column is wider now.
