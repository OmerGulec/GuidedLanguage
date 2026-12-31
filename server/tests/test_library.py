from dataclasses import replace

from api.entries import index
from api.library import Viewer, authored, grammar_view, load_library, passage_view
from api.ruby import Printed
from api.word_pages import NO_WORD_PAGES, read_word_pages
from core.events import Event, Marked
from core.settings import Readings
from core.state import derive
from core.values import values
from pipeline.lessons import read_seed_order
from store.pack import UnsettledForm, read_unsettled_forms, read_words
from store.paths import SEED_ORDER
from store.texts import Name, Ruby, read_names, read_occurrences, read_ruby
from tests.history import TOKYO, at, event
from tests.packs import FIXTURE

LIBRARY = load_library(FIXTURE, TOKYO)


def viewer(events: list[Event], readings: Readings) -> Viewer:
    settings = replace(TOKYO, readings=readings)
    state, spellings = derive(events, settings), LIBRARY.ranking.spellings
    held = values(state, LIBRARY.pack, spellings, settings, at(2, 4), "reading")
    return Viewer(state, held, settings)


def knowing(item: str) -> list[Event]:
    return [event(at(1, 8), Marked(item, "known", "hand"))]


def test_the_advanced_grammar_is_all_from_the_first_of_n3_on() -> None:
    order = read_seed_order(SEED_ORDER)
    advanced = authored(NO_WORD_PAGES, LIBRARY.pack).advanced
    assert advanced == set(order[order.index("te-request") :])


def test_new_takes_words_with_a_page_first_and_the_dictionary_places_them_by_how_common() -> None:
    pages = read_word_pages()
    library = load_library(FIXTURE, TOKYO, pages)
    ranking = library.ranking
    paged = [i in pages.by_word for i in ranking.order if i not in library.pack.grammar]
    assert paged == sorted(paged, reverse=True)

    common = [ranking.frequency[word] for word in index(library, read_words(FIXTURE)).place]
    in_new = [ranking.frequency[i] for i in ranking.order if i not in library.pack.grammar]
    assert common == sorted(common, reverse=True)
    assert in_new != sorted(in_new, reverse=True)


def test_an_unsettled_form_lists_the_uses_taught_never_one_marked_ignored() -> None:
    form = next(f for f in read_unsettled_forms(FIXTURE) if len(f.uses) >= 2)
    known, ignored = form.uses[:2]
    events = [
        event(at(1, 8), Marked(known, "known", "hand")),
        event(at(1, 8), Marked(ignored, "ignored", "hand")),
    ]

    view = passage_view(LIBRARY, form.passage, viewer(events, "unknown"), None)
    assert view is not None
    span = next(span for span in view.spans if span.start == form.start)
    assert span.items == [known]
    assert set(view.items) >= {known}


def a_form_with_a_rare_use() -> tuple[UnsettledForm, dict[str, float]]:
    """A form that may have several uses, with each use's share where it stands, the rarest
    under what a learner may miss of a known item."""
    for form in read_unsettled_forms(FIXTURE):
        shares = {
            o.item: o.probability
            for o in read_occurrences(LIBRARY.db(), form.passage)
            if (o.start, o.end) == (form.start, form.end)
        }
        if min(shares.values()) < 1 - TOKYO.retention:
            return form, shares
    raise AssertionError("the fixture has no form with a use under a tenth of it")


def test_a_form_is_known_when_the_uses_known_make_up_nearly_all_of_it() -> None:
    form, shares = a_form_with_a_rare_use()
    rarest = min(shares, key=lambda use: shares[use])
    others = [use for use in shares if use != rarest]

    def status(known: list[str]) -> str:
        events = [e for use in known for e in knowing(use)]
        view = passage_view(LIBRARY, form.passage, viewer(events, "unknown"), None)
        assert view is not None
        return next(span.status for span in view.spans if span.start == form.start)

    assert status(others) == "known"
    assert status([rarest]) == "partly"
    assert status([]) == "unknown"


def test_every_use_is_written_as_itself_or_its_form() -> None:
    nobody = viewer([], "unknown")
    views = [grammar_view(LIBRARY, id, nobody) for id in LIBRARY.pack.grammar]
    uses = [view for view in views if view is not None and view.grammar == "use"]

    assert len(uses) > 100
    assert all(view.written is not None for view in uses)
    assert next(view for view in uses if view.id == "noni.despite").written == Printed(
        text="のに", ruby=[]
    )


def two_words_in_kanji() -> tuple[str, list[Ruby], list[str]]:
    """A passage with two words in the kanji their cards ask them in, its ruby and the words."""
    for passage in LIBRARY.pack.passages:
        found = read_ruby(LIBRARY.db(), passage)
        written = [r.word for r in found if r.word is not None]
        taught = LIBRARY.ranking.spellings
        words = [word.item for word in written if taught.get(word.item) == word.spelling]
        if len(set(words)) >= 2:
            return passage, found, words
    raise AssertionError("the fixture has no passage with two words in kanji")


def starts(found: list[Ruby], leaving: str | None = None) -> set[int]:
    return {r.start for r in found if r.word is None or r.word.item != leaving}


def over_names(passage: str, found: list[Ruby]) -> set[int]:
    names = read_names(LIBRARY.db(), passage)
    return {r.start for r in found if any(n.start <= r.start and r.end <= n.end for n in names)}


def test_readings_are_printed_over_words_not_yet_known() -> None:
    passage, found, (known, *_) = two_words_in_kanji()

    def printed(readings: Readings) -> set[int]:
        view = passage_view(LIBRARY, passage, viewer(knowing(known), readings), None)
        assert view is not None
        return {r.start for r in view.ruby}

    assert printed("off") == over_names(passage, found)
    assert printed("kanji") == starts(found)
    assert printed("unknown") == starts(found, leaving=known)


def test_no_reading_is_printed_over_what_a_card_asks_about() -> None:
    passage, found, (asked, *_) = two_words_in_kanji()

    view = passage_view(LIBRARY, passage, viewer([], "kanji"), asked)
    assert view is not None
    assert {r.start for r in view.ruby} == starts(found, leaving=asked)


def test_a_page_prints_readings_over_its_japanese_where_it_stands() -> None:
    key = grammar_view(LIBRARY, "no.link", viewer([], "unknown"))
    assert key is not None and key.key is not None

    over = {key.key.text[r.start : r.end]: r.kana for r in key.key.ruby}
    assert over["私"] == "わたし"
    assert over["日本"] == "にほん"


def a_name_in_kanji() -> tuple[str, Name]:
    for passage in LIBRARY.pack.passages:
        found = read_ruby(LIBRARY.db(), passage)
        for name in read_names(LIBRARY.db(), passage):
            if any(name.start <= r.start and r.end <= name.end for r in found):
                return passage, name
    raise AssertionError("the fixture has no name written in kanji")


def test_a_name_is_shown_as_a_name_with_its_reading_whatever_the_setting() -> None:
    passage, name = a_name_in_kanji()

    view = passage_view(LIBRARY, passage, viewer([], "off"), None)
    assert view is not None
    span = next(span for span in view.spans if span.start == name.start)
    assert (span.role, span.status, span.items) == ("name", "known", [])
    assert span.reading == name.reading
    assert any(name.start <= r.start and r.end <= name.end for r in view.ruby)
