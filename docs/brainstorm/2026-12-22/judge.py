"""Can code judge a built sentence with no help? It gets the words given, one expected sentence and
the learner's sentence, as typed through a kana-to-kanji conversion. It compares them joint by joint (a word
with what is attached to it) and, where they differ, asks only whether people write that joint.
Run from server/; reads the pack, writes nothing."""

import sqlite3

from langs.ja.analyser import Analyser, Token

ATTACHED = {"助詞", "助動詞", "接尾辞", "補助記号"}
POLITE = {"です", "ます", "だ"}
OPTIONAL = {"私"}

ROUNDS = [
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "母に手紙を書いた", "母に手紙を書いた"),
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "これは母が書いた手紙です", "これは母が書いたの手紙です"),
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "母に手紙を書いてもらった", "母に手紙を書いてもらった"),
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "手紙を書くのが好きです", "手紙を書くのは好きです"),
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "母が手紙を書いてくれた", "母は私に手紙を書いた"),
    ({"母", "手紙", "書く", "私", "此れ", "好き"}, "母に手紙を書きたい", "母に手紙を買いたい"),
    ({"友達", "本", "読む", "買う", "私", "此れ"}, "友達に本を読んでもらった", "友達に本を読んでもらった"),
    ({"友達", "本", "読む", "買う", "私", "此れ"}, "これは友達が買った本です", "これは友達が書いた本です"),
    ({"友達", "本", "読む", "買う", "私", "此れ"}, "友達に本を買った", "友達に本を書いてくれた"),
    ({"友達", "本", "読む", "買う", "私", "此れ"}, "この本を読みたい", "この本を読んでいたい"),
    ({"友達", "本", "読む", "買う", "私", "此れ"}, "友達に本を買ってもらった", "友達に本を書いてもらった"),
]
HELPERS = {"居る", "貰う", "呉れる", "上げる"}

analyser = Analyser()
pack = sqlite3.connect("file:../data/packs/ja/pack.sqlite?mode=ro", uri=True)
passages = [text for (text,) in pack.execute("SELECT text FROM passages")]


def joints(sentence: str) -> list[list[Token]]:
    found: list[list[Token]] = []
    for token in analyser.tokens(sentence):
        after_te = found and found[-1][-1].surface in ("て", "で")
        if found and (token.part_of_speech in ATTACHED or (token.lemma in HELPERS and after_te)):
            found[-1].append(token)
        else:
            found.append([token])
    return found


def signature(joint: list[Token]) -> tuple[str, ...]:
    """The word and what is attached, politeness aside; a joint of only an optional word is empty."""
    parts = tuple(t.lemma for t in joint if t.lemma not in POLITE)
    return () if parts and parts[0] in OPTIONAL else parts


for given, expected, built in ROUNDS:
    print(f"\n{built}")
    mine, theirs = joints(built), joints(expected)
    foreign = [j[0] for j in mine if j[0].part_of_speech in ("名詞", "動詞", "代名詞") and j[0].lemma not in given]
    if foreign:
        print(f"  NOT A GIVEN WORD: {', '.join(t.surface + ' = ' + t.lemma for t in foreign)}")
    wanted = {signature(j) for j in theirs}
    different = [(n, j) for n, j in enumerate(mine) if signature(j) and signature(j) not in wanted]
    missing = wanted - {signature(j) for j in mine} - {()}
    if not different and not missing:
        print("  SAME JOINTS")
        continue
    for n, joint in different:
        following = "".join(t.surface for t in mine[n + 1]) if n + 1 < len(mine) else ""
        text = "".join(t.surface for t in joint if t.surface not in ("です",)) + mine[n + 1][0].surface if following else "".join(t.surface for t in joint)
        print(f"  differs: {text}  written by people {sum(text in p for p in passages)} times")
    print(f"  expected instead: {', '.join('+'.join(m) for m in missing)}")
