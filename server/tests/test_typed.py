"""Telling the word a sentence asks for from another, whatever a learner types (004)."""

from datetime import timedelta

import pytest

from api.first_tries import typed_at_first_try
from api.typed import untold
from api.word_pages import Gap, OtherWord, WordPage
from core.events import Event, Retracted, Reviewed
from core.pack import Word
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from langs.ja.lookup import Lookup
from langs.ja.typed import AnotherWord, SameWord, Wanted, judge
from store.paths import GRAMMAR_RULES
from tests.history import at, event

# The most common first.
WORDS = [
    ("する", "する", "為る"),
    ("会う", "あう", "逢う"),
    ("待つ", "まつ"),
    ("取る", "とる", "撮る"),
    ("食べる", "たべる"),
    ("空く", "あく"),
    ("開く", "あく"),
    ("良い", "よい"),
    ("歯", "は"),
    ("葉", "は"),
    ("木", "き"),
    ("匹", "ひき", "疋"),
    ("来る", "くる"),
    ("或る", "ある"),
    ("私", "あたし"),
    ("先ず", "まず"),
    ("開ける", "あける"),
    ("もし", "もし", "若し"),
    ("鶏肉", "とりにく"),
    ("もしかして", "もしかして"),
    ("皆", "みんな"),
    ("本屋", "ほんや"),
    ("続き", "つづき"),
    ("町", "まち"),
    ("確認", "かくにん"),
    ("全員", "ぜんいん"),
    ("割る", "わる"),
    ("割れる", "われる"),
    ("起こす", "おこす"),
    ("起きる", "おきる"),
    ("用意", "ようい"),
    ("準備", "じゅんび"),
    ("コーヒー", "コーヒー"),
    ("今日は", "こんにちは"),
]


def lookup() -> Lookup:
    words = [
        Word(written, (written, *others), (reading,), ("meaning",), common=True, role="other")
        for written, reading, *others in WORDS
    ]
    grammar = Grammar(read_rules(GRAMMAR_RULES))
    return Lookup(words, len(words), {"ta": "た", "masu": "ます"}, Analyser(), grammar)


LOOKUP = lookup()


def judged(typed: str, word: str, written: str, read: str, *others: str) -> SameWord | AnotherWord:
    return judge(typed, Wanted(word, written, read, others), LOOKUP)


@pytest.mark.parametrize("typed", ["割った", "わった", "ワッタ", "watta", "Watta", " わった。"])
def test_the_word_is_right_in_any_spelling(typed: str) -> None:
    assert judged(typed, "割る", "割った", "わった", "割れた") == SameWord(as_asked=True)


@pytest.mark.parametrize(
    ("typed", "word", "written", "read"),
    [
        ("割る", "割る", "割った", "わった"),
        ("わります", "割る", "割った", "わった"),
        ("warimashita", "割る", "割った", "わった"),
        # Spelled as another of its spellings, or read by the analyser as another word's form.
        ("逢った", "会う", "会う", "あう"),
        ("あいた", "空く", "空く", "あく"),
        ("確認した", "確認", "確認", "かくにん"),
        # The two irregular verbs, and a spelling or reading the sentence does not have.
        ("しよう", "する", "した", "した"),
        ("きたい", "来る", "来", "き"),
        ("とりにく", "鶏肉", "鶏肉", "けいにく"),
        # Endings nobody gives these words.
        ("まちて", "待つ", "待って", "まって"),
        ("たべりたい", "食べる", "食べたい", "たべたい"),
        ("良いかった", "良い", "良かった", "よかった"),
    ],
)
def test_the_word_with_another_ending_is_right_and_told_apart(
    typed: str, word: str, written: str, read: str
) -> None:
    assert judged(typed, word, written, read) == SameWord(as_asked=False)


@pytest.mark.parametrize(
    ("typed", "word", "read"),
    [
        ("zenin", "全員", "ぜんいん"),
        ("こおひい", "コーヒー", "コーヒー"),
        ("こんにちわ", "今日は", "こんにちは"),
        # minna and honnya, each typed for the other kind of keyboard.
        ("みんあ", "皆", "みんな"),
        ("ほんにゃ", "本屋", "ほんや"),
    ],
)
def test_letters_and_ears_that_do_not_tell_kana_apart_are_not_held_against_it(
    typed: str, word: str, read: str
) -> None:
    assert judged(typed, word, word, read) == SameWord(as_asked=True)


@pytest.mark.parametrize(
    ("typed", "other", "starts"),
    [
        # In kana, in letters, and in another form than the page has it.
        ("割れた", 0, "わっ"),
        ("われた", 0, "わっ"),
        ("wareta", 0, "わっ"),
        ("割れる", 0, "わっ"),
        ("食べた", 1, "わ"),
        ("起きた", None, "わ"),
        # No word at all is no miss either.
        ("ぬぬぬ", None, "わ"),
        ("hello", None, "わ"),
        ("……", None, "わ"),
    ],
)
def test_another_word_is_told_by_the_page_that_warns_of_it_and_a_start_not_yet_typed(
    typed: str, other: int | None, starts: str
) -> None:
    assert judged(typed, "割る", "割った", "わった", "割れた", "食べた") == AnotherWord(
        other, starts
    )


@pytest.mark.parametrize(
    ("typed", "word", "written", "read"),
    [
        # Its stem alone is another word, as is what only sounds like the start of it.
        ("まち", "待つ", "待って", "まって"),
        ("し", "匹", "匹", "ひき"),
        ("ある", "開ける", "開けて", "あけて"),
        ("あたし", "開ける", "開けて", "あけて"),
        ("まず", "待つ", "待って", "まって"),
        ("もしかして", "もし", "もし", "もし"),
        ("じゅんび", "用意", "用意", "ようい"),
        ("わ", "歯", "歯", "は"),
    ],
)
def test_a_word_that_only_looks_like_it_is_another(
    typed: str, word: str, written: str, read: str
) -> None:
    assert isinstance(judged(typed, word, written, read), AnotherWord)


def test_the_whole_word_is_never_its_own_hint() -> None:
    assert judged("葉っぱ", "木", "木", "き") == AnotherWord(None, None)
    assert judged("よんい", "用意", "用意", "ようい") == AnotherWord(None, "よう")
    assert judged("つづ", "続き", "続き", "つづき") == AnotherWord(None, None)
    assert judged("こ", "コーヒー", "コーヒー", "コーヒー") == AnotherWord(None, "コー")


def page(word: str, reading: str, answer: str, form: str, why: str | None) -> tuple[WordPage, Gap]:
    gap = Gap(passage="p", start=0, end=1, answer=answer, others=[OtherWord(form=form, why=why)])
    whole = WordPage(
        id=word,
        word=word,
        reading=reading,
        accent=None,
        means="a meaning",
        hook="A line to remember it by.",
        passage="p",
        wrong_readings=["ちがう"],
        wrong_meanings=["something else"],
        mixed=[],
        gap=gap,
    )
    return whole, gap


def told(word: str, reading: str, answer: str, form: str, why: str | None) -> str | None:
    whole, gap = page(word, reading, answer, form, why)
    return untold(gap.others[0], whole, gap)


def test_what_is_said_of_a_wrong_word_never_names_the_right_one() -> None:
    why = "割れる is what the window does. What you do to it is 割る."
    assert told("割る", "わる", "割った", "割れた", why) == "割れる is what the window does."
    waking = "起きる is waking. You 起こします her."
    assert told("起こす", "おこす", "起こして", "起きて", waking) == "起きる is waking."
    assert told("用意", "ようい", "用意", "準備", "準備 takes longer than 用意.") is None
    assert told("用意", "ようい", "用意", "準備", None) is None
    # は is in too many sentences to say that one names 葉.
    assert told("葉", "は", "葉", "歯", "歯は in your mouth.") == "歯は in your mouth."


def test_only_words_right_at_the_first_of_their_tries_count() -> None:
    def typed(day: int, passed: bool, given: str | None) -> Event:
        return event(at(day, 9), Reviewed("w:1/cloze", passed, "typed", given))

    undone = typed(5, True, "よい")
    history = [
        typed(4, False, None),
        typed(1, True, "よい"),
        typed(3, False, "いい\nわるい"),
        typed(2, True, "いい\nよい"),
        # One try, and then "I don't know".
        typed(5, False, "いい"),
        undone,
        event(undone.at + timedelta(minutes=1), Retracted(undone.id)),
        # Typed in another app, and an answer to another question.
        event(at(6, 9), Reviewed("w:1/cloze", True, "import")),
        event(at(6, 9), Reviewed("w:1/gap", True, "choice", "よい")),
    ]
    assert typed_at_first_try(history) == [True, False, False, False, False]
