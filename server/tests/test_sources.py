import json
from pathlib import Path

from core.pack import Source
from pipeline.manga import read_manga
from pipeline.novels import NARRATOR, characters, read_novels
from pipeline.scripts import Script, Utterance, named
from pipeline.stories import keep, listed, paragraphs, read_stories, sentences
from pipeline.workplace import read_workplace

SOURCE = Source("s", "S", "CC BY 4.0", "full", "https://example.org/{page}")


def scene(path: Path, *lines: tuple[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"index": n, "speaker": who, "utterance": text} for n, (who, text) in enumerate(lines)]
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows), encoding="utf-8-sig"
    )


def story_page(number: int, body: str) -> str:
    return (
        f"<script>WIKIREQUEST.info.pageId = {number};</script>"
        '<div id="page-content"><div class="page-rate-widget-box">評価: +10</div>'
        f'{body}</div><div class="page-tags">怖い</div>'
    )


def test_a_text_is_linked_by_its_own_name_and_a_passage_alone_to_its_source() -> None:
    assert SOURCE.address(3, "s-some-story") == "https://example.org/some-story"
    assert SOURCE.address(3) == "https://example.org/"


def test_workplace_talk_written_in_english_first_stays_out(tmp_path: Path) -> None:
    line = {"ja_speaker": "森さん", "ja_sentence": "はい。", "en_sentence": "Yes."}
    talks = [
        {"id": n, "tag": "meeting", "title": "t", "original_language": of, "conversation": [line]}
        for n, of in (("1", "en"), ("2", "ja"))
    ]
    for part, found in (("train", talks), ("dev", []), ("test", [])):
        (tmp_path / f"{part}.json").write_text(json.dumps(found), encoding="utf-8")

    (script,) = read_workplace(tmp_path)

    assert (script.name, script.utterances) == ("bsd-2", (Utterance("森", "はい。"),))
    assert script.english == ("Yes.",)


def test_a_balloon_without_words_takes_its_english_with_it(tmp_path: Path) -> None:
    text = [
        {"text_ja": "だか\nらっ", "text_en": "I'm\ntelling you!"},
        {"text_ja": "", "text_en": "Boom"},
        {"text_ja": "はい", "text_en": "Yes"},
    ]
    books = [{"book_title": "b", "pages": [{"text": text}]}]
    (tmp_path / "annotation.json").write_text(json.dumps(books), encoding="utf-8")

    (script,) = read_manga(tmp_path)

    assert [u.text for u in script.utterances] == ["だからっ", "はい"]
    assert script.english == ("I'm telling you!", "Yes")


def test_scenes_with_sexual_content_stay_out_marked_or_not(tmp_path: Path) -> None:
    game = tmp_path / "09_Sekai"
    talk = [("ルナ", f"{n}番目の部屋へ行きます") for n in range(10)]
    scene(game / "0100_converted.jsonl", (NARRATOR, "朝だ。"), *talk)
    scene(game / "0101h_converted.jsonl", *talk)
    scene(game / "0102H_converted.jsonl", *talk)
    scene(game / "0103_converted.jsonl", *talk, ("ルナ", "乳首"))

    (script,) = read_novels(tmp_path)

    assert script.name == "vn-09-0100"
    assert script.utterances[:2] == (Utterance("", "朝だ。"), Utterance(*talk[0]))
    assert list(read_novels(tmp_path, {"vn-09-0100"})) == [script]


def test_a_scene_told_again_in_a_later_game_is_read_once(tmp_path: Path) -> None:
    talk = [("空", f"{n}番目の部屋へ行きます") for n in range(12)]
    scene(tmp_path / "01_First" / "A1_converted.jsonl", *talk)
    scene(
        tmp_path / "02_Second" / "A1_converted.jsonl", *talk[:10], ("空", "それからどこへ行くの？")
    )
    scene(
        tmp_path / "02_Second" / "A2_converted.jsonl",
        *[("空", f"{n}人で海を見に行こう") for n in range(10)],
    )

    assert [s.name for s in read_novels(tmp_path)] == ["vn-01-A1", "vn-02-A2"]
    assert [s.name for s in read_novels(tmp_path, {"vn-02-A1"})] == ["vn-02-A1"]


def test_a_character_is_who_speaks_often_in_a_game(tmp_path: Path) -> None:
    scene(tmp_path / "1_converted.jsonl", ("店員", "はい"), *[("ルナ", "はい")] * 100)
    assert characters(tmp_path) == {"ルナ"}


def test_a_character_named_in_katakana_is_a_name_only_as_a_whole_run() -> None:
    script = Script("s-1", SOURCE, 1, (), None, "", frozenset({"ルナ", "空"}), fiction=True)
    assert named(script, "ルナさまとルナティックな空") == [(0, 2)]


def test_a_sentence_ends_outside_its_quotation_marks() -> None:
    said = "「寒い。もう帰る！」と言った。本当に！？ そうか"
    assert list(sentences(said)) == ["「寒い。もう帰る！」と言った。", "本当に！？", "そうか"]


def test_a_page_gives_its_story_without_what_stands_around_it() -> None:
    body = (
        "<p>一行目<br />二<ruby>行<span class='rt'>ぎょう</span></ruby>目"
        "<sup class='footnoteref'><a>1</a></sup></p><p>* * *</p>"
        "<div class='footnotes-footer'>1. 脚注</div>"
    )
    assert paragraphs(story_page(1, body)) == ["一行目", "二行目"]


def test_stories_are_listed_with_their_authors() -> None:
    page = (
        '<th colspan="2"><a>K</a></th><td><a href="/one">一</a></td>'
        '<th colspan="2">M</th><td><a href="/two">二</a></td><td><a href="/one">一</a></td>'
    )
    assert listed(page) == {"one": ("一", "K"), "two": ("二", "M")}


def test_a_story_kept_does_not_change_with_its_page(tmp_path: Path) -> None:
    pages, kept = tmp_path / "pages", tmp_path / "kept"
    pages.mkdir()
    (pages / "foundation-tales-jp.html").write_text(
        '<th colspan="2">K</th><td><a href="/one">一</a></td><td><a href="/two">二</a></td>',
        encoding="utf-8",
    )
    (pages / "one.html").write_text(story_page(7, "雨だ。" * 10), encoding="utf-8")
    # Too short to be a story.
    (pages / "two.html").write_text(story_page(8, "雨だ。"), encoding="utf-8")

    (before,) = read_stories(pages, kept)
    keep("scp-one", pages, kept)
    (pages / "one.html").write_text(story_page(7, "雪だ。" * 12), encoding="utf-8")

    assert (before.name, before.number, len(before.utterances)) == ("scp-one", 7, 10)
    assert list(read_stories(pages, kept)) == [before]
    assert list(read_stories(pages, kept, {"scp-two"})) == []
