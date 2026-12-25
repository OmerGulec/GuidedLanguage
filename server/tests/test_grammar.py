import pytest

from langs.ja.analyser import Analyser
from langs.ja.grammar import Found, Grammar, parse_rule
from pipeline.grammar import check


@pytest.fixture(scope="module")
def analyser() -> Analyser:
    return Analyser()


def found(analyser: Analyser, sentence: str, *rules: tuple[str, str]) -> dict[str, Found]:
    grammar = Grammar([parse_rule(pattern, uses) for pattern, uses in rules])
    return {sentence[f.start : f.end]: f for f in grammar.find(analyser.tokens(sentence))}


def test_the_rules_name_only_uses_and_their_checks_hold() -> None:
    assert check() == []


def test_the_longest_rule_takes_its_tokens(analyser: Analyser) -> None:
    te, teiru = ("て:接続助詞", "te.and"), ("て:接続助詞 いる:動詞", "teiru.ongoing")
    forms = found(analyser, "本を読んでいる。", te, teiru)
    assert {text: f.uses for text, f in forms.items()} == {"でいる": ("teiru.ongoing",)}


def test_a_condition_leaves_its_token_to_other_rules(analyser: Analyser) -> None:
    potential, koto = ("[*:可能]", "potential"), ("(*:動詞:連体形) こと:名詞", "koto")
    forms = found(analyser, "読めることは大切だ。", koto, potential)
    assert forms["読める"].uses == ("potential",)
    assert forms["こと"].uses == ("koto",)


def test_bracketed_tokens_belong_to_the_form_and_stay_words(analyser: Analyser) -> None:
    form = found(
        analyser, "お待ちになる。", ("お:接頭辞 [*:動詞:連用形] に:格助詞 なる:動詞", "o-ni-naru")
    )
    tokens = analyser.tokens("お待ちになる。")
    assert [tokens[i].surface for i in form["お待ちになる"].tokens] == ["お", "待ち", "に", "なる"]
    assert [tokens[i].surface for i in form["お待ちになる"].words] == ["待ち"]


def test_a_rule_without_uses_keeps_shorter_rules_off_and_specific_rules_win_ties(
    analyser: Analyser,
) -> None:
    da, attributive = ("だ:助動詞", "da"), ("だ:助動詞:連体形", "")
    forms = found(analyser, "静かな部屋だ。", da, attributive)
    assert forms["な"].uses == ()
    assert forms["だ"].uses == ("da",)


def test_a_lemma_alone_tells_apart_words_that_read_the_same(analyser: Analyser) -> None:
    about = ("に:格助詞 =つく:動詞 て:接続助詞", "ni-tsuite")
    assert "について" in found(analyser, "日本について話す。", about)
    assert found(analyser, "駅に着いて電話した。", about) == {}


def test_a_rule_must_take_a_token() -> None:
    with pytest.raises(ValueError, match="no test is part of the form"):
        parse_rule("(*:動詞) (こと:名詞)", "koto")


def test_conditions_before_a_gap_hold_anywhere_earlier_in_the_sentence(analyser: Analyser) -> None:
    moment = ("(*:動詞:連体形) ところ:名詞", "tokoro.about-to")
    place = ("(ここ:代名詞) (は:助詞) … (*:動詞:連体形) ところ:名詞", "")
    here = found(analyser, "ここは私の寝るところです。", moment, place)
    earlier_sentence = found(analyser, "ここは広い。寝るところです。", moment, place)
    assert here["ところ"].uses == ()
    assert earlier_sentence["ところ"].uses == ("tokoro.about-to",)


def test_conditions_after_a_gap_hold_anywhere_later_in_the_sentence(analyser: Analyser) -> None:
    either = ("と:接続助詞", "to-conditional.whenever to-conditional.discovery")
    past = ("と:接続助詞 … (た:助動詞:終止形) (*:句点)", "to-conditional.discovery")
    then = found(analyser, "開けると、猫がいた。", either, past)
    next_sentence = found(analyser, "開けると寒い。猫がいた。", either, past)
    assert then["と"].uses == ("to-conditional.discovery",)
    assert next_sentence["と"].uses == ("to-conditional.whenever", "to-conditional.discovery")


def test_a_form_comes_before_a_word_a_longer_rule_only_marks(analyser: Analyser) -> None:
    toki = ("(*:連体形) とき:名詞", "toki")
    described = ("(が:格助詞) (*:形容詞:連体形) [*:普通名詞]", "relative.role")
    forms = found(analyser, "天気がいい時に行く。", described, toki)
    assert forms["時"].uses == ("toki",)


def test_only_conditions_may_stand_across_a_gap() -> None:
    with pytest.raises(ValueError, match="only conditions"):
        parse_rule("まるで:副詞 … よう:形状詞", "you.like")


def test_a_tag_may_give_alternatives(analyser: Analyser) -> None:
    too_much = ("(*:形状詞|接尾辞) すぎる:動詞", "sugiru")
    assert "すぎる" in found(analyser, "静かすぎる。", too_much)
    assert "すぎる" in found(analyser, "抽象的すぎる。", too_much)
    assert found(analyser, "食べすぎる。", too_much) == {}
