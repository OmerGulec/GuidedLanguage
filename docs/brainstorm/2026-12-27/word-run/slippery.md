# The task of naming slippery words

You sort words for GuidedLanguage, which teaches Japanese to English readers who know kana. Your message says where the repository is: every path here is from there.

Read, whole and to its last line (in parts if it is long), data/dev/next-words.md: words a learner meets after those that have a page, a line each: number, word, reading, meanings, and in brackets signs a script found. Read with it `tail -150 docs/brainstorm/2026-12-26/lean/slippery.tsv`, what was named among the words before these, for the measure.

A word is slippery when a learner who knows it is still likely to take it for another real word, or another for it: near in meaning but not in use (完了 beside 完成, 終了), a verb and its partner that does or undergoes the thing (汚す beside 汚れる), words written or read nearly alike (見下ろす beside 見下す), polite and plain, the same English with different grammar. "Same English as" is only a hint: most words that carry it are not slippery, and a plain thing (シール, 日傘) isn't. About one in four is.

Write data/dev/slippery-new.tsv, one line a slippery word in the order of the list, three fields with a tab between them: its number, the word as it is written in the list, and the one to three words it is really mixed up with, the likeliest first, with 、 between them, each a common word as a dictionary writes it. Nothing else in the file. Then check with a script that every line has three fields and that number and word are those of the list. Reply only "done" and the count.
