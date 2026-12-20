# Brainstorm: a game designer's view (2026-12-20)

## 1. The core problem

Every check the app has, and every one proposed so far, is a pause: read, stop, answer. A pause lets the learner glean, so it measures gleaning, and checks are rare, so the app learns little per minute.

Games show why:
- **Language puzzle games** (Heaven's Vault, Chants of Sennaar) make the player a decoder; they reward slow, careful gleaning.
- **Duolingo** keeps people for years with streaks, but its verbs (assemble tiles, pick the translation) yield to surface cues, so progress measures turning up.
- **Visual novels** make some people fluent through volume and story, but "next" can be clicked without understanding: no evidence.
- **Rhythm games** supply the missing piece: when input comes at a fixed pace and you must act on it in time, working it out consciously is impossible, so only automatic skill scores.

So the learner's action must depend on meaning, not nouns; happen while the language flows, at the app's pace, so gleaning fails by design; and cost almost no time, so most of the session is input. Then the score is the evidence, and "how fast can I follow?" becomes one number that rises for two years.

One fix applies to everything below. The blind guesser scored 18 of 34 because world knowledge predicts the answers. Make every check two-sided: the same moment exists in two versions with opposite right answers, so only the Japanese decides.

## 2. Concepts

### A. Impostor (the stream)

**Minute to minute:** a conversation plays line by line at a speed the app sets: audio on listening days, scrolling text on reading days. About one line in six is an impostor that doesn't belong; press space to catch it. Three misses or false alarms end the run. Then the reveal: every line with its English, impostors marked, missed ones replayed.

**Impostor tiers,** climbing from gleaning to understanding:
1. Topic jump (a line from another conversation): nouns are enough.
2. Same topic, wrong logic (another conversation's line sharing two or more content words): you need what is said about the nouns.
3. Swapped connective (だから for でも, のに for から): you need the logic between lines.
4. Authored: a reply to a question nobody asked, or a contradiction of an earlier line.

Speed is the second dial, slow to native.

**Why it builds understanding:** extensive listening with attention enforced. Any line may be the fake, so drifting off costs a life; the only winning strategy is following every line's meaning, in order, without stopping, hundreds of lines a session.

**Evidence:** hits and false alarms over every line give a sensitivity score (d') per tier and speed. Response time from the line's end shows whether it was understood as it went by. A staircase on speed finds each day's **follow speed**: the fastest pace at which the learner still catches most impostors. Each miss names the word or grammar item it hinged on, so review is fed by evidence, not self-grades.

**Cost:** tiers 1 to 3 are code: impostors matched by length, coverage and shared lemmas; connectives swapped by rule. (This assumes the chat corpora keep conversation order; Tatoeba's lone sentences can't do it.) Audio is rendered ahead by a free local voice (VOICEVOX, credit required), no tokens; browser playback rate changes speed without shifting pitch. Tier 4 needs a few thousand authored lines.

**Strongest objection:** fairness. Casual chat has real non-sequiturs, and a code-picked impostor sometimes fits; unfair misses kill a game fastest. And sensing a wrong line takes only partial understanding. An "unfair" button on the reveal prunes bad items.

### B. Shift Work (Papers, Please in Japanese)

**Minute to minute:** you run a ticket window or a checkpoint. Customers speak; you act: two tickets, not the express; refuse entry unless they hold a permit. Each day opens with a bulletin whose new rules are the day's grammar (〜なければ, 〜以外, 〜場合). The queue supplies the speed.

**Why:** learning by acting out instructions, with a deadline. Conditionals, negation, quantities and who-does-what all change the action, so nouns alone fail.

**Evidence:** the world after your action, compared with the request's meaning; nothing graded or asked. Latency from the end of speech.

**Cost:** requests generated in code from templates over a small world with structured meanings, endlessly varied; flavour lines authored ahead (low thousands); a lot of game code.

**Strongest objection:** the world's language is concrete, templated, narrow. Excellent from zero to N4; it cannot reach N2 essays or casual chat.

### C. Twin Scenes (a serial drama you act in)

**Minute to minute:** a voiced serial story, with you as a character, plays without stopping. Every few minutes it pauses two seconds and you act: take the umbrella or not. The line before each choice exists in two opposite versions ("it'll clear up" / "it's about to pour"); you hear one at random. A wrong choice plays its consequence, then rewinds.

**Why:** a story you want to continue is the strongest two-year hook there is, and the twin removes guessing by construction.

**Evidence:** choices across random twins; a guesser passes ten in a row about once in a thousand. Choice times are logged.

**Cost:** authored ahead: a year at 15 minutes a day is about 15,000 to 20,000 lines, roughly a week of a plan's tokens spread over months. Voicing is free.

**Strongest objection:** sparse evidence (one check per 20 or so lines), model-written fiction may be bland, no replay value, too little volume alone.

### D. Corridor (a runner built on the maze task)

**Minute to minute:** a sentence builds left to right, a phrase at a time. At each step two phrases appear, one fitting, one not; pick in time or crash, as the pace rises. Psycholinguists use this "maze task" to show exactly where comprehension breaks.

**Why:** listening runs strictly left to right; nouns-first reconstruction fails when you must commit at every phrase.

**Evidence:** accuracy and latency per phrase pinpoint the particle, conjugation or grammar item that stalls you. A guesser passes an eight-step sentence once in 256.

**Cost:** code: MeCab splits phrases; same-kind distractors that are wrong in context, safest when a small local language model scores them once ahead on our PC (no subscription tokens).

**Strongest objection:** it is reading, it tests local fit rather than whole meaning, and distractor fairness again.

## 3. The bet: Impostor

- **Evidence per minute:** nearly every second is input at the set pace, and every line is a test (a false alarm on a real line counts): far more evidence per minute than comprehension questions.
- **One verb from zero to N2:** at zero the units are words (catch the word that isn't food), then phrases, lines, conversations, essays.
- **Little new content:** it runs on the corpus, analyser and grammar rules, for no tokens.
- **The owner's number:** it answers "how would I know what I know?" with follow speed in morae per second, plotted daily for two years. For scale, learner-friendly Japanese is about 5 to 6 morae a second (studies of "Easy Japanese" found 320 to 360 a minute felt ideal); natural conversation is faster.

The daily line: a briefing (5 to 10 new words or grammar items in context), three stream runs at the staircase speed with reveals, then a Twin Scenes episode as the closing reward. Shift Work could carry the first months.

### The test: one learner, one week

**Build (days 1 and 2, code only):** 150 chat conversations where the owner knows at least 95% of the words; tier 1 and 2 impostors; text mode first (lines advance at a set characters per second, so no audio is needed on this PC); space to flag; every line and timing logged; the reveal with English and an "unfair" button. Plus a **gleaning bot** that sees only content words in dictionary form (no particles, no endings) and flags lines whose words overlap little with the conversation so far: the owner's gleaning strategy as a program.

**Play (days 2 to 6):** 15 minutes a day, staircase on speed.

**Day 7:** a run on fresh conversations, then the owner translates 20 of its lines; we score them afterwards against the English.

**What would convince a sceptic, fixed before starting:**
1. The bot does well on tier 1 and near chance on tier 2 (d' under 0.5): tier 2 can't be passed on nouns.
2. At slow speed the owner clearly beats the bot on tier 2 (d' above 1.5), and their d' falls as speed rises: the first drawing of the curve where understanding gives way to gleaning.
3. Lines from stretches where the owner caught the impostors are translated correctly far more often than lines from stretches they missed: the score tracks understanding.
4. Fewer than 1 impostor in 10 marked unfair; otherwise filter the corpus first.
5. The owner wants to play on day 8 unasked.

If 1 or 2 fails, the mechanic measures gleaning and is dropped after a week. Whether follow speed carries over to new material is the long-term question a week can't settle.
