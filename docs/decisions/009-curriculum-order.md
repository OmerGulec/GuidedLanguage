# 009 — Curriculum order

Status: accepted

All ranking lives here.

**Candidates.** Items not yet introduced, marked known or marked ignored; other spellings of words well known; rungs that have just unlocked; contrast cards whose two items are both known. Kana come first and are the only candidates until all are introduced.

**Rank.** Grammar is taught in the authored order (`content/ja/grammar/seed-order.txt`), which lists every item, each once its prerequisites are known, so that grammar is taught as a system and not as the library happens to use it; it comes before words in the day's queue, paced by the grammar cap. Words rank by frequency: the number of library passages containing its item, each source counting at most the source cap; a grammar use counts a passage by its highest probability there. Rank is frequency divided by the effort for its item kind. Ties break by id. A smarter ranking replaces this only after beating it in the simulator (012). (Changed 6 December 2026 by the owner: ranked by frequency, grammar moved with the library's makeup, ね third and the potential form eleventh once chats entered it. In the simulator the authored order costs about a tenth of the chats readable at days 30 and 60 and nothing by day 180.)

**Kanji and kanji readings** rank by Σ (1 + lapses) over the learner's known words that contain them.

**Hard edges.** An item is a candidate only once its prerequisites are known (formations: introduced). Prerequisites are the authored ones in lesson headers (010), plus: a form after what it is derived from (007), a pattern after its parts unless its lesson says it is met as a chunk, a formation before the uses built on it. A system is never a candidate and holds nothing back: it is explained on the pages of its members (changed 28 November 2026 by the owner, after a system page reached a learner with nothing to learn from). Nothing is a candidate without an example to show, but for a word the learner chose (below): a word needs an eligible passage, a grammar use one that settles it, a formation a use built on it that has one (013).

**Building blocks** (formations) take the rank of their highest-ranked dependent.

**Filling the day.** Explanation steps and re-teaching first, then candidates in rank order. A new item takes a slot from the new budget; a rung that unlocked takes a slot from an equal allowance of its own, so a goal with more rungs adds cards without slowing the pace of new words. Grammar uses and formations share a grammar cap; kanji and kanji readings a kanji cap.

**Other spellings** (29 December 2026, by the owner). A word's other spelling (004) is a candidate once a `recognize` card of the word has graduated, was right when last asked and has a stability of 21 days or more. It takes a slot of the new budget, two a day at most and never more than half the budget, after the words chosen with Learn this and ahead of the rest, so that it comes at a steady pace: ranked by its own frequency an old spelling (其れ) would wait behind thousands of new words. The order is the most used first, by the mean of its place in our library and in 4,000 old novels and essays, since our library holds nothing old. As for any second card, the word is not due that day and has rested the set spacing.
- Tested in use: once 19 of the first 20 are read right at first sight, the cards teach nothing and go (`api.overview` counts them).

**Latin letters.** A word written in Latin letters (ＰＣ, YouTube) counts as known (013) and is never a candidate.

**Overdue reviews** beyond the review cap: what a look-up made due, then words the learner chose, whose place among our texts' words would have them last, then cards of the most frequent items first (30 December 2026, by the owner).

**Learn this.** A word the learner chose, in the reader or in the Dictionary, comes first among new words from the next day on, in the order chosen and as many a day as the learner sets, three unless they do; the rest wait, however many. Frequency keeps the rest of the day, since the first thousand words matter most. Any word that has a meaning can be chosen, whether or not a sentence of ours holds it, and it is learned in the spelling it was met in. Don't learn this takes it back, page and all, until its first question is answered. (Changed 30 December 2026 by the owner, `docs/today.md`: only a word that a translated sentence of ours showed as the only unknown could be chosen, and twenty at most waited.)

**Reading** offers the text with the longest readable stretch among texts not skipped, taking in turn the sources that have one (the source cap), skipping those whose display policy forbids it and those without English for every line (24 December 2026, by the owner: a learner stuck on a line can always see what it says). Texts that follow one script count as one. A stretch is consecutive sentences of one text with 95% of their words known (a fading word by its value; grammar, names and numbers left out of the count) and no sentence holding more than one unknown word or grammar form; a sentence of fewer than three words and forms neither breaks a stretch nor lengthens it. Nor does a line the learner has read in that text before, so a text comes back once three new lines of it can be read, on another day than the one it was read on. (Changed 25 December 2026 by the owner: a text was offered once, on its first few readable lines, and never again; a simulated learner had used up the translated texts by day 268, having read 7% of them.) Until twenty texts hold a stretch of three sentences, Reading offers Tatoeba sentences, fewest unknowns first, and they fill a day the texts cannot. A sentence of fewer than three words and forms is not offered on its own (13 December 2026, by the owner: a day counted in words was otherwise mostly one-word sentences such as メアリー好き！). (Changed 6 December 2026 by the owner, from fewest unknowns, which served one-word sentences already known; `docs/reading.md`.)

**The graph.** Grammar items, their parts and edges are authored data (010), seeded from a hand-ordered beginner list with vocabulary moved to words and the grammar natural text needs added: てしまう, ようだ/みたい/らしい, はず, わけ, ため, ように, ところ, ばかり, honorific and humble verbs, and the structures of 008.

**Placement.** Systems and structures can be passed with a quick check, so learners whose first language already works this way (Turkish, Korean) skip them.

**Check.** Grammar added to the graph is placed in the authored order when it is written; the build refuses grammar the order leaves out.
