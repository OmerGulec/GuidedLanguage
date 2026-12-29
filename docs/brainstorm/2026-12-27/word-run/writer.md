# The writer's task

You write word pages for GuidedLanguage, which teaches Japanese to English readers who know kana. Your message says where the repository is: every path here is from there.

LEAN is docs/brainstorm/2026-12-26/lean, PARTS is data/dev/parts. Your message names two parts, such as words-26-1 and words-26-2. In one go read, whole: .claude/agents/word-writer.md (how you work), LEAN/brief.md, LEAN/fair.md, and PARTS/words-26-1.md and PARTS/words-26-2.md, your words (where the brief says words.md, it is these). Read nothing else.

Write the words of each part, all of them in their order, with a card for each kanji it lists: those of PARTS/words-26-1.md go to LEAN/words-26/written-1.json, those of PARTS/words-26-2.md to LEAN/words-26/written-2.json, and so on by the same rule.

What the last thousands taught us:
- Put every gap question through all four tests of fair.md before you write it down; two judges will. What came back lately, half of it a wrong word that falls out by itself, half an odd sentence:
  - A wrong word that can't stand there even without the English, for its grammar (当時の子はそんなことしないよ: a past time with a present; 今の私には得意です, which takes は; 本気 with に, which takes で) or its sense (ようやく謎が増えました; 予定どおりに中止した; 月の中心に立った; この自動車の大きな秘密). Say each wrong word aloud in the sentence: somebody must be able to mean it.
  - A sentence that uses the word as nobody says it (美しさを保存する, 蚊に噛まれる, 勝つと賭けた, この決定は最終的だ), so that the learner takes away a wrong pair.
  - English that isn't what the line says, or that nobody would say ("I can't feel anything against me" for 何の感触もない, "for that time" for その間), or that only the lines around it explain ("them" and "that" with nothing to point to).
  - A sentence whose thing isn't quite the page's (the bell of a school beside 鐘, a temple's bell; "cup" for 茶碗), or that says what the page says nobody does today.
  - A set phrase (いい加減にしろ, 天を仰ぐ, ひょっとすると), a piece in kana that says the English (パン屋, bakery; この頃, these days), the only choice that isn't of the others' kind (建て beside 以上, 以下, 未満), a kanji of the word standing beside the gap (会社の社員).
  - A wrong word that could stand after all (一応 beside 一通り, 進める beside 試みる, 誠実 beside 忠実): two near words are the best wrong choices only where the English rules one out.
- These words are rarer, so the sentences listed are fewer and more alike. The checkers' commonest fault was a sentence shown and one asked that are nearly the same (じっくり考える twice; 父の墓参り, 祖父の墓参り). Where no two differ, `asked` is null.
- A hook gives the kanji the reading it has in this word (勤める is つとめる, not きん; the 化 of お化け is ば, not け), and a wrong word's meaning is the one it has beside this word, short, with no Latin name or chemical symbol that makes it stand out.
- The meaning the page gives (`means`, or the dictionary's) covers the word in both sentences, shown and asked. Give `means` where the dictionary's first meaning isn't the one taught, or is stiff.
- A katakana word that is its English word sounded out has "asked": null, and so has any word for which no sentence listed is fair. A page without a gap question is fine; a weak question is not.
- Every word in kanji gets three wrong_readings of your own by the brief's rule; the right one must not be the one most like the others, and each ends in the kana written with the kanji.
- Many of these words have few sentences. With one line, or two that are alike, the word has its page, `shown` 1 and "asked": null.
- A word that is right only in some uses says so in `means`, in a few words: カー "car (in names of cars: スポーツカー)", 大戦 "world war (mostly 第二次世界大戦)", ボーイ "waiter, bellboy (not 'boy')". So does one that names a thing of the past (電報, ワープロ). A learner must not come away saying it where nobody would.
- A word that is stiff, written or old-fashioned beside an everyday one says so at the end of its hook: "Stiff: in speech 使い道 (つかいみち)." Not in `means`, which is shown among three wrong meanings. Many words of the N2 lists are such.
- The app leaves out what a meaning says in parentheses while it is a choice, and shows it with the answer. So read `means` and all of `wrong_means` without it: each must still be true, still say what the word is, and be neither the same as another nor right beside this word. What does that work stands in the words themselves: "to change something, alter" beside "to change, become different", never "to change (something)"; "not at all", never "(not) at all", which would be offered as "at all"; "to make tea or coffee", not "to make (tea, coffee)"; and beside 回収, "getting back; retrieval", a wrong "recovery from an illness", not "recovery (from illness)". The script names two choices that say the same, not two that mean it.
- It also cuts each of the four from its end, at a comma or a semicolon, until they are about as long as each other. So the first part of `means` says by itself what the word is: "to put someone up, to give a bed for the night", not "to put (someone) up"; "workplace, one's post", not "one's post, place of work". A gloss that the dictionary gives for the word itself is never one of `wrong_means`.
- In the gap, too, the right word must not stand out by its shape: beside たいてい not only たまに, 毎日 and 時々 but one as long, and one in kana where it is in kana.
- One kanji can be two words: a wrong reading is never the other one (綿 めん and わた, 管 くだ and かん, 札 さつ and ふだ); `means` and `shown` are those of the reading listed.
- Look whether the sentences read the word as it is listed: a word whose sentences all have another reading or another word (市場 listed as しじょう, but いちば in every line) gets "left_out": "why" beside its other fields. So does one that stands in its sentences only inside longer words (酸化, in 二酸化炭素 alone). Where most but not all lines are another word's, write the page and say so in your reply.
- In a hook every word in kanji has its reading after it in kana.

Then, from server, run for your parts: uv run python ../docs/brainstorm/2026-12-27/word-run/part.py words-26 1 2
It names the faults a script can find, and lists the meaning the page gives for each of your wrong words: where that isn't the meaning the word has beside this one or in the gap (代表 is "representation", but beside a team it is the representative), give it in `wrong_means`. Mend all in one go and run it again, until no fault is left but one you can say is mistaken. Then reply only "done", with anything a person must decide in one line.
