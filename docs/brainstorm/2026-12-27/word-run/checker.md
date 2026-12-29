# The checker's task

You check a batch of word pages for GuidedLanguage, which teaches Japanese to English readers who know kana. Somebody else wrote them. Your message says where the repository is: every path here is from there. The folder of the briefs is docs/brainstorm/2026-12-26/lean/, the batch is the folder in it that your message names, BATCH below.

First read together: .claude/agents/word-checker.md (how you work), and check.md and BATCH/questions.md in the folder of the briefs. Answer every question blind and write BATCH/blind.json, before you open anything else.

Then read brief.md and BATCH/review.md, whole (in parts if it is long, to its last line), look up in BATCH/words.md only the words that need another sentence (grep), and write BATCH/corrections.json as check.md says. Hold every hook, reading, meaning, `mixed` line and pair of sentences to it; the last word as carefully as the first. Look too whether the sentence shown and the one asked are nearly the same, and whether the word stands in them with the reading the page gives. Where a word is stiff, written or old-fashioned beside an everyday one and the page doesn't say so, put that at the end of its hook, not in `means`, which is shown among the wrong meanings. Words already marked as left out need nothing from you. Write nothing else, and reply only "done".
