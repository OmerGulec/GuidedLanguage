from pathlib import Path

import pytest

from core.pack import passage_id
from langs.ja.analyser import Analyser, Lexicon, Link, names, read_readings, word
from langs.ja.checks import check_links
from langs.ja.dictionary import Entry, read_jmdict
from langs.ja.homographs import read_homographs
from langs.ja.tokens import Token

ENTRIES = list(read_jmdict(Path(__file__).parent / "fixtures" / "jmdict.xml"))
CONTENT = Path(__file__).parents[2] / "content" / "ja"
READINGS = read_readings(CONTENT / "readings.tsv")


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser(read_homographs(CONTENT / "homographs.tsv"))


@pytest.fixture(scope="module")
def lexicon() -> Lexicon:
    return Lexicon(ENTRIES, READINGS)


def item(spelling: str, reading: str) -> str:
    entry: Entry = next(
        e for e in ENTRIES if spelling in (*e.spellings, *e.readings) and reading in e.readings
    )
    return word(entry).id


def links(analyser: Analyser, lexicon: Lexicon, text: str) -> dict[str, Link]:
    return {t.surface: lexicon.link(t, e) for t, e in lexicon.words(analyser.tokens(text))}


def test_kana_conjugation_links_to_the_dictionary_entry(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    found = links(analyser, lexicon, "もうわかった。")["わかっ"]
    assert found == Link(item("分かる", "わかる"), "わかる", phonetic=True)


def test_kanji_surface_keeps_its_kanji_spelling(analyser: Analyser, lexicon: Lexicon) -> None:
    found = links(analyser, lexicon, "もう分かった。")["分かっ"]
    assert found == Link(item("分かる", "わかる"), "分かる", phonetic=False)


def test_a_word_is_found_as_spelled_with_katakana_or_as_written_in_kana(
    analyser: Analyser,
) -> None:
    # As JMdict lists them: 筋トレ, a spelling with katakana in it; つくね, a dish the analyser
    # reads as a form of 捏ねる.
    training = Entry(
        2112490,
        ("筋トレ",),
        ("きんトレ",),
        (("strength training",),),
        frozenset({"n"}),
        False,
        "thing",
    )
    dish = Entry(
        1567400,
        ("捏ね",),
        ("つくね",),
        (("meatball",),),
        frozenset({"n"}),
        False,
        "thing",
        kana=True,
    )
    knead = Entry(
        1567410, ("捏ねる",), ("こねる",), (("to knead",),), frozenset({"v1"}), False, "action"
    )
    lexicon = Lexicon([training, dish, knead], READINGS)

    assert links(analyser, lexicon, "筋トレに行く。")["筋トレ"] == Link(
        word(training).id, "筋トレ", False
    )
    assert links(analyser, lexicon, "つくねを食べた。")["つくね"] == Link(
        word(dish).id, "つくね", True
    )


def test_reading_separates_words_that_share_a_spelling(lexicon: Lexicon) -> None:
    for reading in ("わたし", "あたし"):
        token = Token(
            surface="私",
            lemma="私",
            base="私",
            reading=reading,
            written_reading=reading,
            surface_reading=reading,
            part_of_speech="代名詞",
            subtype="*",
            conjugation="*",
            inflection="*",
            start=0,
            end=1,
        )
        assert lexicon.link(token, lexicon.entry(token)).item == item("私", reading)


def test_lemma_beats_other_words_with_the_same_reading(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    assert links(analyser, lexicon, "ここにいる。")["いる"].item == item("居る", "いる")
    assert links(analyser, lexicon, "することがある。")["こと"].item == item("事", "こと")


def test_reading_corrections_replace_the_analysers_formal_reading(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    assert links(analyser, lexicon, "私は行く。")["私"].item == item("私", "わたし")


def test_katakana_loanword_is_a_phonetic_spelling(analyser: Analyser, lexicon: Lexicon) -> None:
    found = links(analyser, lexicon, "コーヒーを飲む。")
    assert found["コーヒー"] == Link(item("コーヒー", "コーヒー"), "コーヒー", phonetic=True)
    assert found["飲む"].item == item("飲む", "のむ")


def test_names_numbers_and_particles_are_not_words(analyser: Analyser, lexicon: Lexicon) -> None:
    assert list(links(analyser, lexicon, "東京に行く。")) == ["行く"]
    assert links(analyser, lexicon, "三") == {}


def test_a_name_stays_a_name_unless_a_dictionary_word_takes_it_in(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    def named(text: str) -> list[str]:
        tokens = analyser.tokens(text)
        return [name.surface for name in names(tokens, list(lexicon.words(tokens)))]

    assert named("トムは東京に住んでいる。") == ["トム", "東京"]
    assert named("日本語を話す。") == []


def test_unknown_word_gets_an_unresolved_item(analyser: Analyser, lexicon: Lexicon) -> None:
    token = next(t for t in analyser.tokens("猫だ。") if t.surface == "猫")
    assert links(analyser, lexicon, "猫だ。")["猫"].item == lexicon.unresolved(token).id
    assert lexicon.unresolved(token).id == "u:猫/ねこ"


def test_spans_point_at_the_surface_despite_spaces(analyser: Analyser, lexicon: Lexicon) -> None:
    text = "今日 は　お茶 を飲む。"
    words = [token for token, _ in lexicon.words(analyser.tokens(text))]
    assert [text[t.start : t.end] for t in words] == [t.surface for t in words]
    assert "お茶" in [t.surface for t in words]


def test_a_run_of_tokens_listed_as_one_word_is_one_word(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    assert links(analyser, lexicon, "お茶を飲む。")["お茶"] == Link(
        item("お茶", "おちゃ"), "お茶", phonetic=False
    )
    assert links(analyser, lexicon, "おちゃを飲む。")["おちゃ"] == Link(
        item("お茶", "おちゃ"), "おちゃ", phonetic=True
    )


def test_a_compound_verb_ends_in_the_dictionary_form(analyser: Analyser, lexicon: Lexicon) -> None:
    found = links(analyser, lexicon, "子供が泣き出した。")["泣き出し"]
    assert found == Link(item("泣き出す", "なきだす"), "泣き出す", phonetic=False)


def test_the_longest_listed_run_wins(analyser: Analyser, lexicon: Lexicon) -> None:
    found = links(analyser, lexicon, "自動車事故があった。")
    assert found["自動車事故"].item == item("自動車事故", "じどうしゃじこ")


def test_names_and_changed_sounds_still_join(analyser: Analyser, lexicon: Lexicon) -> None:
    assert links(analyser, lexicon, "日本語を話す。")["日本語"].item == item("日本語", "にほんご")
    found = links(analyser, lexicon, "日曜日に行く。")
    assert found["日曜日"].item == item("日曜日", "にちようび")


def test_words_apart_in_the_text_stay_apart(analyser: Analyser, lexicon: Lexicon) -> None:
    assert list(links(analyser, lexicon, "日本 語を話す。")) == ["語", "話す"]


def test_set_phrases_are_read_as_their_parts(analyser: Analyser, lexicon: Lexicon) -> None:
    found = links(analyser, lexicon, "その時、雨が降った。")
    assert found["その"].item == item("其の", "その")
    assert found["時"].item == item("時", "とき")


def test_a_counter_stays_with_its_number(analyser: Analyser, lexicon: Lexicon) -> None:
    assert links(analyser, lexicon, "６時に起きた。")["時"].item == item("時", "じ")
    assert links(analyser, lexicon, "一日中働いた。")["日"].item == item("日", "にち")


def test_passage_id_ignores_width_and_surrounding_space() -> None:
    assert passage_id("tatoeba", "ＡＢＣです。 ") == passage_id("tatoeba", "ABCです。")
    assert passage_id("tatoeba", "です。") != passage_id("aozora", "です。")


def test_link_checks_report_words_linked_elsewhere_or_not_at_all(
    analyser: Analyser, lexicon: Lexicon, tmp_path: Path
) -> None:
    checks = tmp_path / "link-checks.tsv"
    checks.write_text(
        "# sentence\tword\tspelling\treading\n"
        "ここにいる。\tいる\t居る\tいる\n"
        "ここにいる。\tいる\t要る\tいる\n"
        "ここにいる。\tねこ\t猫\tねこ\n",
        encoding="utf-8",
    )
    assert check_links(analyser, lexicon, {}, {}, checks) == [
        "ここにいる。 いる: linked to 居る (いる), expected 要る (いる)",
        "ここにいる。 ねこ: not linked, expected 猫 (ねこ)",
    ]


def test_a_stammer_is_not_a_word_that_sounds_like_it(analyser: Analyser) -> None:
    ancestor = Entry(1, ("祖",), ("そ",), (("ancestor",),), frozenset({"n"}), True, "thing")
    note = Entry(2, (), ("ソ",), (("so",),), frozenset({"n"}), False, "thing", kana=True)
    lexicon = Lexicon([ancestor, note], READINGS)
    assert links(analyser, lexicon, "そ、そうか。")["そ"].item.startswith("u:")


def test_sou_suru_is_not_read_as_a_rare_verb_that_sounds_like_it(analyser: Analyser) -> None:
    report = Entry(
        1, ("奏する",), ("そうする",), (("to report",),), frozenset({"vs-s"}), True, "action"
    )
    lexicon = Lexicon([report], READINGS)
    assert "そうしよう" not in links(analyser, lexicon, "そうしよう。")


def test_kana_the_analyser_takes_for_a_rarer_word_links_to_the_one_meant(
    analyser: Analyser,
) -> None:
    def verb(id: int, spelling: str) -> Entry:
        return Entry(id, (spelling,), ("つく",), (("to",),), frozenset({"v5k"}), True, "action")

    token = next(t for t in analyser.tokens("ニューヨークについた。") if t.surface == "つい")
    taken, meant = verb(1, token.lemma), verb(2, "付く")
    lexicon = Lexicon([taken, meant], READINGS, {(token.lemma, token.reading): 2})
    assert lexicon.entry(token) == meant


def named(id: int, spelling: str, reading: str, part_of_speech: str = "n") -> Entry:
    spellings = (spelling,) if spelling else ()
    meaning = (("something",),)
    return Entry(
        id,
        spellings,
        (reading,),
        meaning,
        frozenset({part_of_speech}),
        False,
        "thing",
        kana=not spelling,
    )


def test_a_foreign_word_or_a_name_is_no_native_word_that_sounds_like_it(
    analyser: Analyser,
) -> None:
    rich, favour, eco = named(1, "富む", "とむ"), named(2, "依怙", "えこ"), named(3, "", "エコ")
    new, acid = named(4, "新た", "あらた"), named(5, "有機酸", "ゆうきさん")
    lexicon = Lexicon([rich, favour, eco, new, acid], READINGS)
    found = links(analyser, lexicon, "トムとアラタとユウキさんのエコな車。")
    assert found["エコ"].item == word(eco).id
    others = {link.item for surface, link in found.items() if surface != "エコ"}
    assert others.isdisjoint({word(rich).id, word(new).id, word(acid).id})


def test_a_sound_is_the_word_it_makes_with_its_to(analyser: Analyser) -> None:
    dish, smoothly = named(1, "皿", "さら"), named(2, "", "さらっと", "adv")
    lexicon = Lexicon([dish, smoothly], READINGS)
    assert links(analyser, lexicon, "さらっと書いた。")["さらっ"] == Link(
        word(smoothly).id, "さらっと", phonetic=True
    )
    assert links(analyser, lexicon, "さらっ。")["さらっ"].item != word(dish).id


def test_a_sound_listed_without_its_to_is_that_word(analyser: Analyser) -> None:
    suddenly, at_once = named(1, "", "パッ", "adv"), named(2, "", "パッと", "adv")
    lexicon = Lexicon([suddenly, at_once], READINGS)
    assert links(analyser, lexicon, "明かりがパッとついた。")["パッ"].item == word(suddenly).id


def test_a_sound_is_no_noun_that_sounds_like_it(analyser: Analyser) -> None:
    credit = named(1, "", "クリット")
    found = links(analyser, Lexicon([credit], READINGS), "くりっとした目だ。")
    assert word(credit).id not in {link.item for link in found.values()}


def test_a_number_in_figures_is_no_word(analyser: Analyser) -> None:
    lexicon = Lexicon([named(1, "", "テン"), named(2, "", "フィフティー")], READINGS)
    assert links(analyser, lexicon, "１０のうち５０は。").keys() == {"うち"}


def test_around_what_time_is_not_the_word_for_when(analyser: Analyser) -> None:
    when, about = named(1, "何時頃", "いつごろ"), named(2, "頃", "ころ")
    found = links(analyser, Lexicon([when, about], READINGS), "何時頃に寝ますか。")
    assert found["頃"].item == word(about).id
    assert "何時頃" not in found


def test_a_welcome_is_no_form_of_the_verb(analyser: Analyser) -> None:
    welcome, be = named(1, "", "いらっしゃい", "int"), named(2, "", "いらっしゃる", "v5aru")
    lexicon = Lexicon([welcome, be], READINGS)
    for text in ("いらっしゃい。", "いらっしゃいませ。"):
        assert links(analyser, lexicon, text)["いらっしゃい"].item == word(welcome).id
    assert links(analyser, lexicon, "中にいらっしゃいます。")["いらっしゃい"].item == word(be).id


def heard(analyser: Analyser, text: str, surface: str) -> tuple[str, str]:
    """How a word of a text is read, and what kind of word it is."""
    token = next(t for t in analyser.tokens(text) if t.surface == surface)
    return token.written_reading, token.part_of_speech


@pytest.mark.parametrize(
    ("text", "surface", "reading"),
    [
        ("今日君に会えてよかった。", "君", "きみ"),
        ("田中君が来た。", "君", "くん"),
        ("明日は他に予定がある。", "他", "ほか"),
        ("あと1日しかない。", "日", "にち"),
        ("三日かかった。", "日", "か"),
        ("十二日に会う。", "日", "にち"),
        ("十四日に会う。", "日", "か"),
        ("それは１日でできる。", "１日", "いちにち"),
        ("４月１日に会う。", "１日", "ついたち"),
        ("父は今病院で仕事だ。", "今", "いま"),
        ("今学期は忙しい。", "今", "こん"),
        ("あの時は楽しかった。", "時", "とき"),
        ("６時に起きた。", "時", "じ"),
        ("ドアが開いた。", "開い", "あく"),
        ("店は９時に開きます。", "開き", "あく"),
        ("ドアを開いた。", "開い", "ひらく"),
        ("差が開いた。", "開い", "ひらく"),
        ("店が開かれた。", "開か", "ひらく"),
        ("店は何時まで開いていますか。", "開い", "あく"),
        ("トムがお腹空いた。", "空い", "すく"),
        ("お腹を空かせている。", "空か", "すく"),
        ("席が空いた。", "空い", "あく"),
        ("辛い物が好きだ。", "辛い", "からい"),
        ("辛いものがある。", "辛い", "つらい"),
        ("彼は疑問を抱いた。", "抱い", "いだく"),
        ("猫を抱いた。", "抱い", "だく"),
        ("猫だ。抱いた。不安だった。", "抱い", "だく"),
        ("暑い日は辛いカレーだ。", "辛い", "からい"),
        ("瞬く間に終わった。", "間", "ま"),
        ("気に入った。", "入っ", "いる"),
        ("部屋に入った。", "入っ", "はいる"),
        ("いつの間にか寝た。", "間", "ま"),
        ("この間会った。", "間", "あいだ"),
        ("彼の側にいた。", "側", "そば"),
        ("彼の側に付いた。", "側", "がわ"),
        ("箱が空になった。", "空", "から"),
        ("空を見た。", "空", "そら"),
        ("予定通りだ。", "通り", "どおり"),
        ("その通りだ。", "通り", "とおり"),
        ("今何時ですか。", "何時", "なんじ"),
        ("何時も遅い。", "何時", "いつ"),
    ],
)
def test_the_words_around_a_word_settle_how_it_is_read(
    analyser: Analyser, text: str, surface: str, reading: str
) -> None:
    assert heard(analyser, text, surface)[0] == reading


@pytest.mark.parametrize(
    ("text", "surface", "part_of_speech"),
    [
        ("あの本は面白い。", "あの", "連体詞"),
        ("あの、すみません。", "あの", "感動詞"),
        ("あのすみません。", "あの", "感動詞"),
        ("俺さ、昨日ね。", "さ", "助詞"),
        ("寒さに負けた。", "さ", "接尾辞"),
    ],
)
def test_the_words_around_a_word_settle_which_it_is(
    analyser: Analyser, text: str, surface: str, part_of_speech: str
) -> None:
    assert heard(analyser, text, surface)[1] == part_of_speech


def test_this_evening_is_the_greeting_only_by_itself(analyser: Analyser) -> None:
    def surfaces(text: str) -> list[str]:
        return [text[t.start : t.end] for t in analyser.tokens(text)]

    assert surfaces("今晩は仕事だ。")[:2] == ["今晩", "は"]
    assert surfaces("今晩は！")[0] == "今晩は"


def test_an_old_verb_is_the_one_people_say_unless_it_is_written_so(analyser: Analyser) -> None:
    def verb(text: str) -> tuple[str, str]:
        token = next(t for t in analyser.tokens(text) if t.part_of_speech == "動詞")
        return token.lemma, token.written_reading

    assert verb("何も感じなかった。") == verb("寒さを感じる。") == ("感じる", "かんじる")
    assert verb("寒さを感ずる。") == ("感ずる", "かんずる")


def test_a_word_in_kanji_is_the_one_listed_under_them(analyser: Analyser) -> None:
    def verb(id: int, reading: str, *spellings: str) -> Entry:
        return Entry(id, spellings, (reading,), (("to",),), frozenset({"v5r"}), True, "action")

    take, photograph = verb(1, "とる", "取る", "盗る"), verb(2, "とる", "撮る")
    lexicon = Lexicon([take, photograph], READINGS)

    found = links(analyser, lexicon, "写真を撮った。金を盗った。")
    assert found["撮っ"].item == word(photograph).id
    assert found["盗っ"].item == word(take).id


def test_a_groan_is_not_a_word_that_sounds_like_it(analyser: Analyser) -> None:
    rabbit = Entry(
        1, ("兎",), ("うさぎ", "う"), (("rabbit",),), frozenset({"n"}), True, "thing", kana=True
    )
    lexicon = Lexicon([rabbit], READINGS)
    assert links(analyser, lexicon, "う、うん。")["う"].item.startswith("u:")
    assert links(analyser, lexicon, "うさぎの耳。")["うさぎ"].item == word(rabbit).id


def test_a_laugh_behind_a_message_is_not_the_noun(analyser: Analyser) -> None:
    laugh = Entry(1, ("笑い", "笑"), ("わらい",), (("laugh",),), frozenset({"n"}), True, "thing")
    lol = Entry(2, ("笑",), ("わら", "わらい"), (("LOL",),), frozenset({"exp"}), False, "other")
    lexicon = Lexicon([laugh, lol], READINGS)
    assert links(analyser, lexicon, "そうなんだ笑")["笑"].item == word(lol).id
    assert links(analyser, lexicon, "笑をこらえる。")["笑"].item == word(laugh).id


def test_a_linked_word_is_spelled_as_the_dictionary_has_it(analyser: Analyser) -> None:
    father, long_ago = named(1, "父", "とう"), named(2, "疾うに", "とうに", "adv")
    token = next(t for t in analyser.tokens("とうに過ぎた。") if t.surface == "とう")
    lexicon = Lexicon([father, long_ago], READINGS, {(token.lemma, token.reading): 2})
    assert lexicon.link(token, lexicon.entry(token)).spelling == "とうに"


def test_a_request_drawn_out_is_no_stripe(analyser: Analyser) -> None:
    do = Entry(1, ("為る",), ("する",), (("to do",),), frozenset({"vs-i"}), True, "action")
    stripe = Entry(2, ("縞",), ("しま",), (("stripe",),), frozenset({"n"}), True, "thing")
    lexicon = Lexicon([do, stripe], READINGS)
    assert links(analyser, lexicon, "お願いしま〜す。")["しま"].item == word(do).id
    assert links(analyser, lexicon, "しまのシャツ。")["しま"].item == word(stripe).id
