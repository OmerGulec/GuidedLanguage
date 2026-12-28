from pathlib import Path

import pytest

from api.prose import blocks
from api.ruby import Ruby
from langs.ja.analyser import Analyser, Lexicon, read_readings
from langs.ja.dictionary import Entry, read_jmdict
from langs.ja.grammar import Grammar, parse_rule, read_rules
from langs.ja.phrases import Phrase, phrase_rules
from langs.ja.ruby import japanese
from pipeline.build import (
    Library,
    grammar_occurrences,
    over_words,
    page_japanese,
    translations,
    words_outside,
)
from pipeline.lessons import read_lessons
from store.paths import GRAMMAR, GRAMMAR_RULES

FIXTURES = Path(__file__).parent / "fixtures"
READINGS = Path(__file__).parents[2] / "content" / "ja" / "readings.tsv"


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser()


@pytest.fixture(scope="module")
def lexicon() -> Lexicon:
    return Lexicon(read_jmdict(FIXTURES / "jmdict.xml"), read_readings(READINGS))


@pytest.fixture(scope="module")
def grammar() -> Grammar:
    return Grammar(read_rules(GRAMMAR_RULES))


def words(text: str, analyser: Analyser, lexicon: Lexicon, grammar: Grammar) -> list[str]:
    tokens = analyser.tokens(text)
    forms = [form for form in grammar.find(tokens) if form.uses]
    return [
        token.surface
        for token, _ in words_outside(forms, tokens, list(lexicon.words(tokens)), lexicon)
    ]


def test_words_a_form_is_made_of_are_left_to_it_and_words_it_frames_stay(
    analyser: Analyser, lexicon: Lexicon, grammar: Grammar
) -> None:
    assert words("分かることができる。", analyser, lexicon, grammar) == ["分かる"]
    assert words("分かっている。", analyser, lexicon, grammar) == ["分かっ"]
    assert words("お分かりになる。", analyser, lexicon, grammar) == ["分かり"]


def test_a_form_that_marks_part_of_a_word_covers_the_whole_word(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    text = "話す日本語。"
    tokens = analyser.tokens(text)
    marks = Grammar([parse_rule("(*:動詞:連体形) [*:名詞]", "relative.gap")])
    (form,) = [over_words(f, list(lexicon.words(tokens))) for f in marks.find(tokens)]
    assert text[form.start : form.end] == "日本語"


def test_a_form_splits_between_its_uses_by_measured_shares_or_evenly(
    analyser: Analyser, grammar: Grammar
) -> None:
    text = "猫が好き。"
    forms = [form for form in grammar.find(analyser.tokens(text)) if form.uses]

    def found(
        weights: dict[str, float], labels: dict[tuple[str, int], str] | None = None
    ) -> list[tuple[str, str, float]]:
        occurrences = grammar_occurrences("p", text, forms, weights, labels or {})
        return [(o.item, o.spelling, o.probability) for o in occurrences]

    assert found({}) == [("ga.subject", "が", 0.5), ("ga.object", "が", 0.5)]
    assert found({"ga.subject": 0.75, "ga.object": 0.25}) == [
        ("ga.subject", "が", 0.75),
        ("ga.object", "が", 0.25),
    ]
    assert found({}, {("p", 1): "ga.object"}) == [("ga.object", "が", 1.0)]
    assert found({}, {("p", 1): "wa.topic"}) == found({})
    assert found({}, {("q", 1): "ga.object"}) == found({})


def test_each_sentence_takes_its_oldest_translation() -> None:
    links = [(1, 30), (1, 20), (2, 40), (3, 50), (4, 60)]
    english = [(20, "older"), (30, "newer"), (40, "only"), (60, "not wanted")]

    assert translations(links, english, wanted={1, 2, 3}) == {1: "older", 2: "only"}


def test_every_run_of_japanese_a_page_serves_has_its_ruby_built() -> None:
    lessons = read_lessons(GRAMMAR).values()
    served: set[str] = set()

    def record(text: str) -> list[Ruby]:
        served.update(text[start:end] for start, end in japanese(text))
        return []

    for lesson in lessons:
        for text in (lesson.header.name, lesson.header.written, lesson.header.key):
            record(text or "")
        blocks(lesson.text, record)

    assert len(served) > 100
    assert served <= page_japanese(lessons)


def test_a_nickname_addressed_in_a_chat_is_a_name_not_its_words_and_grammar(
    analyser: Analyser, lexicon: Lexicon, grammar: Grammar
) -> None:
    text = "@くまのみ 車は持ってないです"
    nickname = (1, 5)

    def library() -> Library:
        return Library(analyser, lexicon, {}, grammar, {}, {}, {}, {})

    def counted(found: Library, pid: str) -> list[tuple[int, int]]:
        return [(o.start, o.end) for o in found.occurrences if o.passage == pid]

    among_strangers = library()
    plain = among_strangers.add("mpc", 1, text)
    among_friends = library()
    addressing = among_friends.add("mpc", 1, text, people=[nickname])

    assert any(start < nickname[1] for start, _ in counted(among_strangers, plain))
    assert all(start >= nickname[1] for start, _ in counted(among_friends, addressing))
    assert [(n.start, n.end, n.reading) for n in among_friends.names[addressing]] == [
        (1, 5, "くまのみ")
    ]


def test_a_set_phrase_is_one_word_however_it_is_inflected(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    feel = Entry(
        1, ("気がする",), ("きがする",), (("to feel",),), frozenset({"exp"}), False, "action"
    )
    rules = [
        *read_rules(GRAMMAR_RULES),
        *phrase_rules([Phrase("気がする", 1)], {1: feel}, analyser),
    ]
    library = Library(analyser, lexicon, {}, Grammar(rules), {}, {}, {}, {"w:1": feel})

    text = "行く気がしない。"
    pid = library.add("tatoeba", 1, text)
    found = {text[o.start : o.end]: o for o in library.occurrences}
    assert found["気がし"].item == "w:1"
    assert found["気がし"].spelling == "気がする"
    assert found["ない"].item == "nai"
    assert {"気", "が"}.isdisjoint(found), f"the parts of the phrase still count in {pid}"


def test_a_phrase_that_needs_a_mark_after_it_is_its_parts_without_one(
    analyser: Analyser, lexicon: Lexicon
) -> None:
    besides = Entry(
        1, ("其れに",), ("それに",), (("besides",),), frozenset({"conj"}), True, "other", kana=True
    )
    phrase = Phrase("それに", 1, frozenset("、…"))
    library = Library(
        analyser,
        lexicon,
        {},
        Grammar([*read_rules(GRAMMAR_RULES), *phrase_rules([phrase], {1: besides}, analyser)]),
        {},
        {},
        {},
        {"w:1": besides},
    )

    def items(text: str) -> set[str]:
        pid = library.add("tatoeba", 1, text)
        return {o.item for o in library.occurrences if o.passage == pid and o.start == 0}

    assert items("それに、もう遅い。") == {"w:1"}
    assert "w:1" not in items("それに触るな。")


def test_a_phrase_must_be_its_entrys(analyser: Analyser) -> None:
    with pytest.raises(ValueError, match="is not its entry's"):
        phrase_rules([Phrase("気がする", 1)], {}, analyser)
