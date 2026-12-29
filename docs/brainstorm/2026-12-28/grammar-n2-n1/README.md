# N2 and the used N1: how the list was made

82 lessons in 17 groups, 52 to 68. `list.tsv` holds them in teaching order. The run itself, with what is written, is in `docs/lessons.md`. `writer.md` and `checker.md` are what a group's two agents
are told, `imabi.tsv` the pages of Imabi for each group, and `check-citations.py ITEM ...` holds the cited sentences against the library (from `server/`, with `PYTHONPATH=.`).

## How a point got in

Every point of four published lists (jlptsensei, read from its copy on gyanmirai.com; jepang.org; Bunpro's grammar library; a count of past exams on Bunpro's forum) was counted in the library, first by regular
expression, then by token rules like the build's (`count-rules.py`). The measure is hits in 10,000 sentences, the mean of four kinds of text that each count the same: chats, visual novels, SCP stories, talk at
work and manga. Tatoeba is left out. In is 1.0 or more, or 1.5 in the chats alone. N1 stops where 80% of its use is reached (measured again below).

Out: what an older lesson teaches, what is a word (`docs/words.md`), and what is rarer. The N2 of news and reports (にわたって, をめぐって, に基づいて, に際して, を問わず) is rare because the library has no such texts,
not because the language lacks it.

`reader.md` is what a fresh reader said about the first list of 80, before it became this one.

## What was settled from it

| Group | For its writer |
|---|---|
| 52 | On no N2 list, and by far the most used: the stem that joins 183 in 10,000 sentences (365 in novels), である 66, ず and ぬ 42. Notes in `da`, `masu-stem` and `naide` mention them. `zu` is ず、 and ぬ, not ずに or ません. |
| 53 | `sae` has a note on すら. `te-made` takes までして in. |
| 54 | `nagara` has a note on ながらも. にかかわらず, whatever it is, is rare, but is told apart from にもかかわらず here. |
| 55 | こんなふうに is everyday, so it leads. `to-itta-tokoro` is only といったところだ, "about, at best", without というところで. `mama-ni`: 言われるままに is the commonest use; `mama` has a note. |
| 56 | `you.like` has a note on かのように. ごとき after a person looks down on them. 気味 is never 不気味. `darake` and `gachi` are neighbours. |
| 57 | `uru` is "be possible", never being able to: 泳ぎうる is wrong for "can swim". ありえない is most of it. `kaneru` comes before `kanenai`, which is its negative. `nikui` has a note on がたい. |
| 58 | となると is "if that's how it is", and "when it comes to". ともなると, "once it gets to the level of", is a part of the lesson. `taru` is "worthy of the name", with what that asks of them; 堂々たる and 確固たる are words. それなり has a word page. |
| 59 | `zu-ni-sumu` takes in じゃすまない, "won't end with just that". `naku-wa-nai` is a weak yes: 行けなくもない, I could go, I suppose. `koto-ga-aru` has a note on ないことはない. |
| 60 | `dake` and `bakari-de-naku` have notes on のみ and のみならず. `ni-kagiru` stays one lesson: に限る, に限って and に限らず come from one idea, a limit. `kagiri` has a note on に限って. |
| 61 | `you-ga` has だろうと, であろうと and ようとも, and 何であれ in a line. `temo`, `ta-tokoro` and `ni-shitemo` have notes on たって, たところで, にしろ and にしたって, which goes with `tatte`. |
| 62 | `to-omottara` is と思ったら, with かと思えば and と思いきや. あげく is for a bad end only, 末に for any. `buri` is after a length of time, never 食べっぷり. |
| 63 | しまい is the "won't" of しよう. じゃあるまいし is a part of `mai`. `ni-chigai-nai` has a note on に決まっている. |
| 64 | やがる is on no list, and is used more than most that are. `te-ageru` has a note on the angry てやる. |
| 65 | だけあって is as you'd expect; だけに is all the more because, often with a bad result. That contrast is the lesson. |
| 66 | 上に, 上で and the older 以上は are what learners mix up. `ue-de` is "after" on た and "in doing" on a plain verb. `wa-tomokaku` has ならともかく and ならまだしも. |
| 67 | `koso` and `te-hajimete` have notes on てこそ. |
| 68 | ようものなら, "if you so much as", is a part of `mono-nara`. Told apart from ものだ, ものの and ものか. |

An older note that a new lesson takes over is cut down to a line, or taken out, by the group's checker.

Not followed: と思われる is vocabulary (006); ことから, てたまるか, ものを, はめになる, のもとで, にして and the N2 of reports stay under the line.

## How much the lessons cover

Measured on 29 December with the final rules, over all novels, SCP stories and talk at work and every fourth chat, by the same measure as above. What the lists have and no lesson teaches was counted by regular expression, and by hand where
that takes in too much. Words are left out on both sides.

| | The new lessons | Older lessons | No lesson | Covered |
|---|---|---|---|---|
| N1 | 136 | 3 | 33 | 80% by the new ones, 81% in all |
| N2 | 217 | 151 | 30 | 88% of what the older ones left, 92% in all |

The numbers are hits in 10,000 sentences, added up over the points. The four lessons on no list (である, the stem that joins, ず, やがる) aren't in them. Give or take three points, since the last column of points is counted roughly. Five
points make 42% of the N1: すら, とはいえ, となると, なりに, ながらも.

The most used without a lesson: にて (3.6, a note in `de.place`), か何か (3.2, its parts say it), ところに and ところを (2.6, notes in `ta-tokoro`), 〜思いをする (2.1), に伴って (1.7), に従って (1.5, a note in `ni-tsurete`), 限りだ (1.3, a note in
`kagiri`), だの〜だの (1.2), を兼ねて (1.0), のもとで (1.0). The next ten N1 lessons would add about six points to the 81%, and after them come a hundred points with less than 0.7 each.

## The rules

The rules in use are in `content/ja/grammar/rules.tsv`, held by the sentences in `checks.tsv`. `rules-draft.tsv` is the first draft that the list was counted with, kept for that alone. It was wrong in these. The rules in use still have two of them, `stem-joining` and 思わぬ:

- `gatai` is named by its reading, since UniDic files にくい and がたい under one lemma. It still takes ありがたい where the analyser cuts it in two.
- `stem-joining` takes a stammer (し、してもらって) and nouns that look like stems (答え、).
- `to-omottara` only finds かと思ったら, and misses 晴れたと思ったら.
- `zu` takes 親知らず, 見ず知らず and 思わぬ, which are words. `koto-dashi` takes 仕事だし.
- `mai` takes はくまい, a name in the chats.
- `tatte` takes って that quotes (行ったって話).

Also unmarked in the library, though an older lesson teaches them: づらい (`nikui`), じゃん (`janai`), ちまう (`te-shimau`), てらっしゃる (`teiru`), and がる on a feeling (痛がる, `tagaru`).

Words the lists count as grammar that have no word page: そのもの, 裏腹, 兼ねる, 反面, 果たして, とっくに, 恐らく, したがって, それなのに, それにしても, たちまち, 何しろ, あらかじめ, 案の定, とっさに, どうにも, なおさら,
あくまでも, ろくに, なまじ, もしくは, 恐れ.
