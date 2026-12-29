# Writing the lessons

How the grammar lessons were written on 23 and 24 December 2026, agreed with the owner on the 23rd. Every item in `seed-order.txt` has one now, 201 in all; the
owner has yet to read them. What waits for the owner is at the top of `docs/status.md`. Whoever runs a batch starts here; the
prompts at the end can be sent as they are. The two models are `content/ja/grammar/wa.topic.md` and `ga.subject.md`.

## What the owner wants, in their words

- "youre not splitting atoms. for most beginner topics.. combined with tofugu, imabi and bunpro.. you already have a cheatsheet
  of what a very good lesson will look like. you will be subjected to my belt if you add LLM-isms. match their tone."
- On length, of は and が at 430 to 490 words: "thats a better length. of course it depends on how deep the topic is ... since ga and
  wa are huge topics, one could say that we still lean towards too little ... dont be scared to give more examples etc if it is
  going to help. we dont want the user to stare at two example sentences, with both being a bit different usage cases.. and
  having to glean a rule from that. i am not saying you should waffle. but we are not being chared by the letter".
- "dont drop the separate checker though. i wont be able to read and understand everything for you."
- "real lessons of course help. how am i supposed to read when i dont know the grammar?"
- Opus 5.6 for everything, and few agents: "we got burned by overhead previously".

## A lesson

It teaches one item, the one its header names, to someone who reads kana and has met the items before it in `seed-order.txt`. Other
uses of the same word are other lessons; name one in a note at most.

- Open with what the word does, in a plain sentence, and at least two examples of it.
- Each use, or each side of a rule, gets three or more examples of the same kind before the next one starts. Two examples that
  differ in kind leave the reader to guess the rule. A new kind gets its own heading or its own list.
- Say when you'd use it: a situation, who is talking, what they both know.
- Say why, where there is a why, and show the mistake learners make, marked as wrong in words ("誰は来た is wrong").
- Give the neighbour it gets mixed up with its own section, with paired sentences that differ only there.
- How a form is made comes before how it is used, with every kind of word it applies to.
- Length follows how deep the point is, in the owner's words above. Cut a line for repeating another or saying nothing, not to save length.

What the first checker kept finding, so look for it before handing a lesson in:

- Kinds mixed in one list without saying so: verbs that change in different ways, "how" beside "when". Split the list or say it.
- Our example taken from a guide with the noun changed, or its setting kept. Make up another.
- A word whose English differs from another lesson's (きれい pretty, then clean). Give both meanings the first time.
- "Always", "never" and "wrong" where a guide says "usually". A form used before its lesson and not glossed.
- Lines that only say more is coming, and pointers to other lessons: one per lesson, where the reader would be stuck without it.

Tone: talk to the reader, as Tofugu does. Short plain sentences, contractions, "you". No slogans, no summing up at the end, no
"it's not X, it's Y", no lists of three for rhythm, no em dashes, no bold openings to paragraphs, no "simply", "crucial", "key" or
"the trick is". A heading says what follows. Grammar terms only where they save words, explained once; school-grammar names go in
the notes. For an arranged action write "got X to do it": "had X made" was read as owning. Our own words throughout: nothing copied
from a guide, and no example of theirs but the ones everybody uses (象は鼻が長い).

The file: leave the header between the `+++` lines as it is. Then the lesson, `## Examples`, `## Notes`, `## Further reading`.

- The app understands `## ` headings, paragraphs, `- ` and `1. ` lists, `**bold**` and links, and nothing else. An example is a list
  item: the Japanese, a space, the English.
- A study page shows the lesson without its notes, in place of Examples it shows library sentences, the cited ones first, and above
  it the form page (`wa.md` for `wa.topic`), so don't repeat what that says.
- Examples cites three Tatoeba sentences, with their numbers. The app shows only those where the item is certain. Find them, from
  `server/` and with `PYTHONPATH=.`: `uv run python ../docs/brainstorm/2026-12-23/lesson-examples.py ITEM LONGEST PATTERN` (about four seconds;
  `pipeline.examples` takes a minute or more). A formation has no sentences of its own: cite ones certain for a use built on it.
- Examples inside the lesson may be ours. They must be natural, short, and made of common words.
- Notes: only what a curious reader would want. Further reading: the pages used, with their real titles and addresses.

The checker works from the saved pages and there is no comparison note (decision 010). The older `.notes.md` files stay and are worth
reading before a rewrite.

## The guides

Pages are kept as text in `data/guides/`, outside the repository since they are not ours. From `server/`:
`uv run python ../docs/brainstorm/2026-12-23/guides.py SITE/NAME URL ...` fetches a page once and cuts the site's menus. The addresses are in
`data/guides/{imabi,tofugu,taekim}/links.tsv` (search them, don't read them whole); Bunpro's are
`https://bunpro.jp/grammar_points/` and the word, and a 404 means another name. Bunpro's saved pages lack its example sentences.
Agents read these files and don't fetch from the web.

## The batch of 25

Done on 23 December 2026: the first 25 points a learner meets but for は and が, which got more examples first. Written, checked,
corrected and read through as one course; the owner has not read them yet.

| Group | Items |
|---|---|
| 1 | da, copula-forms, nai, ta, desu, i-adjective-forms |
| 2 | ka.question, ne, yo, mo.also, no.link |
| 3 | to.and, ya, toka, to.with, o.object |
| 4 | kara.from, made, ni.time, ni.goal, e |
| 5 | ni.place, de.place, de.means, de.cause |

A group is four to six items that get mixed up. Each group:

1. Save the guides' pages for its items (no tokens).
2. One writer agent writes all the group's lessons. It reads the pages itself; don't paste them into the prompt.
3. One checker agent, new, given the lessons and the pages and not the writer's reasons. It writes its findings to a file, so that
   nobody has to copy them out.
4. The session reads the findings, then sends the writer (`SendMessage`) the file's path and what it disagrees with. The writer fixes
   them or says why not.
5. The session reads every lesson, runs the checks and commits the group.

Groups run side by side. Agents get no `model` setting, so they run on the session's own; the session must be Opus 5.6. Tell an agent
nothing about what the owner wants that isn't in their words above: on 23 December a session's own wish for short lessons got into two
prompts and this page, and a group had to be gone over again for what it had left out.

**What it cost.** The agents reported 2.5 million tokens for the five groups, 435,000 to 645,000 a group, against an estimate of 1 to 1.5
million. On the owner's Team plan that was 52 points of a 5-hour limit and 9 of the week's, so about 2 points and a third of a point a
lesson, with the going over again in it. A group takes about 20 minutes. Two more agents compared all 27 lessons with the guides
afterwards: 670,000 tokens, 8 points of a 5-hour limit.

## Gaps

Found by that comparison and by reading the lessons in order. The run below filled them all: 1, 2, 3 and 5 in group 0, 4 in group 1.

1. "Nobody" and "nothing", 誰もいない and 何もない: Tofugu and Tae Kim teach them, we have one line in a note of `mo.also` and no later item. A
   section in `nai`, after "ない by itself". "Anybody" and "anything", 誰でも and 何でも, could go to `demo.even`, with its key changed.
2. には, では and にも (家では英語を話す) are only in notes, which the study page hides. A section in `de.place`, when に and で have both been met.
3. 一時間で読んだ, I read it in an hour, is in no lesson and no key. Three examples in `ni.time`, beside 一時間読んだ, I read for an hour.
4. Five pages in this stretch have no lesson at all, only a key: `sentence-shape` (the very first), `kosoado`, `counters`,
   `adjective-classes` and `verb-classes`. The lessons around them explain what they need as they go.
5. The key of `ni.place` has 東京に住む as "live in Tokyo", and its lesson says that sounds like a plan. 東京に住んでいる would agree.

## What the written lessons promise

A lesson may point to a later one only if that item will cover the point. Whoever writes these must cover what is promised:

| Item | Promised by | What |
|---|---|---|

Rows whose lesson is written are taken out. The last two went on 24 December, so every promise is kept.

## Keys

The key is the line on a card, and what an answer is graded by. When a lesson teaches more than its key says, or says it differently, the
key changes with it. The 23 that no longer agreed were changed on 24 December: the verb forms' "moves to the い row" is "changes to the
one with an い sound", `te-morau` is "get someone to do", and keys such as `sae`, `wake.not`, `ba-ii` and `nikui` name the second thing
their lesson teaches.

## The rest of the lessons

The owner's plan, 23 December: "when i okay it, tomorrow we will make it so we will cover any gaps we identify, then i will start another
chat, tell it to go, and it will make it so when 5hr window reaches say 85% or something.. based on how long a lesson takes .. it will
pause itself. start a timer for when the 5hr window resets, and it will do the entire thing like that." And later that day: "stop to not reach
the 5hr limit. and also stop before reaching the weekly." Started 23 December, 13:25, at their word.

What to write, in this order:

1. The five form pages with text from before, a paragraph or two shown above the lessons: `wa.md`, `ga.md`, `o.md`, `no.md` and `teiru.md`
   ("ok all need rewriting"). Keep what the table above says `ga.md` promises. The other form pages have no text.
2. Gaps 1, 2, 3 and 5 above. Gap 4 is five of the lessons below. A writer and a checker for these two steps together, as for a group.
3. 174 lessons, `teiru.ongoing` and `teiru.state` first, then the order of `seed-order.txt`: the 172 items with none, and those two, since
   "any lesson prior to last night's polished approach is null and void". For `te-morau`, `te.and` and `te.cause` read
   `docs/brainstorm/2026-12-23/lesson-texts.md` first.

How a group goes, changed after the first round (in "The batch of 25" the writer corrected its own lessons):

1. One writer, with "Prompt for a writer". The guides' pages are already saved, for all groups; list the folder and name the ones that fit.
2. One checker, new, with "Prompt for a checker". It changes nothing yet.
3. The session reads the findings at once and tells the same checker (`SendMessage`) which to follow and how to settle the open ones, and the
   checker corrects the lessons. An agent's saved context lasts about five minutes; writers who waited longer for their checker had to
   load everything again, about 12% of the first round's cost.
4. Nobody else checks the corrections, so the session reads every lesson and holds each new claim in the changes against the guides' pages. A
   section that is wholly new goes to another agent.

The owner, on that: "can a model that just wrote a section a minute ago fact check itself meaningfully?" Only partly: in the first round
each writer had read its lessons again before handing them in, and new checkers still found 38 to 57 points a group.

A chat costs more the longer it gets, since each step reads all of it again: the first round took it from 120,000 tokens to 400,000. So each
window gets a new chat, which needs only this page. Few and full
messages; end the turn while agents work.

Settled in the first round, to keep to in the rest:

- A form page is shown above every lesson on its form, so it has no "first" or "later" lesson, and one example for a use that has a lesson.
- 知る is "find out, know", 知らない "don't know". Pairs like 着る and 切る "look the same in kana". A "row" is か, き, く, け, こ, so a last kana
  "changes to the one with an あ sound". 要る is written いる beside other verbs, and 要る, 要らない where it is taught (`ga.object`).
- 来る is for coming to where you are now, 行く for going away from it, even where English says "come".
- Pieces learnt whole before their lesson: てもらえませんか, てくれない？, 行こう, 食べよう, 帰ろう.

Settled in the second round:

- A lesson whose item has no certain sentence in the library, or only ones that work against it, has no Examples section (`ka.or`,
  `demo.even`, `darou.guess`, `darou.confirm`). Every example in it is then ours.
- から can sound blunt to a boss or when you turn somebody down; ので is softer, and no more than that is said about either.
- だろう is "usually" for when you're fairly sure. For your own plans it sounds odd, as if they weren't up to you.
- は inside a question or a clause normally turns into が (誕生日がいつか). In front of から, が is usual when the halves are about different people.
- 知らない is for what you haven't been told, わからない for what you can't work out or can't say yet. 調べる is "look up, check".
- A statement keeps its だ in front of と, って and という; a word or a name that is only being quoted has none.
- When people chat they leave は out, and writing shows the pause with a comma (この部屋、寒いと思わない？): said once, in `to.quote`.

Settled in the third round:

- ば: when the same person does both halves, it can't lead to a request, a suggestion, a wish or a plan. After a state it can, and when the
  first half is about somebody or something else. たら is the safe one for a request. ば sounds odd in a warning.
- たら and と with a past ending: the second half can't be your own choice after たら. と is mostly for writing, たら for talk. なら has no order.
- べきだった is what was right, ほうがよかった compares two things you could have done, ばよかった says that you're sorry.
- つもり is what you mean to do, ようと思う can still change, ことにした is a decision made, 予定 has been fixed, usually with a time, and ことになっている
  has been arranged with somebody or is a rule. たい is about the wish, and leaves open whether you'll do anything.
- はずだ: you still think so. たつもりだった: you've found out that you didn't.
- 前にここに来た and 前にここに来たことがある are both "I've been here before".
- For "must", ないといけない is the one to say, なきゃ the one friends say, なければならない the one for writing and rules.
- With "can", が is the safe one for the thing and を for a person; 見られる is "can watch", 見える "can see".
- Spelling: apologize, but practise.

Settled in the fourth round:

- ようだ and みたい are for what it looks like from something you've noticed, and you could be wrong. はずだ is what you've reasoned must be so. The same
  sign can lead to either.
- そうだ hands on one thing you were told or read, らしい what you've gathered from what people say. みたい can pass on news between friends. らしい sounds
  odd about what people would expect you to know for yourself.
- おいしそう is how it looks. おいしいみたい needs something else to go on, like a queue.
- For "like", the "not" goes at the end (のようじゃない, みたいじゃない). For "seems" it goes in front (じゃないようだ, じゃないみたい).
- "As I said" is 前に言ったように, and "as Tom said" is トムが言っていたように.
- A shop that closes down is なくなる, and 閉まる is for the day. To a customer a colleague has no さん, so such a line goes to a boss or a friend.
- Mr and Ms have no full stop.

Settled in the fifth round:

- くれる is for the one of the two who's closer to you, family first; between two in the family, or two outsiders, it's usually あげる. In a question
  about what somebody got, it's their side.
- てあげる to the person's face is for children and family. A friend is offered 手伝おうか？, anybody else ましょうか.
- Asking a favour: てくれる？ and てくれない？ ("can you", both) for friends, てくれますか and てくれませんか for people you'd say です to, てもらえませんか for a boss or a stranger.
- てしまった with nothing else beside it is heard as being sorry. For "finished" the sentence needs 全部, もう, 残りの, a time or おう.
- 寒くなってきた is "it's getting cold", and it can be cold already. ている on a slow change (増える, 溶ける) can be "-ing" or "has".
- のに and the ため for reasons can't lead to a request, a suggestion or a plan, but on notices ため can; ように can. 必要 takes のに or ためには, and には is for what's
  true for anybody. 家を買うのに働く "sounds odd".
- With 聞こえる and 見える, the one who hears or sees has に.
- でも (or something) is for what's still open, など and とか also for what happened. んじゃない？ is "I think".
- 切符 is for trains, チケット for films and concerts.

Settled in the sixth round:

- An order is said straight with 早く as "now" or "hurry up" (早く寝なさい, go to bed now), and passed on as "early" (早く寝ろと言われた, told me to go to bed early).
  行けと言われた and 行くように言われた have the same English, and ように is the softer. A favour is passed on with てくれ: 来てくれと頼んだ, 手伝ってくれと言われた.
- な on a sign somebody's put on their own gate can sound angry, in a slogan it usually doesn't. ちゃだめ is what most people say to a child or a friend, and な is harsher.
- なさい is for a child you look after, and for people who are close. てください is for people at work and strangers. A customer or a guest gets お〜ください, and so does your boss when it's
  something good for them.
- "Made" is せる, "got X to do it" is てもらう, and "got X to let me" is せてもらう. With ない, せる is usually "don't let". 寝かせる is the one for "let sleep".
- させられる is "made me", never "let". The short form (待たされる) is the one you'll hear much more often. The person has に, and not から.
- In a passive sentence with が, nobody says whose the thing is: 財布が盗まれた, the wallet was stolen; 財布を盗まれた, my wallet was stolen. Parts of you have を (足を踏まれた).
- With the wind or a typhoon, both に and で are said in front of a passive. で is the reason. From what something's made is から when it has turned into something else, で when it hasn't.
- 助けられた, 褒められた and 招待された are fine when you're happy about it. For 手伝う, 貸す and 送る it's くれる or もらう.
- 伺う is for going to the person you're respectful to, 参る for anywhere. お〜する needs the other person in it, and 参る, おる, いたす and 申す don't.
- 部長 is "the head of department", 社長 "the president" and 店長 "the manager".
- ところ is "about to", "in the middle of" and "have just". "Just" with an "-ing" would be だけ. ばかり is "only just", and goes back as far as it feels short.
- With やすい and にくい the thing has は or が when you're saying what it's like. を stays for what a person tends to do (物をなくしやすい) and for a place or a time that makes it hard.
- 読まなすぎる is the safe one, and 読まなさすぎる is heard a lot. 変 is "strange", and 面白い "funny" or "interesting".

Settled in the seventh round:

- について is fine anywhere, and in a meeting or a report it's the usual one. With 好き, 嫌い and 心配だ it's のこと.
- によると can sound like a report, but friends use it for the forecast, the news or something they're reading out. そうだ is its usual partner. によれば means the same and
  is mostly written.
- によって for a cause or a doer is for writing, and で is the one for talking. A tool you hold or operate takes で. "By doing" is ことによって, and ことで when people talk.
- In front of a noun it's による, or によっての for "depending on". によるの is wrong.
- Plain "needs", "too" and "can't" usually have には. What something means to somebody has にとって. What people like or want has は.
- 私としては is "personally" or "if you ask me", and suits a meeting. "As a child" is 子供の時.
- までに on a day counts the day. On a week, a month or a season it can be heard either way. With た it's "got it done by the time", with ていた how things already were.
- "Popular with" people is に, and "among" の間で. 友達三人と is four of you, and 友達と三人で three.
- ていた間 only when the two halves are about different people. 間 with something that's over in a moment "sounds odd", and 間に is what you "normally need".
- わけだ takes な after a noun, though grammar books give の. In "no wonder" the reason comes first, and どうりで goes with わけだ.
- In front of わけ, とは限らない and なんて, は usually turns into が. Nouns can drop their だ in front of とは限らない, though と言う keeps it.
- さえ stands alone on what somebody doesn't know or do, and でさえ goes where でも would. With an amount it's usually も.

Commit each group once its lessons are read and the checks pass, and mark it done in the
table below in the same commit, so that whoever picks the run up knows where it is. After each round of groups, add its promises to the table above
and check that every "later" and "you've seen" in the new lessons is true.

When to stop:

- Read `get_usage` (the session tools) before starting any group. A lesson costs about 2.2 points of a 5-hour limit and 0.35 of the week's from
  start to finish, so count the ones in flight at that: about 36 lessons fit in a window. Start none that would take the 5-hour limit past 85% or the week's past 90%.
- Then finish the groups in flight, commit, and stop. From 24 December the owner starts a new chat after each reset, on extra high effort as before: a long chat costs
  more with every step, near 440,000 tokens after one window against 100,000 for a new one. Set a timer only if their message asks for one: `CronCreate` with
  `recurring: false`, a few minutes after the reset, which wakes the same chat while the app is open and the PC awake.
- A new chat looks at the table below, `git log` and `git status` first. Uncommitted lessons were left by a chat that was cut off: give them a new checker and finish
  that group first. Then read `get_usage`. A chat woken by a timer that finds work that isn't its own stops, since a new chat has taken over.
- Start about five groups side by side, and read `get_usage` again when their writers are done. A group's writer is near 5 points, its checker 3, the corrections 3.
- If an agent is cut off by a limit, continue the same one with `SendMessage` after the reset.

How it goes: the first window, 23 December 13:20 to 14:00, did groups 0 to 6, 28 lessons, from 2% to about 86% of the 5-hour limit and from 34% to
49% of the week's. One writer and one new checker a group; a checker finds 40 to 55 points, nearly all worth following.

The second window, 23 December 18:10 to 19:05, did groups 7 to 13, 37 lessons, for 71 points of the 5-hour limit and 12 of the week's: near 10
and 1.7 a group. A checker finds 59 to 70 points. The session keeps a copy of the lessons before the checker corrects them and reads only the
differences afterwards (`changes.ps1`). The week's limit resets on 25 December at 13:00, this PC's clock.

The third window, 23 December 23:14 to 23:41, did groups 14 to 20, 34 lessons, for 74 points of the 5-hour limit and 12 of the week's. A checker
found 43 to 71 points a group. Seven writers side by side took 9 to 11 minutes, a checker 6 to 9, and
its corrections 10 to 14.

Groups 21 and 22, 8 lessons, went on in the same window, 24 December 00:46 to 01:15, past the 85% at the owner's word: "if you think we will end before
100%.. then we can start now." They took it from 75% to about 98%, and the week's from 74% to 77%: near 2.8 points a lesson, so count a little more than 2.2
when a chat is already long. The checkers found 53 and 63 points. 67 lessons are left, groups 23 to 37.

The fourth window, 24 December 01:26 to 02:16, was on the owner's other account, a Pro plan, whose week resets on 28 December at 01:00. Groups 23 to 27 and 29,
26 lessons, took the 5-hour limit from 7% to 84% and the week's from 6% to 16%: near 3 points a lesson and 0.4 of the week's, so about 26 lessons fit in a
window there. The checkers found 60 to 83 points. 41 lessons are left: groups 28 and 30 to 37.

The fifth window, 24 December 03:14 to 03:45, on the same account as the fourth, did groups 28 and 30 to 34, 26 lessons, and took the 5-hour limit from 0% to 84%
and the week's from 16% to 27%. The checkers found 62 to 75 points. 15 lessons were left: groups 35 to 37. The owner had asked this chat to wait for the reset and go on, so it
set a timer for 08:14.

The sixth window, 24 December from 08:14, in the same chat, did the last three groups, 35 to 37, 15 lessons, for 49 points of the 5-hour limit and 7 of the week's: near 3.3 a lesson.
The checkers found 72 to 95 points. Then the whole course was checked: every item has a lesson, the "next" and "later" pointers fit the order, and what the last 15 call already met is there.

The groups, items that get mixed up together; the guides' pages for all of them are saved in `data/guides/`. 0 is the form pages and the gaps.

| Group | Items | Done |
|---|---|---|
| 0 | the form pages, gaps 1, 2, 3 and 5 | 23 Dec |
| 1 | sentence-shape, kosoado, counters, adjective-classes, verb-classes | 23 Dec |
| 2 | ni.target, ni.rate, ni.result, o.motion | 23 Dec |
| 3 | masu-stem, ni.purpose, masu, volitional.invite, masen-ka | 23 Dec |
| 4 | te-ta, nai-form, te.and, te.cause, te-kudasai | 23 Dec |
| 5 | teiru.ongoing, teiru.state, teiru.habit, transitivity | 23 Dec |
| 6 | ga.object, tai, tagaru, adverbial, wa.contrast | 23 Dec |
| 7 | to.quote, tte.quote, tte.topic, toiu.called, toiu.content | 23 Dec |
| 8 | kara.because, node, kedo, ga-but, shi | 23 Dec |
| 9 | ka.or, dake, shika, mo.even, demo.even | 23 Dec |
| 10 | yori, hou-ga, hou-ga-ii, hodo, kurai | 23 Dec |
| 11 | darou.guess, darou.confirm, janai, kamoshirenai, na-final, kana | 23 Dec |
| 12 | no.nominalizer, no.one, koto, nda, ka.embedded, ka-dou-ka | 23 Dec |
| 13 | relative.gap, relative.role, relative.content, relative.no-as-subject, long-modifiers | 23 Dec |
| 14 | toki, mae-ni, ato-de, te-kara, mama | 23 Dec |
| 15 | ta-koto-ga-aru, koto-ga-aru, koto-ga-dekiru, koto-ni-suru, koto-ni-naru | 23 Dec |
| 16 | temo, temo-ii, te-wa-ikenai, nakute-mo-ii, nakereba-naranai | 23 Dec |
| 17 | naide, potential-form, potential, beki, hazu | 23 Dec |
| 18 | volitional-form, you-to-omou, you-to-suru, te-miru, tsumori | 23 Dec |
| 19 | ba-form, ba, tara.if, to-conditional.whenever, nara | 23 Dec |
| 20 | tara.discovery, to-conditional.discovery, tara-dou, ba-ii | 23 Dec |
| 21 | you.seems, you.like, mitai.seems, mitai.like | 24 Dec |
| 22 | rashii.apparently, rashii.typical, souda.looks, souda.hearsay | 24 Dec |
| 23 | giving-receiving, te-ageru, te-kureru, te-morau, te-hoshii | 24 Dec |
| 24 | te-oku, te-aru, te-shimau.complete, te-shimau.regret | 24 Dec |
| 25 | te-iku.away, te-iku.change, te-kuru.toward, te-kuru.change | 24 Dec |
| 26 | tari, nagara, nado, demo.example, zutsu | 24 Dec |
| 27 | noni.despite, noni.purpose, tame.purpose, tame.cause, youni.purpose | 24 Dec |
| 28 | tokoro.about-to, tokoro.in-progress, tokoro.just-done, bakari.only, bakari.just-done | 24 Dec |
| 29 | youni.request, you-ni-naru, you-ni-suru | 24 Dec |
| 30 | passive-form, passive.direct, ni.agent, passive.suffering, passive.respect | 24 Dec |
| 31 | causative-form, causative.make, causative.let, causative-passive | 24 Dec |
| 32 | imperative-form, imperative, na-prohibition, nasai | 24 Dec |
| 33 | sugiru, yasui, nikui, kata | 24 Dec |
| 34 | keigo, o-ni-naru, o-suru, o-kudasai | 24 Dec |
| 35 | ni-tsuite, ni-yoru-to, ni-yotte.means, ni-yotte.varies, ni-totte, toshite | 24 Dec |
| 36 | made-ni, aida.throughout, aida.within, de.scope | 24 Dec |
| 37 | wake.reason, wake.not, to-wa-kagiranai, sae, nante | 24 Dec |

**N3, from 25 December 2026.** The owner's word, on the finding that the 201 stop at about N4: write the N3 grammar, the most common first, and build the pack after it.
What the older lessons already teach has no item of its own: よね (`yo`), んじゃない (`janai`), でしょうか (`darou.guess`), けど at the end (`kedo`), ことはない (`koto-ga-aru`), だって for
news (`souda.hearsay`), さえ〜ば (`sae`), わけがない (`wake.not`). Set phrases (しょうがない, もしかして) are words, in `content/ja/phrases.tsv`. Ordered by how often each is met in the
library, chats weighing three to one. The headers, the rules and the order are made first, for a group at a time, so that the example script finds sentences.

| Group | Items | Done |
|---|---|---|
| 38 | te-request, kke, mon, nanka, koso | 25 Dec |
| 39 | hajimeru, dasu, tsuzukeru, owaru, au | 25 Dec |
| 40 | mono-da, shika-nai, toori, uchi-ni, baai | 25 Dec |
| 41 | sei, okage, wari-ni, to-ieba, to-iu-koto-da | 25 Dec |
| 42 | sa, ppoi, gachi, darake, ppanashi | 25 Dec |
| 43 | datte, wa-final, sa-final, zo, kawari-ni | 25 Dec |
| 44 | ni-taishite, ni-kanshite, ni-oite, bakari-de-naku, to-wa | 25 Dec |
| 45 | kiru, kakeru, tabi-ni, ni-chigai-nai, ijou-wa | 25 Dec |
| 46 | kagiri, toshitemo, ta-tokoro, kuse-ni, ni-shite-wa | 25 Dec |
| 47 | kurai-nara, ni-kurabete, to-iu-yori, ni-tsurete, to-tomo-ni | 25 Dec |
| 48 | o-tsuujite, te-hajimete, saichuu, monono, zaru-o-enai, zu-ni-wa | 25 Dec |
| 49 | kiri, ni-shitemo, to-itte-mo, to-shitara, kara-to-itte | 25 Dec |
| 50 | dokoro-ka, shidai, te-shou-ga-nai, mono-ka, koto-da | 25 Dec |
| 51 | muke, tsuide-ni, totan, furi, ippou | 25 Dec |

That is the whole of N3, 71 lessons. The headers, rules and order of groups 44 to 51 were made on 25 December, and the guides' pages are saved. Left out because an older
lesson teaches them: ところだった for nearly (`tokoro.about-to`), 〜ば〜ほど (`hodo`), ますように (`youni.request`), わけにはいかない (`wake.not`), たって (notes of `temo` and
`datte`), ごとに (a note of `ni.rate`). An item whose lesson is still only a header has none yet.

The first window, 25 December, on the Pro account, did groups 38 to 43, 30 lessons, from 21% to 84% of the 5-hour limit (the headers, the rules and everything before them in the
same chat took the first 21) and from 16% to 24% of the week's: near 2.1 points a lesson. A checker finds 75 to 104 points a group, more than before, and nearly all were followed.
What they found most often: a sentence too close to a guide's or already used in an older lesson, and pairs that differ in more than the point.

Settled in it:

- ものだ is for what people or things of a kind are like, はずだ for a guess and べきだ for one person and one time. もんだ is how things are, もん your reason.
- せいで and おかげで can't lead to a request, a suggestion or a decision; から and ので can. わりに needs something you'd have an idea about, and an exact number or one person takes にしては.
- うちに is for a chance that won't last, 間に only for "during". ないうちに says to be quick, 前に only which comes first.
- 場合 is for notices, forms and work, たら for friends. "In case it rains" is かもしれないから.
- 出す is sudden, so it takes no plan and no request (始める does). 続ける only says that it doesn't stop, っぱなし that it's too much or careless, まま is the safe one.
- っぽい is what somebody's like, やすい how easily it happens, がち how often. らしい is what you'd expect of the noun.
- なんか and なんて both turn a thing down, and なんか is harsher. が isn't said with なんか.
- ぞ, ぜ, さ and わ are for understanding more than for using.

The second window, 25 December 22:40 to midnight, on the same account and in the same way (one writer, one new checker who then corrects, the session reads every lesson), did groups 44
to 51, 41 lessons, from 2% to about 94% of the 5-hour limit and from 24% to 37% of the week's: near 2.1 points a lesson, with the headers, rules and pages in it. A checker found 62 to 108 points a
group. **All 71 N3 lessons are written.** Every item in `seed-order.txt`, 272, has one, and the four pointers to a later lesson fit the order.

Settled in it:

- に対して is who or what you're facing, について what it's about, に関して the same but stiff, において a formal で for public events and never for your own day.
- だけでなく joins two good things or two bad ones. ばかりか adds something that goes further, often something worse.
- に違いない is a strong feeling that it must be so, はずだ is reasoned out. Neither is for your own plans.
- 以上は and からには take something as settled, 限り lasts just as long as the first half does, うちは expects a change. ない限り is stronger than なければ.
- ても is the plain "even if". としても supposes it, and にしても allows for it, and the rest still holds.
- としたら is "supposing", and とすれば and とすると mean the same. 行くとしたら is about when, where or how, 行ったとしたら about what comes next, and としても goes the same way.
- くせに blames a person, のに doesn't. にしては is for an exact number or one certain person, わりに for a word like "age" or an adjective.
- くらいなら: you really don't want the first one. に比べて says how things are, より what you like better.
- につれて needs a change on both sides. とともに can also be for something that happens once.
- ずにはいられない is a feeling you can't hold back, ざるを得ない is how things are, ないわけにはいかない is a duty. For a feeling by itself it's てしょうがない.
- といっても says that it's less than the word sounds, からといって that something doesn't follow from it.
- ことだ is advice from somebody who knows, more formal than ほうがいい and weaker than べきだ. It isn't for a boss, and nor are もんか and くせに.
- Claims that no saved page covers were kept where they are right and mildly put; the agents listed them, and "sounds odd" marks most of them.

Not done for N3: the comparison of the whole set with the guides that the first 27 lessons had, by two agents at the end (8 points of a 5-hour limit then). Each lesson was checked against its pages when it was written.

**N2 and the used N1, from 28 December 2026.** The owner: "n2 grammar is important i think right?", and of N1, on hearing that a few points make most of its use, "can we easily get to 80% if so, might as well." 82 items:
53 of N2, 25 of N1, and four on no such list that novels and SCP stories are full of. The most used come first as far as the teaching order allows, so that the owner can stop after any group. How the list was made,
what was left out and what each group's writer has to know: `docs/brainstorm/2026-12-28/grammar-n2-n1/README.md`. For the owner to read: `grammar-n2-n1-list.md` in the project's folder.

A group starts with its headers, its rules with their sentences in `checks.tsv`, and its lines in `seed-order.txt`, under "N2 and the used N1, the most common first" (one section for all of them); drafts of the rules are in that folder.

What each agent is told is there too, `writer.md` and `checker.md`. In a cloud session an agent can't be asked a second time, so the checker writes its findings down, then corrects the lessons itself, and leaves what it is unsure of
marked OPEN for the session. The session reads every lesson afterwards and has the last word.

In a cloud session the guides can't be saved by `guides.py`, since the network refuses their sites. `WebFetch` reads them, but retells a page and doesn't copy it: good for facts, not for the exact words. So the writer and the
checker each fetch the pages of their items for themselves, ask for every claim, form, caution and comparison, and keep what they get in `data/guides/`.

| Group | Items | Done |
|---|---|---|
| 52 | de-aru, stem-joining, zu | 28 Dec |
| 53 | sura, te-made, te-demo, made-mo-nai | 28 Dec |
| 54 | to-wa-ie, nagara-mo, tsutsu, tsutsu-aru, ni-mo-kakawarazu | 28 Dec |
| 55 | fuu-ni, to-itta, to-itta-tokoro, mama-ni | 28 Dec |
| 56 | ge, ka-no-you-ni, to-bakari-ni, gotoku, gimi, meku | 28 Dec |
| 57 | uru, you-ga-nai, kaneru, kanenai, gatai, te-wa-irarenai | 28 Dec |
| 58 | to-naru-to, kara-mireba, kara-shite, nari-ni, taru | 28 Dec |
| 59 | koto-naku, nashi, zu-ni-sumu, naku-wa-nai, mo-shinai | 28 Dec |
| 60 | nomi, de-shika-nai, ni-suginai, ni-kagiru, ni-koshita | 28 Dec |
| 61 | you-ga, tomo, tatte, ta-tokoro-de, ni-seyo | 28 Dec |
| 62 | to-douji-ni, to-omottara, nari-instant, buri, ageku | 28 Dec |
| 63 | te-miseru, mai, you-dewa-nai-ka, ni-kimatteiru | 28 Dec |
| 64 | yagaru, makuru, nuku, ttara, darou-ni | 28 Dec |
| 65 | dake-ni, mono-dakara, no-koto-dakara, koto-dashi, yue, koto-ni | 28 Dec |
| 66 | wa-mochiron, wa-tomokaku, ue-ni, ue-de, yara, no-yara | 29 Dec |
| 67 | wo-moto-ni, ni-oujite, wo-motte, beku, te-koso | 29 Dec |
| 68 | mono-nara, to-iu-mono-da, narade | 29 Dec |

Settled in it, groups 52 to 55:

- である is the narrator's だ and not the characters'. A writer normally keeps to です and ます, or to だ and である. An i-adjective has none of it, and "is also" is くもある there.
- The stem and a comma make two separate things where て holds them together, so the stem can't say how something is done. It sounds odd before a feeling, すみません or ありがとう, but formal apologies have it (遅くなり、申し訳ありません).
- ず、 is ないで or なくて, ずに only ないで, though ずに turns up for a reason after "can't" (眠れずに困っている). ぬ at the end is for old men, samurai and kings.
- も, さえ, すら is the order of strength, and only さえ goes with ば. ですら is for who or what does it.
- てまで says that it's too much, てでも that it's worth it. てでも needs something you want, mean to do or tell somebody to do, and a first half that is your own doing: 雪が降っても, never 降ってでも.
- までもない is too plain or too small to need it, ことはない is for telling somebody not to worry, 必要はない only that it isn't necessary.
- といっても makes the first half smaller, とはいえ leaves it as big as it was. ものの is for how things turned out, とはいえ for making a point, so it can lead to "should" and "mustn't".
- With ものの the first half can be over, with ながらも it's still going on. つつ goes on verbs only and never on ている. Without も, both are "although" only where the halves clash.
- つつある needs a change that is under way, and has no "not". これから sounds odd with it.
- にもかかわらず needs one thing that is so, にかかわらず something that could go any way. After either のに or にもかかわらず no request, suggestion or plan.
- こんなに is how much, こんなふうに is how. After a noun "like" is のように. といった gives an example that is one of the things meant, のような may only be similar, という names one thing.
- といったところだ sounds weighed up and hints at "no more than that". ままに says that you didn't decide it yourself, とおりに that it matches.

Settled in it, groups 56 to 59:

- げ is what shows from outside, so never about yourself, and そう is what people say. By itself よさげ is young people's slang, in 気持ちよさげ it isn't.
- ように leaves open whether it's so, かのように says it isn't, and とばかりに is what somebody wants you to know, which can be true. というふうに is the quieter "as if to say". んばかりに is "as if about to".
- ごとく and ごとき are for grand writing. お前ごとき without の looks down, 鬼のごとき with it compares. 気味 is a little and now, がち often, すぎる too much. じみた is a complaint, めいた isn't.
- うる is what can happen at all, かもしれない a guess, かねない a worry, and none of them is for a skill. ようがない is "no way, whoever tries", 方がわからない "I don't know how".
- かねる is a polite no, and かねない nearly its opposite. がたい is something in you that says no, にくい something in the way. 捨てがたい is "tempting too".
- てはいられない is "can't go on like this", ないではいられない "can't help doing".
- となると takes it as so, としたら only supposes it. Neither となると nor ともなると leads to a request or a plan, but となったら can. ともなると needs something high up or far along.
- からすると is somebody's view, or a clue to go by; にとって is what a thing is to them. から言うと doesn't go on a person. からして is "even that, for a start", and からしても on a person goes back to their view.
- なりに is what you can expect of somebody, so it's modest about yourself and rude about a boss. わりに is more or less than you'd expect. たる says what the name asks of somebody, である only what they are.
- ことなく is ないで for books, and sounds odd on small daily things. なしで is the everyday one, なしに is for what you ought to do first. がなくて is the reason, なしで only how.
- なくて済む says you were spared it, なくてもいい that you may leave it out. なくはない and なくもない mean about the same, and ないことはない nearly the same. もしない is a complaint, はしない a vow or a certainty.

Settled in it, groups 60 to 63:

- のみ is for signs, forms, rules and grand talk, and だけ for people. After a verb it's "nothing left but to". でのみ is "only there", のみで "with nothing but that".
- にすぎない is calm ("don't make too much of it"), でしかない annoyed or let down, and modest about your own guess. An amount or a verb takes にすぎない. In chats 感動でしかない is a feeling and nothing else, and it can be good.
- に限る is your own taste, に越したことはない plain sense that leaves other ways open, ほうがいい advice. に限って is for the wrong day, or for the person who never would. に限らず takes in the whole lot, だけでなく adds one more.
- ようが and ようと say that you've made up your mind, が more bluntly than と. For one thing you did that didn't help it's ても. とも is ても in books, and 少なくとも and 遅くとも are words that people say.
- たって is ても among friends: no use, or don't care. たところで has given up on it, so no request follows; the other たところで, "just when", has a second half where something happens. にせよ is stiffer than にしろ, and どっちにしろ is what people say.
- For two things close together: と同時に only says when, and is the only one for your own decision, a plan or a request; 途端に is sudden; と思ったら feels quick, even if it took weeks; なり is one person, somebody else, in stories.
- と思ったら is also a wrong guess (with か) and "no wonder" (without). のかと思うと is the thought of it, a feeling.
- ぶり is how long it's been without, 間 how long it went on, 後 how long until. あげく ends badly, 末に any way, and てから only says which comes first.
- てみせる is a promise to somebody who doubts you, or doing it for somebody to see. てみる leaves room for it to go wrong, つもりだ is a plan, てやる is angry.
- まい is "I won't" about yourself and "surely not" about the rest, for books and old men; じゃあるまいし is the part that people say. ようじゃないか leads a group along or takes up a challenge.
- に決まっている is said aloud and can sound as if they were silly to ask, に違いない is a calm feeling. With 決まった or ことに it's "has been fixed".

Settled in it, groups 64 to 68:

- やがる is what they do to you, てやる what you're going to do to them. まくる is wild and can be fun, すぎる is too much, てばかりいる is a complaint. 抜く is long and hard and you didn't give in, 切る leaves nothing over.
- ったら goes after a person and ってば at the end, and either can stand in both places. だろうに is a guess and のに a fact. ばよかったのに is what somebody should have done, だろうに what would have come of it.
- Five reasons, told apart by what follows: ものだから what has happened, ことだし what to do now, のことだから a guess about somebody, だけあって praise for what you can see, だけに a feeling that's stronger for it. `koto-dashi` has the table. ゆえに is for books, から fits them all.
- ことに says how you feel, and a fact follows, never a request. をいいことに is taking advantage.
- はもちろん counts the first one in, はともかく leaves it out, どころか throws it out. With ならともかく the first one isn't so.
- 上に adds something that pulls the same way, 上で does one thing so that the other can rest on it, 以上は is "now that". `ue-de` has the pairs. 上で on the dictionary form weighs something up, ために gets you there.
- やら〜やら is a jumble, and all of it's true. のやら has stopped hoping for an answer, and ことやら is mostly for what's still to come.
- をもとに leaves room to change things, に基づいて keeps to them. に応じて is done to suit, によって only says that it varies, につれて needs nobody to do anything.
- をもって closes something and から opens it. べく takes no request (ために) and no "can" verb (ように). てこそ is what it takes, for anybody, からこそ the reason for what is so already, て初めて also for one time.
- 帰れるものなら is a wish with little hope in it, 帰れれば leaves it open. ようものなら needs something bad after it, and たら takes the rest.
- ものだ is what people of a kind are like, というものだ what makes them one. わけではない puts one case right, というものではない how things work.
- らしい is typical, and ならでは can't be had elsewhere. Bad things take だけ.

**All 82 are written,** on 28 and 29 December, in four cloud sessions. They cover 80% of the use of N1 in our texts and 88% of the N2 that no older lesson taught; with the older lessons it's 92% of N2 (how it was counted, and what's
left out: `docs/brainstorm/2026-12-28/grammar-n2-n1/README.md`). The course has 354 items, N5 to N1, and every one has a lesson.

The app shows new lessons only once the pack is built again.

The checkers also saw sentences the pack counted as certain for the wrong use, so that a study page would show them beside another
lesson. The rules were corrected for all of them on 24 December, each held by a line in `checks.tsv`: のようだ, 方 after a whole verb,
過ぎる by itself, real places with ところ, the short 待たされる, ついてくる, 席について, ようとしている, 必要としている, ことによると,
取って代わる and なんて. The four uses that had no certain sentence have some now (of translated Tatoeba sentences: `wake.reason` 15,
`ni-yotte.means` about 220, `ni-yotte.varies` 41, `aida.throughout` 86), and `you.seems` went from 1 to 485.

What the rules still can't tell: a place named by its own noun (そのコーヒー店は私が好んでいくところだ), 方 as a polite "person"
(年配の方が好きです), and 私について読みなさい, read after me.

When two groups that get compared are written side by side, tell each writer which lesson carries the comparison (らしい beside みたい went to `rashii`).

## Prompt for a writer

> Write the grammar lessons ITEMS for GuidedLanguage, a Japanese study app. First read `F:\Projects\GuidedLanguage\docs\lessons.md` (the
> sections "What the owner wants", "A lesson" and "The guides", the rows for your items in "What the written lessons promise", and what was
> settled in the earlier rounds), then the two model lessons `content/ja/grammar/wa.topic.md` and
> `ga.subject.md`, then the headers of your items and their form pages in `content/ja/grammar/`, and the saved pages PAGES, several
> files to a message. Write each lesson into its own file in `content/ja/grammar/`, header unchanged. These items get mixed up with
> each other, so make the lessons agree and point out the differences where a learner would trip. Point to a later lesson only if an
> item in `seed-order.txt` will cover the point. Cite only sentences the example script shows as certain. Change no other file, commit
> nothing, fetch nothing from the web, start no agents. Then read each lesson once as a learner who has met only what comes before
> it, and fix what they would have to guess. Reply with, for each lesson: its word count and anything you were unsure of. Nothing else.

## Prompt for a checker

> Check the grammar lessons FILES in `F:\Projects\GuidedLanguage\content\ja\grammar`. You didn't write them. First read the sections "What the owner
> wants" and "A lesson" in `F:\Projects\GuidedLanguage\docs\lessons.md`, then the lessons, then the saved guide pages PAGES. (1) Facts: check
> every claim, every example and its English against the pages, not from memory. List what is wrong, stronger than the pages
> support, or unnatural Japanese, with the page that shows it; where no page covers a claim, say so. (2) As a beginner who has met only
> the items before this one in `seed-order.txt`: list each place where you would have to work out a rule from examples that differ in
> kind, where a rule has fewer than three examples, or where a question is left open. (3) As the owner: quote each line that sounds
> like a machine wrote it, or says nothing. (4) Where the lessons contradict each other or `wa.topic.md` and `ga.subject.md`. Change none of
> the project's files for now, fetch nothing, start no agents: you'll be told afterwards which findings to correct. Write to the file FINDINGS a numbered list for each lesson, worst first, each
> with the line quoted and what to do about it. Leave out praise and anything that is fine. Reply with the number of findings only.

## Prompt for the corrections

To the same checker, once the session has read the findings:

> Good findings. Now correct the lessons yourself, in place, headers between +++ unchanged. Follow all your findings, as you proposed them, except as settled here:
> SETTLED. Everything you write follows "A lesson" in docs/lessons.md: three or more of a kind, our own examples, common words, glosses for anything a reader hasn't
> met, plain English a second-language reader follows, no summing up, no em dashes. Nobody checks your new sentences but me, so hold each new claim against the pages,
> and don't add claims the pages don't support unless your finding said so. The lessons must agree with each other and with NEIGHBOURS. Then read each lesson through
> once from the top as a learner and fix what the changes broke. Change no other file and commit nothing. Reply only with what you did differently from the above, and
> any new claim no page covers.

## Running things on the stick

- `F:\Tools\uv\uv.exe run --offline ...` from `server/`, with `$env:PYTHONUTF8 = '1'`; the scripts in `docs/` also need `$env:PYTHONPATH = '.'`.
- In `docs/brainstorm/2026-12-23/`: `checks.ps1` runs the checks of `CLAUDE.md` side by side, in about 16 seconds; `commit-group.ps1` runs them,
  marks the group done above and commits it; `show.ps1` prints lessons, and `changes.ps1` saves them and shows what a checker changed.
- Git is `F:\Tools\Git\cmd\git.exe`; commit with `-c user.name=Claude -c user.email=noreply@anthropic.com`. Don't push without the owner's yes.
