# Cognition lens: what makes understanding automatic, and how an app can see it

Brainstorm, 2026-12-20. One of five independent lenses.

## 1. The core problem

Gleaning is controlled processing: slow, serial, effortful, done after the input has arrived. The learner builds a guess from content words and world knowledge, then checks it against grammar rules they know. Second-language research knows this pattern well: learners lean on words and plausibility and use too little syntax in real time (the "shallow structure" account; well established as a tendency, debated as a fixed limit). Japanese makes it measurable. Native listeners use case particles to predict the verb before it arrives; English-speaking learners of Japanese largely do not (Mitsugi & MacWhinney 2016). Understanding is the same work done automatically and as the input arrives: words are recognised from sound fast, and without any choice about it; frequent sequences come back as single chunks; particles and endings are used as they come, so the meaning exists while the sentence is still running. Listening shows the difference because speech does not wait.

This has two consequences. For training: automaticity comes from very many repetitions of the same form-to-meaning mappings, practised the way they will be used: in real time, for meaning, on material easy enough that nothing needs decoding. For evidence: accuracy with unlimited time cannot tell gleaning from understanding, because gleaning gets there given time. Language testing makes the same split. Timed judgements tap automatic knowledge; untimed ones let explicit rules in (Ellis 2005). So only time-locked measures can tell the two apart, by asking how soon after the information arrived the learner knew. Self-grading, word coverage and after-the-fact questions all miss this.

## 2. Five concepts

### A. Catch the Change
**What the learner does.** An English line shows for 1.5 seconds, then the Japanese plays once at native speed. If the Japanese says something different, the learner presses Space the moment they notice; if it matches, they wait. About half the trials carry one meaning change made by rule:
- who did what (the が and を nouns swapped);
- polarity or tense;
- the direction of giving (あげる/くれる);
- a content word swapped for one of the same category;
- a grammar item swapped for its opposite (たい/たくない, てもいい/てはいけない).

A quarter carry a change of form that keeps the meaning (polite/plain, ている→てる, word order); these must not be flagged. Later the English comes after the audio instead, then disappears: a passage just read-while-listening replays at native speed with two to four changes.

**Why it builds speed.** The practice is the target behaviour (transfer-appropriate processing). It aims at exactly what gleaning skips: particles, endings, helper verbs. The deadline makes reconstruction too slow to score.

**Evidence.** Every change has a known timestamp, because the speech engine reports the timing of each mora (one beat of Japanese). A press within about a second of the change means the change was understood as it arrived. A press after the sentence ended means it was reconstructed, and a miss means it was not understood. Flagging a form-only change means matching sounds, not meaning. For each construction the app gets a hit rate, a latency and how much that latency varies. Royer's Sentence Verification Technique (originals, paraphrases, meaning changes; established since 1979) is the offline ancestor. The time-locking is new.

**Cost.** No tokens. The translations exist. Changes come from UniDic's conjugation data and the 200 grammar rules, and MeCab re-parses every result to reject broken ones. Audio is made ahead by a local speech engine (VOICEVOX: free, offline; downloading it needs the owner's OK).

**Strongest objection.** It keeps English in the loop. A learner may become a particle detector who never puts the meaning together. Loose chat translations make "match" trials unreliable, so use Tatoeba first.

### B. The Japanese Maze
**What the learner does.** A sentence is built one bunsetsu (a content word plus its particles) at a time. At each step two chunks appear, and the learner quickly picks the one that continues the sentence. A wrong pick ends the sentence. Each wrong option is matched in frequency and length, and its join with the previous word never occurs in the 704,287 passages.

**Why it builds speed.** There is no going back: each chunk must be fitted in before the next appears, as in listening. Predicting is rewarded.

**Evidence.** Every position gives a reaction time and a right-or-wrong. The grammar rules tag where each construction falls, so the app builds a map of which constructions are fast and steady and which are slow and erratic. The maze is an established method that pins down where difficulty lies better than self-paced reading does (Forster et al. 2009; Boyce et al. 2020).

**Cost.** Code only: word-pair tables from the corpus.

**Strongest objection.** It is reading at about a second per chunk, slower than speech. Local grammar sometimes solves it without the message, and its value as training, rather than as a measure, is untested.

### C. One Hearing
**What the learner does.** Hear a sentence once at native speed, then type it in romaji, which the app turns into kana. Sentences grow longer. The app scores by lining the typed reading up against MeCab's.

**Why it builds speed.** Raw sound fades from memory in about two seconds. A long sentence can be reproduced after one hearing only if it was cut into chunks while it played: the logic of elicited imitation, an established proficiency test. It trains splitting speech into words, the main bottleneck of second-language listening.

**Evidence.** A "span" (the longest sentence reproduced at 90%), and the kind of error at each position: unknown word, wrong split, particle, ending.

**Cost.** Code plus audio.

**Strongest objection.** It is slow (three or four sentences a minute), and someone can echo a sentence without grasping its point.

### D. The Rate Ladder
**What the learner does.** An easy passage (at least 98% known words) is read while listening at 0.8x speed, then 1.0x. Then it plays as audio only at 1.0x and at 1.2x, with a few Catch-the-Change probes after each pass. The next passage starts audio-first.

**Why it builds speed.** Automatic knowledge builds up from many encounters with easy, meaningful input (Logan's instance theory; Nation's fluency strand). Reading while listening improved L2 listening in classroom studies (Chang & Millett), and listeners adapt to fast speech quickly.

**Evidence.** The **gleaning gap**: probe accuracy with the text at one's own pace, minus probe accuracy audio-only at native speed. A gap near zero means understanding; a large gap means gleaning. Progress can be defined as closing the gap, level by level.

**Strongest objection.** The eyes dominate, so the learner may read and ignore the audio. It is mostly a way of delivering input and needs A for its evidence.

### E. Ear-First Words
**What the learner does.** Hear a word inside a short phrase and pick its meaning from two options before a deadline that shrinks from 1.5 s to 1 s. Spoken forms (ちゃう, じゃん, てる) are included.

**Why it builds speed.** In Matthews & Cheng (2015), recognising frequent words from speech predicted about half the variance in L2 listening scores. The current cards are written, so the owner's vocabulary is visual. That fits the owner's report that gleaning works on slow reading but fails when listening.

**Evidence.** This replaces Pass/Fail. A word retires when it is both fast and steady. Segalowitz's coefficient of variation (the spread of reaction times divided by their mean) falls when processing becomes automatic, not merely faster. The finding is established, though replications are mixed.

**Strongest objection.** It works on single words only: necessary, but not enough. With two choices, a guess is right half the time.

## 3. The bet: Catch the Change, with E as warm-up and D as the input

It is the only concept that is at once training, evidence and the gleaning/understanding distinction itself. It removes self-grading: the learner listens and reacts, and the app is the flight engineer. It answers "how would I know what I know?" with lines like "you catch negation as it is spoken; you catch who-did-what only after the sentence ends." Its evidence does not leak the way the questions did. A guesser gets 50% on match or mismatch, but cannot time a press to a change they never heard, and form-only changes catch anyone listening for sounds. A day: 10 minutes of E on the day's words, 15 of A on sentences containing them, and 15 of D ending in an audio-only pass that looks for changes.

**The test, one week, on the owner.** This is a multiple-baseline design, which is accepted for a single subject:
1. Take about 1,000 Tatoeba sentences in which the owner knows at least 98% of the words. Use six change types: train three (who-did-what, polarity, giving direction) and hold three back (tense, たい/たくない, passive). Test sentences are never used in training.
2. Day 1: 120 baseline trials at native speed. Then the same items untimed with the text (the gleaning gap). Then 20 One Hearing sentences as an independent measure.
3. Days 2 to 6: 20 minutes a day, trained types only.
4. Day 7: retest on new sentences.

**What would convince a sceptic:**
- (a) At baseline, swapped words are caught near the change point, while particle and ending changes are caught after the sentence ends, or missed. That would show gleaning in milliseconds. If it does not appear, the theory is wrong for this learner, and we know after one day.
- (b) On day 7, latencies for the trained types move toward the change point on unseen sentences, with no rise in false alarms on form-only changes.
- (c) The held-back types barely move, so the gain is not just practice at the task.
- (d) A gain in One Hearing would be a bonus; a week may be too short to see transfer.

**What is established and what is speculation.** Established:
- the split between automatic and controlled processing, and instance theory;
- learners' weak use of Japanese case particles;
- recognising words from speech predicting listening;
- verification and the maze as research methods.

Speculation:
- that change-detection latency is reliable for one learner (reaction-time effects for one person are noisy, so the test needs many trials per construction);
- that training on it transfers to free listening;
- that the changes made by rule sound natural enough.
