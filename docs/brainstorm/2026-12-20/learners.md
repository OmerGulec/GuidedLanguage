# What the people who made it actually did (learners' lens)

2026-12-20. One of five independent takes.

## 1. The core problem

Everyone who got from zero to understanding at speed did the same unglamorous thing: a huge amount of input they could mostly follow, much of it listening, much of it heard again. Cards were a side dish: Refold-style days are 30 to 60 minutes of Anki against hours of watching, and TheMoeWay-style communities log immersion hours and reading speed, not cards. Those who stalled did one of three things. Cards and grammar without input: 3,000 words, and they still can't follow a cartoon. Input they didn't understand: raw anime at 20% is noise. Reading without listening: visual-novel readers who read N1 text and can't follow a conversation. The step no tool solved is the owner's own distinction, turning "I worked out what that line means" (gleaning) into "I hear it and it's just there" (understanding). That step is automaticity. The people who made it built it by re-hearing language they had already understood, at full speed, many times: rewatching favourite shows, playing "condensed audio" of episodes they had seen. They did it by hand, with material too hard (native) or too scarce (graded), and never knew whether it was working: their only measure was their own feeling. The usual table puts N2 at 1,600 to 2,800 hours for learners without kanji (primary source unclear). At an hour a day that is five to seven years, so the time must go into input, and any test must be thin and honest.

The app should own that conversion: supply unlimited audio at the learner's level, schedule re-hearing of understood material until it is automatic, and measure, without self-grading, whether brand-new speech at full speed is understood.

## 2. Concepts

First, one instrument several concepts share, built so that guessing can't work.

**The gleaning-proof probe.** The learner hears a sentence once. An English line appears; Match or No match within about 3 seconds. The mismatching English is the real translation of a real corpus neighbour that shares the nouns and verbs and differs only in what gleaning skips: who did what to whom, negation, tense, if/when, can/must, passive, causative, which way a favour goes (くれる/あげる). Code finds these pairs: index the 704,287 passages by content words, keep pairs with high noun and verb overlap, different grammar-rule hits and different English. Both English lines are genuine translations, so a reader of the English alone scores about 50%, and so does a gleaner who catches only nouns and verbs. Only understanding scores high, and only fast understanding beats the clock. Later English drops out: Tatoeba sentences linked to the same English are Japanese paraphrases, giving "same meaning?" probes in Japanese only. Zero tokens.

### A. The Rewatch Ladder
**Minute to minute:** the unit is a track, a 1 to 2 minute dialogue voiced ahead of time (the chat corpora as two-voice conversations). Each track climbs over two weeks:
- Glean (day 0, untimed): 0.8x with text and tap-for-meaning. This is where gleaning belongs.
- Follow (days 1, 2): 1.0x with the text highlighted in time with the voice.
- Bare (days 4, 8): audio only, 1.0x then 1.15x, with two or three probes.
- Retired: joins a playlist for walks, no checks.

A session is about 60% new tracks, 30% re-hearing and 10% cold check: 15 lines never heard, built only from words and grammar the learner has climbed, each played once at 1.0x and probed.

**Why:** it is what successful learners did, with level and timing, which they chose badly, chosen for them. In a 13-week study, reading while listening improved listening fluency more than reading alone (Chang & Millett 2014). Nation's "fluency strand": speed comes from fully known material under pressure to go faster.

**Evidence:** the **Cold Rate**: of new speech made from what the learner knows, the share understood in real time at 1.0x (and 1.2x), with response times. It replaces word coverage as what the app believes about the learner, and decides when new material comes in. The learner never grades anything.

**Cost:** zero tokens. Audio rendered ahead with a free local Japanese TTS (VOICEVOX), which also gives word timings.

**Strongest objection:** TTS isn't real speech (no reductions, fillers, overlap), and chat logs read aloud aren't conversation. Also, repetition may train memory of the track rather than processing; that is why the Cold Rate uses only unheard lines, so if the ladder fails, it shows.

### B. The Stream
**Minute to minute:** 15 minutes, rhythm-game style: sentence, probe, next, about 4 seconds each; speed rises while accuracy holds.
**Why:** volume of real-time processing (200 sentences a session), with feedback on each.
**Evidence:** accuracy and speed per grammar item, word and playback rate ("～させられる fails at 1.0x, passes at 0.8x").
**Cost:** zero tokens.
**Strongest objection:** isolated sentences, English in every judgement; it can become a test you get good at (listen for the negation). No successful learner got there by drilling. Better as an instrument than a diet.

### C. The Serial
**Minute to minute:** one story world (a family, a school club, a shopping street) in about 600 short episodes, vocabulary growing from 200 words to 6,000, a fixed voice per character. Each day: the next episode, then re-hearing recent ones.
**Why:** narrow input. Anime watchers report a show "clicks" around episode ten: same people, same topics, same speech habits. Context does half of native understanding; this is the nearest thing to "you just get it". It fills the beginner gap where graded material runs out.
**Evidence:** at pauses, "what comes next?": two candidate lines from the serial, same characters and words, only one following from what was just said. That takes the conversation, not the nouns.
**Cost:** about 0.5M characters; with drafts and rewrites 1 to 1.5M output tokens, a week or two of the plan, shared by every learner. MeCab checks each episode against the curriculum (new words capped, each repeated 8+ times within ten episodes) and sends back what doesn't fit.
**Strongest objection:** model fiction this long may be bland and its Japanese uneven; checking it is a project in itself.

### D. Bring Your Own Show (from about N4)
**Minute to minute:** the learner adds a video and its Japanese subtitles. The app orders their library by known words, pre-teaches each episode's needed words with its own clips, plays it with subtitles on demand, then cuts condensed audio for re-hearing.
**Why:** what carries anyone through 2,000 hours is content they love; real speech at real speed.
**Evidence:** probes against English subtitles if supplied, or "which line did you just hear?" among similar lines.
**Cost:** zero tokens; subtitles carry the timings, ffmpeg cuts.
**Strongest objection:** the app can't ship the content, so it can't guarantee the line; useless from zero.

(Dropped: dictation tests hearing, not meaning; shadowing gives no evidence without a speech model.)

## 3. The bet: A, the Rewatch Ladder

It is the only concept aimed straight at the step from gleaning to understanding, the owner's own definition of the goal. It keeps 85 to 90% of the time on listening, which matters when N2 costs thousands of hours. And it gives the app one honest number, the Cold Rate, instead of self-grades and coverage. B is its instrument, C its content when the chat corpus runs thin, D its second half.

**A one-week test on the owner**
- **Day 1, build (code only):** voice 24 one-minute chat dialogues the owner knows at 97%+ by coverage; build about 600 probes.
- **Day 1, check the instrument:** a guesser answers 100 probes from the English alone. Near 50% passes; above 60% means the probe is broken. This alone answers the 18-of-34 problem.
- **Day 1, baseline:** 100 cold lines (98%+ known words) heard once at 1.0x and probed; a matched 100 read as text and probed. If the owner reads at 85% and hears at 55% on text the app calls 98% known, word coverage is measurably dead as a measure of understanding.
- **Days 2 and 3:** glean all 24 dialogues once, untimed.
- **Days 4 to 6, 30 minutes a day, split equally:** 12 dialogues re-heard on the ladder (text, then bare; 1.0x rising to 1.15x); the other 12 get today's treatment, their new words and grammar as Pass/Fail cards.
- **Day 7:** 200 fresh cold lines, half built around the laddered dialogues' words and grammar, half around the carded ones', matched for length and frequency; each heard once at 1.0x and probed.
- **Decided in advance:** the bet holds if laddered lines beat carded lines by 15+ points (about two standard errors at 100 each), or match them with response times a quarter faster, and the owner says some lines were simply understood. If cards win or tie, re-hearing doesn't beat drilling at this dose, and I would move my bet to C.

Sources: [JLPT hours table (Wikipedia)](https://en.wikipedia.org/wiki/Japanese-Language_Proficiency_Test); Chang & Millett, "The effect of extensive listening on developing L2 listening fluency: some hard evidence", ELT Journal 68 (2014) 31-40.
