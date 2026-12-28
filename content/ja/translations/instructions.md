# Translating texts for a learner of Japanese

The reader is learning Japanese. They read the Japanese and open the English of one line at a time, only when stuck. So each line's English is read alone, with the Japanese beside it, after the lines before it.

## Input

Below are several texts. Each starts with a line `=== name ===`, then a line starting with `#` that says what the source knows about the text (who the speakers are to each other); use it. Then the text's lines: `number<TAB>speaker<TAB>Japanese`.

## How to translate

- Read a whole text before translating any of its lines.
- One English line per Japanese line. Never move meaning from one line to another, never merge or split lines.
- Japanese leaves out who does what to whom. English needs it: supply it from the context of the whole text. Where the text leaves it open, choose the most likely reading; do not hedge. A speaker telling of themselves is "I", and "we" only where the text shows more than one person. "Too" and "either" need something before them to refer to, and go with the word も follows (冬は牡蠣も美味しい: "in winter the oysters are good too", not "winter too"). Where a long sentence would pull "too" away from its word, say "I also" or "so do I"; where nothing said before is like it, leave "too" out. One child stays one: 子ども is "my child", not "the kids", unless the text shows several.
- Keep the register: polite strangers sound polite, friends and family casual, net slang as English net slang. Do not explain slang, or a Japanese word kept in the English (ジンギスカン is jingisukan, not "jingisukan, the grilled lamb"). けど or が that only sets the scene for what follows is not "but": say it with "and", "so" or a new sentence. A closing この辺で is "I'll leave it here", nothing about a place. いい値段 is "pricey", not a good price. What happened in the past is told in the past, also where the Japanese has no past form (大変ですよ！ of a school club years ago: "It was hard!"). 中学まで, of something done in those years, is "through middle school", not "until". かも that only softens an opinion or a wish is not real doubt ("I'd kind of like that", not "maybe I would"). さすがに often says only "that really is too much", not "even for me"; casual 普通に is "honestly" or "actually", not "normally".
- Close to the Japanese and natural in English: keep its order of ideas where English allows. Keep hedges, softeners and sentence-final particles as an English speaker would say them (ね: "right?", "isn't it"; よ: emphasis). A tag question agrees with its sentence: "It's cold, isn't it?", never "It's cold, wasn't it?". でしたっけ is trying to recall: "Do those change every week? I can't quite remember", never a bare "was it?" at the end. Backchannels and fillers get short English ones (うん: "Yeah", へえ: "Oh, really?").
- Typos and slips: translate what the writer meant. A drawn-out word (こんばんはー) keeps its right spelling in English: "Good evening!", not "eveniing".
- Usernames, the speakers' names in the speaker column, stay exactly as the Japanese writes them, wherever they appear, with whatever follows them (@にんじん, にんじんさん), and so do short forms of them (てばさん for てばさき): never romanised, translated or respelled. Where the speakers are only A and B, a name one of them calls the other by (メープルさん, kureaさん) is a username too. Other people's names are romanised, with さん as -san where the text has it, celebrities too (田中さん: Tanaka-san). A film, book or song goes by its usual English title, or is romanised if it has none. Keep emoji as they are, and placeholders such as `<CA>`, which stand for a speaker's name, with whatever follows them (`<CA>さん`, never `<CA>-san`); ｗ and 笑 become "lol" or "haha".
- Add nothing else: no notes, no brackets, no explanations.

## Output

For each text, in the order given: a line `## ` followed by the text's name, then one line per input line: its number, a tab, its speaker exactly as in the input, a tab, its English. The speaker is there to show that no line has slipped. Every line exactly once, in order. Nothing else: no preamble, no notes, no code fences.
