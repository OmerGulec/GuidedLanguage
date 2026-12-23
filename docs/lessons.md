# Writing the lessons

How the grammar lessons get written from 23 December 2026, agreed with the owner that day. Whoever runs a batch starts here; the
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

Decision 010 asks for a comparison note beside each lesson; the owner agreed to a checker working from the saved pages instead. 010
still has to be brought in line, with their yes. The older `.notes.md` files stay and are worth reading before a rewrite.

## The guides

Pages are kept as text in `data/guides/`, outside the repository since they are not ours. From `server/`:
`uv run python ../docs/brainstorm/2026-12-23/guides.py SITE/NAME URL ...` fetches a page once and cuts the site's menus. The addresses are in
`data/guides/{imabi,tofugu,taekim}/links.tsv` (search them, don't read them whole); Bunpro's are
`https://bunpro.jp/grammar_points/` and the word, and a 404 means another name. Bunpro's saved pages lack its example sentences.
Agents read these files and don't fetch from the web.

## The batch of 25

The first 25 points a learner meets but for は and が, in groups of points that get mixed up. Items marked * have a lesson already, in the
old tone or too short, and are written again.

| Group | Items | State |
|---|---|---|
| 1 | da*, copula-forms*, nai, ta, desu, i-adjective-forms | |
| 2 | ka.question*, ne*, yo, mo.also*, no.link* | |
| 3 | to.and*, ya, toka, to.with, o.object* | |
| 4 | kara.from, made, ni.time, ni.goal, e | |
| 5 | ni.place, de.place, de.means, de.cause | |

Before group 1: give は and が more examples of each kind, by the rule above, since the writers copy them.

Each group:

1. Save the guides' pages for its items (no tokens).
2. One writer agent writes all the group's lessons. It reads the pages itself; don't paste them into the prompt.
3. One checker agent, new, given the lessons and the pages and not the writer's reasons.
4. The checker's findings go to the same writer (`SendMessage`), which fixes them or says why not.
5. The session running the batch reads every lesson, runs the checks and commits the group.

Group 1 runs alone. Then tell the owner what it cost (the tokens each agent reports) and give them the lessons to read. On
their yes, groups 2 to 5 run side by side. The estimate to check it against: 1 to 1.5 million tokens for the 25, so 200,000 to
300,000 for a group, checker included. Agents get no `model` setting, so they run on the session's own; the session must be
Opus 5.6.

After the 25: `teiru.ongoing` and `teiru.state` in the new tone, then the rest of `seed-order.txt`. For `te-morau`, `te.and` and `te.cause` read
`docs/brainstorm/2026-12-23/lesson-texts.md` first. The app shows new lessons only once the pack is built again, which on the stick
needs a 185 MB download: ask the owner first.

## Prompt for a writer

> Write the grammar lessons ITEMS for GuidedLanguage, a Japanese study app. First read `F:\Projects\GuidedLanguage\docs\lessons.md` (the
> sections "What the owner wants", "A lesson" and "The guides"), then the two model lessons `content/ja/grammar/wa.topic.md` and
> `ga.subject.md`, then the headers of your items and their form pages in `content/ja/grammar/`, and the saved pages PAGES. Write each
> lesson into its own file in `content/ja/grammar/`, header unchanged. These items get mixed up with each other, so make the lessons
> agree and point out the differences where a learner would trip. Cite only sentences the example script shows as certain. Change
> no other file, commit nothing, fetch nothing from the web, start no agents. Then read each lesson once as a learner who has
> met only what comes before it, and fix what they would have to guess. Reply with, for each lesson: its word count and anything you
> were unsure of. Nothing else.

## Prompt for a checker

> Check the grammar lessons FILES in `F:\Projects\GuidedLanguage\content\ja\grammar`. You didn't write them. First read the sections "What the owner
> wants" and "A lesson" in `F:\Projects\GuidedLanguage\docs\lessons.md`, then the lessons, then the saved guide pages PAGES. (1) Facts: check
> every claim, every example and its English against the pages, not from memory. List what is wrong, stronger than the pages
> support, or unnatural Japanese, with the page that shows it; where no page covers a claim, say so. (2) As a beginner who has met only
> the items before this one in `seed-order.txt`: list each place where you would have to work out a rule from examples that differ in
> kind, where a rule has fewer than three examples, or where a question is left open. (3) As the owner: quote each line that sounds
> like a machine wrote it, or says nothing. (4) Where the lessons contradict each other or `wa.topic.md` and `ga.subject.md`. Change no file,
> fetch nothing, start no agents. Reply with a numbered list for each lesson, worst first, each with the line quoted and
> what to do about it. Leave out praise and anything that is fine.

## Running things on the stick

- `F:\Tools\uv\uv.exe run --offline ...` from `server/`, with `$env:PYTHONUTF8 = '1'`; the scripts in `docs/` also need `$env:PYTHONPATH = '.'`.
- The checks of `CLAUDE.md` take about half a minute run side by side as jobs, with pytest split in three by file; pyright needs
  `F:\Tools\Node` on PATH.
- Git is `F:\Tools\Git\cmd\git.exe`; commit with `-c user.name=Claude -c user.email=noreply@anthropic.com`. Don't push without the owner's yes.
