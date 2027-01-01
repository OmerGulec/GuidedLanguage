"""Adding a word the library may lack (docs/today.md): found in a sentence of the learner's own,
told of, met, asked and taken back."""

import json
import sqlite3
from collections.abc import Mapping
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from api.added_words import without_a_page
from api.app import create_app
from api.dictionary import Added, Found, Item, WordItem
from api.library import load_library
from api.settings import LearnerSettings
from api.study import CardStep, Mark, MeetingStep, PageStep
from api.study import told as met_as_told
from api.today import DayList, Miss, OpenCard, Today
from api.typed import ReadSo
from core.events import NOT_TOLD, Chosen
from core.settings import Settings
from core.state import Choice, derive
from store.database import open_database
from store.events import history
from tests.packs import FIXTURE
from tests.server import NOW, OWNER, owner_database
from tests.test_study import answer, next_step

BARRIER, RUINS, MARKET, UNIT = "w:2020220", "w:1472050", "w:1307470", "w:1417310"
ANO, ARE, DONO, KONNICHIWA = "w:1000420", "w:1000580", "w:1920240", "w:1289400"
IE, KA = "w:1191730", "w:2220280"
SENTENCE = "ガンダルの奥に、古い結界がある。"
MEANINGS = [["boundaries for religious practices"], ["fence"], ["barrier", "mystical barrier"]]
GAME = "The game I'm playing"
OWNERS_ACCOUNT = 1
# Words of the dictionary that no sentence of the library has; 市場 is two, each with its reading.
WORDS = [
    (BARRIER, "結界", "けっかい", MEANINGS),
    (RUINS, "廃墟", "はいきょ", [["ruins", "remains"]]),
    (MARKET, "市場", "いちば", [["market", "marketplace"]]),
    ("w:9999991", "市場", "しじょう", [["market (of trade)"]]),
    (UNIT, "単位", "たんい", [["unit"]]),
]


@pytest.fixture(scope="module")
def pack(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("pack") / "pack.sqlite"
    path.write_bytes(FIXTURE.read_bytes())
    with closing(sqlite3.connect(path)) as db, db:
        for id, spelling, reading, senses in WORDS:
            db.execute("DELETE FROM words WHERE id = ?", (id,))
            db.execute("DELETE FROM senses WHERE word = ?", (id,))
            db.execute(
                "INSERT INTO words (id, spellings, readings, glosses, common, role)"
                " VALUES (?, ?, ?, ?, 1, 'thing')",
                (id, json.dumps([spelling]), json.dumps([reading]), json.dumps(senses[0])),
            )
            db.execute("INSERT INTO senses (word, glosses) VALUES (?, ?)", (id, json.dumps(senses)))
    return path


class Learner:
    """One account, asked on the day it adds words and on the days after."""

    def __init__(self, users: Path, pack: Path) -> None:
        self.users = users
        self._pack = pack
        self._sent = 0
        self.on(0)

    def on(self, day: int) -> None:
        self.now = NOW + timedelta(days=day)
        moment = self.now
        app = create_app(self.users, self._pack, clock=lambda: moment, questions=None)
        self.client = TestClient(app)
        self.client.post("/api/session", json=OWNER)

    def say(self, payload: Mapping[str, object]) -> None:
        self._sent += 1
        when: datetime = self.now - timedelta(minutes=30) + timedelta(seconds=self._sent)
        event = {"id": f"said-{self._sent}", "at": when.isoformat(), "payload": payload}
        assert self.client.post("/api/events", json=[event]).json() == {"added": 1, "refused": []}

    def choose(self, item: str, **told: object) -> None:
        self.say({"kind": "chosen", "item": item} | told)

    def item(self, id: str) -> WordItem:
        found = TypeAdapter[object](Item).validate_python(
            self.client.get(f"/api/dictionary/items/{id}").json()
        )
        assert isinstance(found, WordItem)
        return found

    def added(self, id: str) -> Added:
        added = self.item(id).added
        assert added is not None
        return added

    def search(self, typed: str) -> Found:
        answered = self.client.get("/api/dictionary/search", params={"typed": typed})
        return Found.model_validate(answered.json())

    def today(self) -> Today:
        return Today.model_validate(self.client.get("/api/today").json())

    def cards(self, show: str) -> dict[str, list[OpenCard]]:
        found = self.client.get("/api/today/list", params={"show": show}).json()
        groups = DayList.model_validate(found).groups
        return {g.name: [c for c in g.cards if isinstance(c, OpenCard)] for g in groups}

    def reads(self, typed: str, word: str = BARRIER, spelling: str = "結界") -> str:
        return self.judged(typed, word, spelling).read

    def judged(self, typed: str, word: str, spelling: str) -> ReadSo:
        sent = {"word": word, "spelling": spelling, "typed": typed}
        return ReadSo.model_validate(self.client.post("/api/study/reading", json=sent).json())

    def meet_new(self) -> CardStep:
        """The pages of the day's New, to its first question."""
        while not isinstance(step := next_step(self.client, "new"), CardStep):
            assert isinstance(step, MeetingStep | PageStep)
            self.say(answer(step))
        return step


@pytest.fixture
def learner(tmp_path: Path, pack: Path) -> Learner:
    return Learner(owner_database(tmp_path), pack)


def test_a_pasted_sentence_is_taken_apart_into_words_as_it_spells_them(learner: Learner) -> None:
    found = learner.search(SENTENCE)
    there = {word.row.id: word.spelling for word in found.sentence}
    assert there[BARRIER] == "結界"
    assert [word.spelling for word in found.sentence if word.row.means.startswith("old")] == [
        "古い"
    ]
    assert found.sentence[-1].spelling is None
    # A name is one, and the test library has no 奥.
    assert found.lacking == ["ガンダル", "奥"]
    assert (found.whole, found.made_of, found.within) == ([], [], [])

    # One word, in whatever form, or half of one, is looked up as before.
    for typed in ("結界", "古かった", "結", "がくせ", "じてんし"):
        assert learner.search(typed).sentence == []
    # Of what comes apart whole, that is told, and where each word was found.
    found = learner.search("古い廃墟")
    assert [row.id for row in found.made_of][1] == RUINS
    assert [word.row.id for word in found.sentence][1] == RUINS


@pytest.mark.parametrize("typed", ["結界だ", "結界か。", "古かった。", "古いね"])
def test_a_line_of_one_word_is_a_sentence(typed: str, learner: Learner) -> None:
    (word,) = learner.search(typed).sentence
    assert word.spelling == ("結界" if typed.startswith("結") else "古い")


@pytest.mark.parametrize("typed", ["古かった", "古くて", "結界の", "静かな"])
def test_a_form_of_one_word_is_none(typed: str, learner: Learner) -> None:
    found = learner.search(typed)
    assert found.made_of and found.sentence == []


@pytest.mark.parametrize("typed", ["『結界』", "（結界）", "結界…", "結界。", "けっかいk"])
def test_marks_around_a_word_and_a_letter_not_finished_change_nothing(
    typed: str, learner: Learner
) -> None:
    found = learner.search(typed)
    assert [row.id for row in found.whole] == [BARRIER]
    assert found.sentence == []


@pytest.mark.parametrize(
    ("typed", "within"), [("たべm", "食べ物"), ("お父", "お父さん"), ("友d", "友達")]
)
def test_a_word_half_typed_is_no_sentence(typed: str, within: str, learner: Learner) -> None:
    found = learner.search(typed)
    assert within in [row.written for row in found.within]
    assert found.lacking == []


def test_a_sentence_has_only_the_words_it_means(learner: Learner) -> None:
    def words(typed: str) -> list[str]:
        return [word.spelling or word.row.written for word in learner.search(typed).sentence]

    assert words("今日は、暑い。")[0] == "今日"
    assert words("本の名前は、何？")[:2] == ["本", "名前"]
    assert words("彼の名前は、何？")[:2] == ["彼", "名前"]
    assert "富む" not in words("トムは、学生だ。")
    # Both words written so, for the learner to say which.
    markets = [word.row.id for word in learner.search("市場だ、古い。").sentence][:2]
    assert sorted(markets) == sorted([MARKET, "w:9999991"])


def test_words_are_written_as_the_sentence_has_them_with_how_each_is_read(
    learner: Learner,
) -> None:
    def there(typed: str) -> dict[str, tuple[str | None, str | None]]:
        rows = [word.row for word in learner.search(typed).sentence]
        return {row.id: (row.written, row.reading) for row in rows}

    # One is listed in kana, and only how each is read tells the two apart.
    hard = there("辛いのは、昨日だけ。")
    assert (hard["w:1365860"], hard["w:2096480"]) == (("辛い", "つらい"), ("辛い", "づらい"))
    # Listed as 言う.
    assert there("と云うのは、昨日だけ。")["w:1587040"] == ("云う", "いう")


def test_a_form_of_one_word_keeps_its_grammar(learner: Learner) -> None:
    found = learner.search("勉強した")
    assert [row.kind for row in found.made_of] == ["word", "word", "grammar"]


def test_a_word_no_sentence_of_ours_has_is_met_the_next_day_with_the_learners_own(
    learner: Learner,
) -> None:
    before = learner.item(BARRIER)
    assert (before.unmet, before.added, before.examples) == ("learnable", None, [])
    assert before.meanings == ["; ".join(meaning) for meaning in MEANINGS]
    learner.choose(BARRIER, spelling="結界", sentence=SENTENCE, source=GAME)

    after = learner.item(BARRIER)
    assert after.unmet == "chosen" and after.item.undecided
    added = learner.added(BARRIER)
    assert (added.comes, added.sentence, added.source) == ("tomorrow", SENTENCE, GAME)
    assert (learner.today().added, learner.today().waiting) == (1, 1)

    learner.on(1)
    met = next_step(learner.client, "new")
    assert isinstance(met, MeetingStep) and met.item.id == BARRIER and met.added
    assert (met.spelling, met.passage, met.chosen_in) == ("結界", None, None)
    start = SENTENCE.index("結界")
    assert met.met is not None and met.met.marks == [Mark(start=start, end=start + 2)]
    assert learner.added(BARRIER).comes == "today"
    assert learner.cards("new")["coming"][0].added


def test_it_is_taught_with_every_meaning_until_the_learner_picks_one(learner: Learner) -> None:
    learner.choose(BARRIER, spelling="結界")
    undecided = learner.item(BARRIER)
    assert [undecided.item.meaning, *undecided.item.senses] == MEANINGS
    assert undecided.row.means == "boundaries for religious practices; fence; barrier"

    learner.choose(BARRIER, spelling="結界", meaning="; ".join(MEANINGS[2]))
    picked = learner.item(BARRIER)
    assert (picked.item.meaning, picked.item.senses) == (MEANINGS[2], MEANINGS[:2])
    assert not picked.item.undecided and picked.row.means == "barrier; mystical barrier"
    # One meaning is nothing to choose from, and one the dictionary has put otherwise is none.
    learner.choose(RUINS)
    assert learner.item(RUINS).meanings == [] and not learner.item(RUINS).item.undecided
    learner.choose(BARRIER, spelling="結界", meaning="a barrier")
    assert learner.item(BARRIER).item.undecided


def test_its_reading_is_typed_and_what_is_no_reading_or_another_words_is_told_apart(
    learner: Learner,
) -> None:
    learner.choose(BARRIER, spelling="結界")
    learner.on(1)
    asked = learner.meet_new()
    assert (asked.item.id, asked.types, asked.picks) == (BARRIER, "reading", [])
    assert [learner.reads(typed) for typed in ("けっかい", "kekkai", "ケッカイ")] == ["right"] * 3
    assert [learner.reads(typed) for typed in ("けつかい", "けっか")] == ["wrong"] * 2
    assert [learner.reads(typed) for typed in ("けxっかい", "結界", "。", "ー")] == [
        "unreadable"
    ] * 4
    assert learner.reads("しじょう", MARKET, "市場") == "another"
    assert learner.reads("しば", MARKET, "市場") == "wrong"

    said = {"kind": "reviewed", "card": asked.card, "passed": False, "method": "typed"}
    learner.say(said | {"answer": "けxっかい\nけつかい"})
    (missed,) = learner.cards("missed")["new"]
    assert missed.miss == Miss(how="typed", picked=["けつかい"], apart=[])


@pytest.mark.parametrize(
    ("word", "spelling", "own", "typed", "usual", "no_reading_of_it"),
    [
        (ANO, "彼の", "あの", "かれの", "かれの", "かの"),
        (ARE, "彼", "あれ", "かれ", "かれ", "かの"),
        (DONO, "何の", "どの", "なんの", "なんの", "いくの"),
        (KONNICHIWA, "今日は", "こんにちは", "きょうは", "きょうは", "きょう"),
        # As it sounds, which is how the question asks for it.
        (KONNICHIWA, "今日は", "こんにちは", "きょうわ", "きょうは", "きょう"),
    ],
)
def test_a_word_hardly_written_so_is_no_miss_to_who_reads_the_spelling_as_everybody_does(
    word: str,
    spelling: str,
    own: str,
    typed: str,
    usual: str,
    no_reading_of_it: str,
    learner: Learner,
) -> None:
    assert learner.reads(own, word, spelling) == "right"
    assert learner.judged(typed, word, spelling) == ReadSo(read="usual", usual=usual)
    assert learner.reads(no_reading_of_it, word, spelling) == "wrong"


def test_a_spelling_people_do_write_a_word_in_gets_one_more_try(learner: Learner) -> None:
    # 家 is いえ and seldom か, yet か is written 家 wherever it stands.
    assert learner.reads("いえ", KA, "家") == "another"
    assert learner.reads("か", IE, "家") == "another"


def test_a_word_read_as_everybody_reads_its_spelling_was_missed_by_its_meaning(
    learner: Learner,
) -> None:
    learner.choose(ANO, spelling="彼の")
    learner.on(1)
    asked = learner.meet_new()
    assert (asked.item.id, asked.spelling, asked.types) == (ANO, "彼の", "reading")
    said = {"kind": "reviewed", "card": asked.card, "passed": False, "method": "typed"}
    learner.say(said | {"answer": "かれの"})
    (missed,) = learner.cards("missed")["new"]
    assert missed.miss is None


def test_n_before_a_vowel_is_right_as_either_keyboard_types_it_and_nearly_so_without_care(
    learner: Learner,
) -> None:
    assert [learner.reads(typed, UNIT, "単位") for typed in ("たんい", "たんに")] == ["right"] * 2
    assert learner.reads("たに", UNIT, "単位") == "nearly"
    assert learner.reads("たい", UNIT, "単位") == "wrong"


def test_a_word_not_known_at_all_is_said_so(learner: Learner) -> None:
    learner.choose(BARRIER, spelling="結界")
    learner.on(1)
    said = {"kind": "reviewed", "card": learner.meet_new().card, "passed": False}
    learner.say(said | {"method": "typed", "answer": None})
    (missed,) = learner.cards("missed")["new"]
    assert missed.miss == Miss(how="unknown", picked=[], apart=[])


def test_a_word_chosen_from_a_line_of_ours_is_listed_with_it(learner: Learner) -> None:
    row = learner.search("友達").whole[0]
    line = learner.item(row.id).examples[0].passage
    learner.choose(row.id, passage=line.id, spelling="友達")
    (listed,) = learner.cards("added")["coming"]
    assert listed.met is not None and listed.met.sentence == line.text
    added = learner.added(row.id)
    assert added.met == listed.met and (added.sentence, added.passage) == (None, line.id)


@pytest.mark.parametrize(
    ("sentence", "written", "marked"),
    [
        ("意見を見た。", "見る", (3, "見")),
        ("大人は人だ。", "人", (3, "人")),
        ("よく食べた。", "食べる", (2, "食べ")),
        ("とても辛い過去だ。", "辛い", (3, "辛い")),
        ("お前の結界魔法だ。", "結界", (3, "結界")),
        ("結んだ結界魔法だ。", "結界", (3, "結界")),
    ],
)
def test_the_word_is_marked_and_no_other_with_a_kanji_of_it(
    sentence: str, written: str, marked: tuple[int, str]
) -> None:
    found = met_as_told(written, Choice(NOW.date(), None, written, sentence, None, None))
    assert found is not None
    assert [(mark.start, sentence[mark.start : mark.end]) for mark in found.marks] == [marked]


def test_a_long_sentence_is_kept_whole(learner: Learner) -> None:
    sentence = "古い結界がある。" * 25
    assert len(sentence) == 200
    learner.choose(BARRIER, spelling="結界", sentence=sentence)
    assert learner.added(BARRIER).sentence == sentence
    assert learner.search(sentence).sentence


def test_a_word_read_right_whose_meaning_was_not_known_is_not_said_to_be_read_wrong(
    learner: Learner,
) -> None:
    learner.choose(BARRIER, spelling="結界")
    learner.on(1)
    said = {"kind": "reviewed", "card": learner.meet_new().card, "passed": False}
    learner.say(said | {"method": "typed", "answer": "けっかい"})
    (missed,) = learner.cards("missed")["new"]
    assert missed.miss is None


def test_a_word_added_in_kana_is_asked_its_meaning_alone(learner: Learner) -> None:
    learner.choose(BARRIER, spelling=None)
    learner.on(1)
    asked = learner.meet_new()
    assert (asked.item.id, asked.spelling, asked.types) == (BARRIER, "けっかい", None)


def test_a_word_can_be_taken_back_until_its_first_question_is_answered(learner: Learner) -> None:
    usual = learner.today().new
    learner.choose(BARRIER, spelling="結界")
    learner.on(1)
    met = next_step(learner.client, "new")
    assert isinstance(met, MeetingStep)
    learner.say(answer(met))
    assert learner.added(BARRIER).comes == "today"
    learner.say({"kind": "unchosen", "item": BARRIER})
    assert learner.item(BARRIER).added is None and learner.item(BARRIER).unmet == "learnable"
    assert (learner.today().added, learner.today().new) == (0, usual)
    assert BARRIER not in {card.item for card in learner.cards("new")["coming"]}

    learner.choose(RUINS, spelling="廃墟", sentence="廃墟だ。", source=GAME)
    learner.on(2)
    learner.say(answer(learner.meet_new()))
    learner.say({"kind": "unchosen", "item": RUINS})
    assert learner.added(RUINS).comes is None
    # The list of words added lasts, with where each was met.
    today = learner.today()
    (listed,) = learner.cards("added")["done"]
    assert (today.added, today.waiting, listed.item) == (1, 0, RUINS)
    assert listed.met is not None
    assert (listed.met.sentence, listed.met.source) == ("廃墟だ。", GAME)


def test_how_many_come_a_day_is_the_learners_to_say(learner: Learner) -> None:
    assert learner.client.put("/api/settings", json={"chosen_per_day": 1}).status_code == 200
    for word in (RUINS, MARKET):
        learner.choose(word)
    assert (learner.added(RUINS).comes, learner.added(MARKET).comes) == ("tomorrow", "later")
    waiting = learner.cards("added")["coming"]
    assert [card.item for card in waiting] == [RUINS, MARKET]
    assert learner.client.put("/api/settings", json={"chosen_per_day": 0}).status_code == 200
    assert learner.added(RUINS).comes == "paused"


def test_what_is_kept_from_before_reads_as_it_did(learner: Learner) -> None:
    """Choices and settings as they were stored before a word could be added from anywhere."""
    with closing(open_database(learner.users)) as db, db:
        db.execute(
            "INSERT INTO events (account, id, at, arrived, origin, version, kind, payload)"
            " VALUES (?, 'old', ?, ?, 'ours', 2, 'Chosen', ?)",
            (OWNERS_ACCOUNT, *[NOW.isoformat()] * 2, json.dumps({"item": BARRIER, "passage": "p"})),
        )
        (_, old), *_ = history(db, OWNERS_ACCOUNT)
    assert old.payload == Chosen(BARRIER, "p", spelling=NOT_TOLD)
    before = {"zone": "Europe/Istanbul", "new_budget": 7, "colour": "off"}
    assert LearnerSettings.model_validate(before).chosen_per_day == Settings().chosen_per_day


def test_words_without_a_page_are_listed_for_who_writes_them_with_no_word_of_the_learners(
    learner: Learner, pack: Path
) -> None:
    learner.choose(
        BARRIER, spelling="結界", sentence=SENTENCE, source=GAME, meaning="; ".join(MEANINGS[2])
    )
    learner.choose(RUINS, sentence="廃墟だ。")
    with closing(open_database(learner.users)) as db:
        events = [event for _, event in history(db, OWNERS_ACCOUNT)]
    lines = without_a_page(
        derive(events, Settings()).chosen.items(), load_library(pack, Settings())
    )
    assert lines == [
        f"{BARRIER}\t結界\tけっかい\tbarrier; mystical barrier",
        f"{RUINS}\t廃墟\tはいきょ\truins; remains",
    ]
