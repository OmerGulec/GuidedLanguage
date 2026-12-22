# Does anyone pick the next sentence from how a learner goes wrong? (23 December 2026)

Read from the web only: forums, support pages, store pages, papers. No app was opened. "Not found" means these
pages don't say it, not that nobody does it.

Three things an app can do with a wrong answer:

- (a) say what was wrong, there and then;
- (b) bring the same sentence or the same grammar point back;
- (c) choose a different sentence because of the slip itself (買う made as 書く, を for に).

| App | (a) | (b) | (c) | What the learner does |
|---|---|---|---|---|
| Bunpro | hints; close answers recognised | the point drops a level, and a "ghost" repeats the same sentence after hours, then days | nothing found | types one gap in a sentence, or reads and grades themself |
| Duolingo | Smart Tips, rules written by staff | sessions of your past mistakes | by concept: its blog says someone struggling with "to like" in Spanish may be given an exercise on *gustar* | mostly short exercises |
| Revita (Helsinki; Finnish and Russian, no Japanese) | hints that depend on the wrong answer | credits and penalties per grammar construct | no: picks what the learner has about a 50% chance of getting right | gaps and multiple choice in real texts |
| Robo-Sensei (Nagata, 2004, Japanese) | detailed feedback on whole typed sentences, by parser | not known | not known | builds whole sentences |
| Japanana | "what to watch out for" | grammar you miss or mix up comes back | not claimed | picks, swipes, fills gaps |
| Ponz | an AI's corrections in a chat | not claimed | not claimed | writes freely to an AI |

## Bunpro

- The next sentence: a user's answer (2022) says they generally follow the order of the Examples tab, one per
  level. No page states a rule, and none ties the choice to what was typed.
- Whole sentences: a user asked for them in February 2026. Two agreed outright; the main objection was that judging
  is "effectively impossible" without AI, there being many right translations. Nobody from Bunpro answered.
- In July 2026 a user built one outside Bunpro: an English line, type the Japanese, a language model grades it. A
  wrong sentence comes back after 7 minutes; nothing says the slip picks the next one.

## Duolingo

"Blame" (its CEO, 2020) tries to work out which concept caused a mistake, and gives up when the answer is too far off.
Its exercise picker, Birdbrain, was said in the same article not to know why an answer was wrong. So the promise "we
practise what you get wrong" is taken, at the level of a concept. How far it holds for Japanese is not said anywhere read.

## What it means for us

- (c) at the level of the slip itself was not found anywhere. It is still not an edge: it is a mechanism, and to a
  friend it sounds like what Duolingo already says it does.
- What looks open is judging a whole built sentence with no model running. Bunpro's users want to build sentences and
  take it that only AI could judge them. `../2026-12-22/judge.py` sorted eleven of eleven, but it was written after
  seeing those answers, so it has not yet been tested. Robo-Sensei did it by rules in 2004, so it is not new either.
- The cheap test: new built sentences, judged by `judge.py` unchanged, against a person's sorting written first.

## Not read

IEEE Spectrum and one Duolingo blog post did not load; the *gustar* and past-mistakes lines are from search extracts of
Duolingo's blog. Bunpro's settings page came without its list of review types. Robo-Sensei's paper is behind a paywall; that
it judges by parser is from the author's page and the paper's listing. Renshuu and MaruMori: one search, nothing found.

## Pages

- https://community.bunpro.jp/t/how-does-bunpro-choose-which-sentence-to-review-for-a-given-grammar-point/45486
- https://community.bunpro.jp/t/bunpro-faq-frequently-asked-questions/876
- https://community.bunpro.jp/t/seeing-wrong-answers-after-inputting-a-wrong-answer/193906
- https://community.bunpro.jp/t/a-review-style-that-has-you-input-full-sentences/176787
- https://community.bunpro.jp/t/bunpro-full-sentence-trainer-practice-full-sentence-output-with-feedback/201676
- https://venturebeat.com/ai/how-duolingo-uses-ai-in-every-part-of-its-app
- https://blog.duolingo.com/how-duolingo-experts-work-with-ai/ (search extract)
- https://blog.duolingo.com/duolingo-101-how-to-learn-a-language-on-duolingo/ (search extract)
- https://ar5iv.labs.arxiv.org/html/2212.01711 (Revita)
- https://www.usfca.edu/faculty/noriko-nagata (Robo-Sensei)
- https://apps.apple.com/app/id6476447175 (Japanana), https://apps.apple.com/app/id6748384144 (Ponz)
