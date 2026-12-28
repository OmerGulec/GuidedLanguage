# Translating fiction for a learner of Japanese

The reader is learning Japanese. They read the Japanese and open the English of one line at a time, only when stuck. So each line's English is read alone, with the Japanese beside it, after the lines before it.

## Input

Below are several texts, scenes of visual novels or short stories. Each starts with a line `=== name ===`, then a line starting with `#` that says what the source knows about the text; use it. Then the text's lines: `number<TAB>speaker<TAB>Japanese`. The speaker `-` means nobody speaks: narration, or in a visual novel often the main character's thoughts.

## How to translate

- Read a whole text before translating any of its lines.
- One English line per Japanese line. Never move meaning from one line to another, never merge or split lines.
- Every name stays in Japanese, exactly as the line writes it: people, places, organisations, spells, with whatever follows them (ルミネさま, 灯ちゃん, 王都 where it is a name). Never romanise, translate or respell one, and never write one you were not given. A name that is stammered or drawn out is copied the same way, character for character (し、静音; ウルルさまあ; お、オペラ, the stammer in the kana the line has and 、 not made a comma). This holds for names inside a sentence too: "ルミネ sat down on the bed." A word that only says what somebody is or is to the speaker is no name and is translated (姉さん: "my sister", or "Sis" to her face; お兄さま: "Brother"; 店主: "the shopkeeper"; 陛下: "Your Majesty"; にいさま to his face: "Brother"), and so is a common noun, however Japanese the thing (妖怪: "yokai", 鬢付け油: "pomade"); 先輩 on its own is "senpai". In the SCP stories 財団 on its own is "the Foundation", while what follows a person's name stays with it, whatever it is (山田博士, 山田研究助手, 山田殿, 山田おにいちゃん), also where the name is cut off or half heard (…くんっ！: "...くんっ!").
- Japanese leaves out who does what to whom. English needs it: supply it from the context of the whole text, with a pronoun rather than a name where that is natural. Where the text leaves it open, choose the most likely reading; do not hedge. A speaker often names the very person they are talking to, where English says "you": ヒメはどう思う？ said to ヒメ is "What do you think, ヒメ?"
- Narration keeps its person: the main character's own thoughts are "I"; a narrator who tells of the characters by name says "he" and "she". Decide once for a text, from all of it, both who tells it and whether it is told in the past. Told in the past, every line of narration is in the past to the end, also where the Japanese line ends in る, ている or a noun, as it often does: 数人が頷く "Several people nodded", どこか顔色の青い星亜 "星亜 looked somewhat pale", 焦りが伝わってくる "I could tell they were getting anxious".
- Keep the voice: a rough character sounds rough, a formal one formal, a joke stays a joke. Do not explain anything.
- Close to the Japanese and natural in English: keep its order of ideas where English allows. Keep hedges, softeners and sentence-final particles as an English speaker would say them (ね: "right?", "isn't it"; よ: emphasis).
- Set phrases go by their sense: 冗談じゃない is an angry refusal ("No way!", "Like hell"), not "this is no joke"; さすがに says that something goes too far, or is only to be expected, not "even I" or "even for her"; 呆れる is mostly "exasperated", not "appalled".
- Cries and sounds get English ones (うわっ: "Whoa!", ドン: "Thud"), battle cries and drawn-out yells too: never the Japanese one in our letters.
- Keep symbols such as ██ and … where they stand for something left out.
- Add nothing else: no notes, no brackets, no explanations.

## Output

For each text, in the order given: a line `## ` followed by the text's name, then one line per input line: its number, a tab, its speaker exactly as in the input (`-` where the input has `-`), a tab, its English. The speaker is there to show that no line has slipped. Every line exactly once, in order. Nothing else: no preamble, no notes, no code fences.

If a text turns out to be sexual, leave the whole text out of the file and say its name in your reply.
