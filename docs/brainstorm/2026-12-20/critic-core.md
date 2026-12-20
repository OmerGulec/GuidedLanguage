# The twin probe, attacked

Critic's report, 2026-12-20. Findings marked "established" come from research. Everything else is my judgement.

## 1. The convergence comes mostly from the brief

- **The reports did not converge on the core as summarised.** Only first-principles bet on twin trials. Listening bet on Flow, with twins as an audit. Learners bet on re-hearing, calling the probe "better as an instrument than a diet". Cognition bet on changes made by rule, game on a conversation stream. They agreed on an instrument, and three put connected input at the centre of the day. Making the instrument the curriculum and the learner state was the synthesis's step, not theirs.
- **The brief nearly forced the instrument.** Grading by code means closed choice. Beating the 18-of-34 guesser needs a wrong option that shares the nouns and verbs, which is how the brief described gleaning. The translations make that option another translation; speed adds a clock, listening adds TTS. Same model, same brief, same history: one sample drawn four times. The idea was already in understanding.md ("wrong options from what is left over").
- **Other briefs would have produced the runners-up:** a reading brief, the maze, timed reading and a manga reader; a motivation brief, the serial and Twin Scenes.

## 2. Does it transfer?

**For:**
- **Processing instruction** (VanPatten; established): tasks where a form is the only cue to meaning improve how learners interpret it, often how they produce it. His lexical preference principle (meaning taken from content words before forms) is gleaning under another name, and the twin removes the crutch. This is the core's best support.
- **Phonetic training with many voices** (HVPT; established): large, lasting gains that carry to new talkers and words. But it trains sound categories, not grammar.

**Against:**
- **Practice is skill-specific** (DeKeyser 1997; established). Matching sentences to pictures, close to a twin probe, improved that skill for the rules practised, slowly, and little else. Processing instruction is measured mostly on sentence tasks that resemble the training; transfer to discourse is largely unstudied.
- **Fast does not mean implicit.** Timed judgements tap automatized explicit knowledge (Suzuki 2017; Vafaee et al. 2017); real-time measures such as word monitoring are better validated.
- **The owner is the natural experiment:** 29,000 reviews made them good at reviews.

**My reading:** with the English first, the task becomes target detection. The English hands over the nouns, removing word recognition, L2 listening's main bottleneck (Matthews & Cheng), which twins never test. Soon it also says where to listen: "didn't" means wait for なかった. A bot that knows the content words and listens for the one form the English lines differ on passes every minimal twin. That cue bot, not the gleaning bot, is the right check.

## 3. What breaks

- **Twins sit where gleaning doesn't fail.** Of 126,375 pairs, 90% have two content words or fewer; 3,114 have four or more. Gleaning breaks on long sentences under load. Nine mostly-N5 forms (か, た, んだ, そうだ, も, に, が, ない, な) hold 62% of minimal pairs; ように and わけ have none, ために 3, keigo and the imperative no twins at all. Half the sampled pairs were unusable.
- **Timing is blind at the end of the verb.** For た, ない, たい, んだ and か the deciding morae come last, so "within a second of the sound" and "of the end" are one window. Mora timing helps only mid-sentence: particles, conditional and relative clauses.
- **Reaction times are noisy.** A staircase needs tens of trials per track, impossible per item across 200 forms without pooling; standard RT tasks retest at about .2 to .7 (Hedge et al. 2018). Accuracy under a deadline is the robust signal.
- **Twins say nothing about words:** the content words are identical in both options.
- **Mis-tags are over-represented.** Pairs are chosen where the analyser sees a difference, so its errors (寝れない as passive) are commoner among twins than in ordinary text.
- **Synthetic speech** has read-aloud prosody, kanji misreadings and only the reductions spelled out; speeding up a recording is not fast speech.
- **English is a weak key:** chat lines were translated in context, and English tense doesn't track ている.
- **Two years** (speculation): as the diet, it is Renshuu with a stopwatch, for a teenager who wants manga.
- **From zero** twins can't run: they need known words and forms.

## 4. Fatal or fixable

**Fatal to the core as stated** (probe as curriculum, rate as state): where the twins sit, plus skill specificity. No fix makes isolated twins carry a learner through long sentences to N2.

**Fixable, for the instrument:**
- **The probe:** English after the audio, with grammar twins, who-did-what swaps, content-word swaps and form-only paraphrases (judged "same") mixed in one stream, so the cue bot falls toward chance. Check every set with three bots: English only, content words, cue detector.
- **Rare forms:** variants generated by rule from UniDic and translated ahead by a model; 20,000 shared lines at about 30 tokens is roughly 0.6M tokens. Audit pairs ahead.
- **The evidence:** deadline accuracy and a rate staircase pooled through an item model; mora timing only mid-sentence and in streams (Catch is word monitoring).
- **The speech:** UniDic readings through VOICEVOX's editable query, many voices, a check against human recordings.
- **The diet:** connected, re-heard input (Flow, the Rewatch Ladder, the Serial), probes as audits inside it.

## 5. The cheapest experiment

One sitting, no training: if the probe cannot see understanding, nothing built on it can. It needs VOICEVOX audio rendered ahead, which needs the owner's OK to download.

1. **Bots:** each of the three scores 55% or less on the probe set, or the set is fixed first.
2. **The owner, about an hour:** 150 probes at 1.0x, one listen, English after, dimensions mixed. Then 200 unseen lines from connected chat threads (at least 97% of words known), each heard once at 1.0x, the gist typed in English.
3. **Scoring:** gists scored against the reference English, blind to the probe results.

**Fixed in advance.** The core is falsified if either holds:
- lines with a form the owner failed in probes (under 70%) are mistranslated less than 10 points more often than length-matched lines with only passed forms (85% or more);
- the same split made from Renshuu grades and word coverage separates them as well or better.

If it survives: two weeks training half the forms, scored on gists. If trained forms' gist errors fall no more than untrained ones', the drill trains a test skill.

## 6. Verdict

The four-way agreement is real but was nearly dictated by the brief, and it was agreement on a sensor, not a curriculum. As a guess-proof, code-graded audit of grammar forms, with the English after the audio and its dimensions mixed, the twin probe is the best instrument in the folder. As the diet and the learner state it fails: twins are scarce where gleaning fails, the English turns it into cue detection, timing evidence vanishes at the end of the verb, and skill-specificity research and the owner's 29,000 reviews both predict it would mostly make a learner good at twins.

Sources: [Vafaee, Suzuki & Kachinske, SSLA 2017](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/45B00E85AE92D30019BFBCA135D12859/S0272263116000097a.pdf/validating-grammaticality-judgment-tests-evidence-from-two-new-psycholinguistic-measures.pdf); [Suzuki, Applied Psycholinguistics 2017](https://cambridge.org/core/journals/applied-psycholinguistics/article/validity-of-new-measures-of-implicit-knowledge-distinguishing-implicit-knowledge-from-automatized-explicit-knowledge/739914F571A52716B0B3377269336EC4); [DeKeyser, SSLA 1997](https://www.cambridge.org/core/journals/studies-in-second-language-acquisition/article/abs/beyond-explicit-rule-learning/B71581638BF89873F61F03EA1E747E5A); [Shintani, Li & Ellis meta-analysis](https://espace.curtin.edu.au/bitstream/20.500.11937/54469/2/253836.pdf); [HVPT meta-analysis, SSLA 2025](https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/6ABB8C1F32D88D53EA8D05A4565E76F6/S0272263125100879a.pdf/high-variability-phonetic-training-hvpt-a-meta-analysis-of-l2-perceptual-training-studies.pdf); [talker variability meta-analysis, JSLHR 2021](https://pubs.asha.org/doi/abs/10.1044/2021_JSLHR-21-00181); [Hedge, Powell & Sumner 2018](https://orca.cardiff.ac.uk/id/eprint/102138/).
