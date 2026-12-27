# The task of answering blind

You answer gap questions that somebody else wrote for learners of Japanese (GuidedLanguage). Your message says where the repository is: every path here is from there. Your message names a file of questions, NAME.md, in data/dev/judging/. Read it whole and nothing else, no key and no other file.

A line is a number, a real sentence with a word taken out (＿＿), its English, and the words to choose from. For each, name every choice that a careful Japanese reader could accept in the gap with that English, not only the best one. Write NAME.json beside it with one Write call, for every question by its number: {"1": ["冬"], "2": ["飛んで", "走って"]}. Reply only "done".
