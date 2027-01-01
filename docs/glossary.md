# Glossary

One name per concept. Code, comments and documents use these and no synonyms.

| Term | Meaning |
|---|---|
| Item | Something a learner can know. Kinds: kana, word, set phrase, grammar use, formation, system, kanji, kanji reading. A word is one dictionary entry. |
| Grammar use | One form with one use (006). Includes the sentence structures of 008. |
| System | A background idea that explains several items, such as verb classes (007); never a step, explained on its members' pages. |
| Set phrase | Several words that JMdict lists as one and whose meaning the parts don't give, such as 気がする. Listed in `content/ja/phrases.tsv`, found like a grammar form, and taught and counted as a word. Some only where they open a clause: ところが is "but" there, and a place elsewhere. |
| Main meaning | The meaning on a word's card, and what an answer is graded by. JMdict's first sense, unless `content/ja/meanings.tsv` gives another. |
| Word page | What is written ahead of time for one word: its main meaning, a hook, its kanji, the words it is mixed up with, and what its questions offer. In `content/ja/words/` (`docs/words.md`). |
| Hook | The line on a word page to remember the word by. |
| Gap question | A real sentence with a word left out and its English; the learner picks the word. Asked by a word's `gap` card, for the first time once at most one other thing in the sentence is unknown (013). |
| Typing question | The same sentence, the word typed into it: asked at the end of a long interval, before the word is read (`docs/typing.md`). |
| Pick | A question answered by choosing one of a few choices, shown only when asked for. |
| Aside | What a meaning says in parentheses: what it is said of, or when. Left out while the meaning is a choice in a pick (`docs/words.md`, The choices of a question). |
| Added word | A word the learner chose with Learn this, in the Library or the Dictionary, with what they told of it: their own sentence, which meaning it had there, where it is from (`docs/today.md`). |
| Word list | Words a learner pastes because they know them already; each is marked known by hand (014, `docs/start.md`). |
| Kanji reading | A kanji with one of its readings, offered when a known word uses it. |
| Facet | One side of an item: spelling, reading, meaning, audio, pitch. Declared per language and item kind. |
| Other spelling | A spelling a word is asked in besides the one it was learned in, by a `spelling` card: 分かる for わかる, 観る for 見る. A word is given one at most, in `content/ja/spellings.json`; where it is marked first, a word not met yet begins with it (004, `docs/words.md`). |
| Spelling kind | The spelling of an occurrence: one specific kanji spelling, or kana. |
| Card | A subject and a rung, identified as `subject/rung`. The subject is an item, an item in one spelling, or a pair of items for a contrast card. |
| Ladder | The ordered rungs a goal gives an item kind (004). Each rung has a stable name. |
| Goal | What a learner wants to be able to do; chooses the rungs. |
| Situation | What is possible right now: sound, keyboard. |
| Method | How a card was answered: self-graded, typed, multiple choice, or in another app (`import`). |
| Form | An inflection, particle or multi-part pattern. |
| Formation | The skill of building or undoing a form. |
| Pattern | A form made of parts, such as てもいい. |
| Chunk | A pattern known before its parts are. |
| Form page | A form's lesson page: the idea its uses share. A file with a header like an item's, but not an item. |
| Lesson | The page that teaches a grammar item (010). |
| Credited | Of grammar: known by an import or a tick, before anything here has shown it. Its lesson comes up once before its reviews (014). |
| Lessons | The step of the day where credited grammar is taught, with what it builds on (`docs/lessons-first.md`). |
| Lesson header | The TOML header of an item's lesson file (010); together the headers are the grammar graph. |
| Seed order | The hand-ordered list of grammar items that the computed order is checked against (009), in sections whose titles the Dictionary shows. |
| Placement | Finding what grammar a new learner already reads, by a starting estimate, a short reading check and a list to adjust (014). |
| Explanation step | The short "why it means this" shown once a chunk's parts are known. |
| Source | Where passages come from, with license and display policy. |
| Passage | A short self-contained text, identified by a hash of source and normalised text. |
| Text | A whole piece of real Japanese as its source has it: a chat, a thread, a scene, an article, kept as ordered sentences; each sentence is a passage. A Tatoeba sentence is a text of one sentence (`docs/reading.md`). |
| Script | A text as its source gives it to the build: who says each line and what they say, nobody for narration. |
| Stretch | Consecutive sentences of one text the learner can read now: 95% of the words known, names and numbers left out, at most one unknown word or grammar form per sentence; lines read before in the text neither break it nor count in its length (`docs/reading.md`). |
| Register | Whether a text is spoken or written, and casual, polite, formal or casual and polite (`mixed`). |
| Homograph | Kanji that write two words, such as 空く, すく of a stomach and あく of a seat. Told apart by the words around them, by the rules in `content/ja/homographs.tsv`. |
| Name | A person, a place or the like in a passage: a proper noun to the analyser that no dictionary word takes in. Shown with its reading and counted as known (013, `docs/reading.md`). |
| Counter | What stands behind a number and says what is counted: 本, 日, 人. Listed in `content/ja/counters.tsv` with how it and a number are read together (`docs/words.md`). |
| Number word | A number that is one word with its counter, since the two are read in a way of their own: 二日, 一つ, 四時. Listed in `content/ja/number-words.tsv`, and taught and counted as a word (007). |
| Ruby | A reading printed over the kanji of a word, never over the kana around them, and over digits only where they and their counter are one word (2日). The learner's readings setting chooses which are printed (v1, Library). |
| Role | What a word does in a sentence: a thing or person, an action, a describing word, or other; taken from its dictionary entry's main sense. The reading page inks words by it, and grammar in grey (`docs/reading.md`). |
| Occurrence | An item at a span of a passage, in a given spelling, with the probability that it is the item meant: 1 for a word, a share for each possible use of a grammar form. |
| Grammar rule | A token pattern over the analyser's output that finds a form and lists the uses it may have (`content/ja/grammar/rules.tsv`). |
| Modality | Reading or listening. |
| Difficulty | A passage's number of items, then its deepest nesting (008). |
| Event | Something that happened to a learner. Append-only. |
| State | Everything derived from a learner's events. |
| Study day | A local date that starts at the learner's chosen hour. |
| Due | A card is due on a study day when its recall chance would fall below the retention target by the end of that day, when a lookup made it due, or at the end of the longest interval it may have. |
| Interval | The days from a card's last answer until it is due. A long one is 60 days or more: no word has one longer until it was typed right, and none past 365 (013). |
| Overdue | Due on an earlier study day and not yet reviewed. |
| Learning step | A repetition of a card missed on the day it was learned, or failed, before it is in review; it comes once due (013). |
| Learned | First reviewed. |
| Graduated | Passed on a study day after the one it was learned, or given a starting memory by Marked known. |
| Lapse | A failed review of a graduated card that was not overdue. |
| Known | An item whose first rung has graduated and whose last review did not fail. To the learner, "Known" is the standing held, below; this one, which takes in fading items too, stays the code's word for prerequisites. |
| Standing | Where the Dictionary lists an item: held (Known ○), fading (△), missed when last asked (×) or coming (To come), by its value when the day ends (`docs/dictionary.md`). |
| Last answers | An item's last ten answers to the cards every goal asks, wherever they were given (013). |
| Re-teaching | Showing a suspended item's lesson again, then resuming its cards. |
| Value | How well a card is held at an instant, from 0 to 1 (013). Unaided, a word's value in a spelling with no reading printed over it. |
| Unknowns | A passage's expected number of unknown items, per modality (013). |
| Coverage | Of 100 lines of the Library's texts, in how many a learner knows every word and grammar form, and in how many all but one; derived from unknowns (`docs/you.md`). |
| Memory | What the scheduler knows about a card: stability, difficulty, phase, due and last review. |
| Mastery | A card's stability: how long its memory lasts without review. |
| New budget | New items per day, re-teaching included. Unlocked rungs get an equal allowance of their own. |
| Pack | The read-only build of one language's library and items. |
| Ranking | Each item's frequency, its most common spelling and the one it begins with, computed once from a pack and the other spellings. |
| Plan | What a learner does on one study day: lessons, reviews, re-teaching, new cards and passages. |
| Settled | A grammar use in one passage when it is certain there: a rule leaves the form one use, or two models agree on the label. Never from a share (013). |
