# Listening lens: brainstorm, 2026-12-20

## 1. The core problem

Gleaning isn't a study habit. It's what a listener does when the ear delivers only part of the words. Field (2008) calls it compensatory meaning-building: catch the stressed content words, build a plausible story, and patch it with whatever grammar got through. Japanese is the worst case for this. The pieces that decide what was said (ない, た, たい, られ, させ, たら, って, んだ, じゃない) are short, unstressed and come last, after the nouns have already sent you guessing. A self-taught learner's words are also mostly "eye words", known by their kanji shape. Aural vocabulary lags written vocabulary even for learners of alphabetic languages (Milton & Hopkins 2006).

So "knows the word" and "catches it in speech at speed" are different facts. The app records only the first, and only from self-report. It needs a second learner model that holds one number per word and per grammar item: the fastest speech rate at which this learner catches it. That number has to come from tasks gleaning can't pass and that code can grade against a clock.

Offline TTS makes this cheap. VOICEVOX is free (each voice asks for a credit) and Japanese. It has dozens of voices and a speed control, and it reports the length of every mora it speaks. Voice the corpus once, ahead of time, and the app knows to the millisecond when each word and each grammar morpheme is spoken. Listening stops being "play, then ask" and becomes a measurement.

## 2. Concepts

**Rules shared by every concept:**
- Each item's state is a speed, not Pass/Fail: for example, "caught at 1.2x, by 4 voices".
- You get one listen, as in life. A "what?" key replays the sentence and counts as a miss, the way asking someone to repeat themselves does.

### A. Catch: tap the meaning as it is said
- **What the learner does:** a meaning sits on screen ("didn't", "want to", "yesterday", "dog"). Sentences stream at the learner's rate, each in a different voice. The learner presses space when a sentence says that meaning.
  - About a third of the sentences contain it.
  - Others contain lures from the corpus: たい inside a たくない sentence, 来た against 来ない.
  - A round is 3 minutes, about 40 sentences.
- **Why it builds speed:** a tap counts only within about a second of the morpheme ending. Reconstructing afterwards scores nothing; only processing while the speech plays does. The target is a meaning, so matching the sound isn't enough. And because Japanese puts the verb last, the nouns tell a gleaner nothing about ない.
- **Evidence:** per item and per rate: hits, false alarms on lures, and reaction time from the morpheme's onset. Word monitoring like this is a standard psycholinguistic measure of real-time processing (Marslen-Wilson & Tyler 1980). If reaction time falls over the weeks, that is automatization observed directly.
- **Cost:** no tokens. Code for batch synthesis, for mapping morae to MeCab tokens to grammar-rule spans, and for searching the corpus for lures. A few GB of audio.
- **Strongest objection:** it trains listening for one thing, and the learner can ignore the rest of the sentence.

### B. Twins: gleaner traps mined from the corpus
- **What the learner does:** hears a sentence once. Two English lines appear, and there are 3 seconds to pick one. Both are existing translations of real corpus sentences. The two sentences share the same content words and differ only in grammar or in who does what: 行かなきゃ / 行かなくていい, 食べてみた / 食べちゃった, 犬が猫を / 猫が犬を.
- **Why it builds speed:** the gleaner's method (nouns and verbs, then a guess) scores exactly 50% by construction. Only catching the function words at speed beats it. The written-options trial had hand-written misreadings, and a guesser beat chance. Here the wrong option is a real sentence that a gleaner would accept.
- **Evidence:** each answer is evidence about the item or items the two sentences differ by, and the existing grammar rules name them. With 50% guessing, an item needs about 8 trials, at 5 seconds each.
- **Cost:** no tokens, because the translations already exist. Code to index passages by their bag of content lemmas and to pair passages whose function morphemes differ.
- **Strongest objection:** we don't know how many twins exist. Many items may have none at a given level. Counting them takes one script and about an hour. It is also still a quiz, taken after the sentence ends.

### C. Flow: continuous listening, with audits
- **What the learner does:** 20 minutes of connected speech in which the learner should catch 95 to 98% of the words by ear. The source is the chat corpora turned into radio plays, one voice per participant, if the threads keep their order. The learner presses space when each line has landed, and the next line plays. One line in five is followed by a Twin.
- **Why it builds speed:** automatic understanding needs volume, thousands of exposures, which quizzes can't give. The lag after a line ends puts the owner's distinction into numbers: understanding has almost no lag, while gleaning has a pause while you conjure a context. The rate climbs as lag falls and the audits hold.
- **Evidence:**
  - Lag per line, audit accuracy and replays. An additive model over the items in each line attributes these to items. A few hundred lines a day is enough for it to settle.
  - Calibration, for example "when you pressed fast you were right 91%; when slow, 64%". This answers "how would I know what I know?", and the learner no longer has to be both flight engineer and passenger.
- **Cost:** no tokens. Optionally, dialogues written by level at about 500 tokens each: 2,000 of them is about 1M tokens, roughly a week of the plan.
- **Strongest objection:** the per-item evidence is statistical, not direct. And TTS read-aloud speech is cleaner than anime or real talk.

### D. Ear first: no word is seen before it is caught
- **What the learner does:**
  - Each new word or grammar item arrives as a "narrow listening" set (Krashen): 20 to 30 sentences in many voices, all containing it, with everything else already known. Then Catch rounds on it.
  - Its kana, then its kanji, unlock only once it is caught at 1.0x.
  - Reading starts as reading-while-listening, with the text lit up in time with the voice, which improves listening fluency (Chang & Millett). Then comes listening alone.
- **Why it builds speed:** the gap between written and spoken knowledge comes from teaching through the eye. For a teenager starting from zero, the app can simply not create it. Hearing many voices carries over to new voices (Logan, Lively & Pisoni 1991, trained on Japanese learners of English).
- **Evidence:** from Catch and Twins, plus partial dictation for new words. The learner types the word in romaji, code converts it to kana and checks it against UniDic's reading.
- **Cost:** no tokens. It is a rule for what order items come in.
- **Strongest objection:** the owner is already eye-taught, so for them this is repair, not prevention. And N2 needs kanji reading, which this delays.

### E. Dictation diff: the honest exam
- **What the learner does:** hears a sentence once and types it in kana. Code lines up the typed morae against UniDic's reading and maps each error to its word and grammar item. Typical errors: a word boundary in the wrong place, a reduced form missed (ちゃった, てる), a long vowel or small っ missed.
- **Why it builds speed:** gleaning can't survive it, and every word in the sentence is tested, including ones nobody targeted.
- **Evidence:** the richest of the five, per word and per grammar item.
- **Cost:** no tokens. Code to line up the typed and correct kana.
- **Strongest objection:** it's slow, about a minute per sentence. It measures hearing plus memory and typing, not understanding at speed. It works as a weekly probe and a check on the other measures, not as the daily core.

## 3. The bet: Flow, with Twins as the audit and Catch as the repair shop

Flow is the only concept where most of the learner's time goes on the target behaviour itself: understanding connected speech at speed. Twins keep the "got it" key honest. When the model says an item slows lines down or fails audits, the item goes to a 3-minute Catch round for direct proof, then back into Flow. New items enter ear-first, and dictation is the weekly exam.

The learner sees one number per item and one overall: the rate at which they understand. It is counted in morae per second, so it compares directly with real speech, which runs at roughly 7 to 8 in conversation.

The biggest risk is that skill built on TTS voices may not carry over to human ones, so the test checks that directly.

### A one-week test on the owner
- **Build (2 to 3 days):**
  - Voice about 3,000 sentences with VOICEVOX at three rates, with timings. This is one download, and we ask first.
  - Mine twins for the roughly 30 grammar items the owner has marked Pass.
  - Make a bare Flow player (space, replay, audits) and a Catch round.
- **Control:** show 50 twins without the audio. A reader must score about 50%; if not, the options give the answer away.
- **Day 1:**
  - The gap chart: of the words and grammar the owner has passed in the cards, how many they catch by ear at 1.0x.
  - A held-out exam on set A: 40 unseen sentences on the same items, tested by dictation and twins at 1.0x and 1.3x.
- **Days 2 to 6:** 25 minutes a day of Flow and Catch.
- **Day 7:**
  - Set B, matched to set A and also unseen.
  - About 50 Tatoeba recordings by real people containing the same items, to see whether the gains carry over from TTS to human voices. Tatoeba has only about a thousand Japanese recordings, but that is enough here.
- **It is convincing if both hold:**
  1. The app's per-item speed estimates predict which items the owner misses in the held-out dictation better than the card grades do, and better than word frequency alone. That would mean the app knows what the learner knows by ear, without self-grading.
  2. On unseen sentences, including the human voices, lag and replays fall and the comfortable rate rises.
- **If the first fails,** the measurement idea is wrong, and we should drop it before building more.

Sources checked: VOICEVOX engine (github.com/VOICEVOX/voicevox_engine): its audio queries list every mora with consonant and vowel lengths, and it has a speedScale setting. For Tatoeba's Japanese audio count, manythings.org/japanese/tts gives about 1,261 sentences (undated).
