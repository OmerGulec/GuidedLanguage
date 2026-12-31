from pathlib import Path

from core.candidates import ranking
from core.pack import Word
from core.settings import Settings
from core.state import derive
from integrations.wordlist import SHOWN, next_words, read_word_list
from langs.ja.wordlist import match
from store.pack import read_eligible, read_pack, read_words
from tests.packs import FIXTURE

WAKARU = Word("w:1", ("分かる",), ("わかる",), ("to understand",), common=True, role="action")
KAKERU_HANG = Word(
    "w:2", ("掛ける", "懸ける"), ("かける",), ("to hang",), common=True, role="action"
)
KAKERU_LACK = Word("w:3", ("欠ける",), ("かける",), ("to be lacking",), common=True, role="action")
COFFEE = Word("w:4", (), ("コーヒー",), ("coffee",), common=True, role="thing")
EASY = Word("w:5", ("易々",), ("いい",), ("easily",), common=False, role="describing")
GOOD = Word("w:6", ("良い",), ("いい",), ("good",), common=True, role="describing")
BODY = Word("w:7", ("体",), ("たい",), ("body",), common=True, role="thing")
TIE = Word("w:8", (), ("タイ",), ("tie",), common=True, role="thing")
STUDY = Word("w:9", ("勉強",), ("べんきょう",), ("study",), common=True, role="thing")
SNAKE = Word("w:10", ("蛇",), ("へび", "じゃ"), ("snake",), common=True, role="thing")
WELL = Word("w:11", (), ("じゃあ", "じゃ"), ("well then",), common=True, role="other")
EVIL = Word("w:12", ("邪",), ("じゃ",), ("evil",), common=True, role="describing")
WORDS = [WAKARU, KAKERU_HANG, KAKERU_LACK, COFFEE, EASY, GOOD, BODY, TIE, STUDY, SNAKE, WELL, EVIL]
FREQUENCY = {"w:1": 30, "w:2": 10, "w:3": 50, "w:4": 5, "w:7": 80, "w:8": 1, "w:10": 40, "w:11": 20}


def test_spellings_and_kana_find_their_word() -> None:
    found = match([("分かる", None), ("わかる", None), ("コーヒー", None)], WORDS, FREQUENCY)
    assert found.known == {"分かる": "w:1", "わかる": "w:1", "コーヒー": "w:4"}


def test_a_reading_settles_a_spelling_and_a_wrong_reading_matches_nothing() -> None:
    found = match([("欠ける", "かける"), ("分かる", "わかった")], WORDS, FREQUENCY)
    assert found.known == {"欠ける (かける)": "w:3"}
    assert found.missing == ["分かる (わかった)"]


def test_kana_shared_by_several_words_is_guessed_most_common_first() -> None:
    found = match([("かける", None), ("猫", None)], WORDS, FREQUENCY)
    assert found.guessed == {"かける": ("w:3", "w:2")}
    assert found.missing == ["猫"]


def test_readings_may_follow_a_tab_or_a_slash(tmp_path: Path) -> None:
    words = tmp_path / "words.txt"
    words.write_text("会う/あう\nアパート\n欠ける\tかける\n", encoding="utf-8")
    assert read_word_list(words) == [("会う", "あう"), ("アパート", None), ("欠ける", "かける")]


def test_a_common_word_beats_a_rare_one_even_if_stray_links_made_the_rare_one_frequent() -> None:
    frequency = {**FREQUENCY, "w:5": 3}
    assert match([("いい", None)], WORDS, frequency).guessed == {"いい": ("w:6", "w:5")}


def test_katakana_finds_the_katakana_word_not_a_more_frequent_homophone() -> None:
    assert match([("タイ", None)], WORDS, FREQUENCY).known == {"タイ": "w:8"}


def test_a_suru_verb_falls_back_to_its_noun() -> None:
    found = match([("勉強する", "べんきょうする")], WORDS, FREQUENCY)
    assert found.known == {"勉強する (べんきょうする)": "w:9"}


def test_the_word_whose_main_form_was_written_beats_one_where_it_is_a_minor_reading() -> None:
    assert match([("じゃ", None)], WORDS, FREQUENCY).guessed == {"じゃ": ("w:11", "w:12", "w:10")}


def test_the_next_words_are_words_though_a_new_learner_is_offered_grammar_first() -> None:
    settings = Settings()
    pack_ranking = ranking(read_pack(FIXTURE), settings, read_eligible(FIXTURE))
    words = {w.id for w in read_words(FIXTURE)}

    shown = next_words(derive([], settings), pack_ranking)

    assert len(shown) == SHOWN
    assert set(shown) <= words
