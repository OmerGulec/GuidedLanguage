"""The pack as the API serves it: core's view for planning, and what the learner reads."""

import sqlite3
from collections import defaultdict
from collections.abc import Callable, Mapping, Set
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, Field

from api.prose import Block, blocks, taught
from api.ruby import Printed, Ruby, chosen
from api.settings import Readings
from api.word_pages import NO_WORD_PAGES, Kanji, MixedUp, SeenIn, WordPage, WordPages
from core.candidates import Ranking, ranking
from core.cards import FIRST_RUNGS, Card
from core.pack import Column, Pack, Register, Role, Source
from core.passages import SETTLED
from core.settings import Settings
from core.state import State
from langs.ja.ruby import japanese
from store.database import per_thread
from store.pack import read_eligible, read_pack
from store.texts import (
    open_texts,
    read_line_translations,
    read_names,
    read_occurrences,
    read_page,
    read_page_ruby,
    read_passage,
    read_roles,
    read_ruby,
    read_senses,
    read_sources,
    read_text,
    read_translation,
    read_word,
)

# Known; new, held in memory less than three weeks; fading; partly known, a form whose uses here
# may include one not met yet; unknown.
type Status = Literal["known", "new", "fading", "partly", "unknown"]

# Memory that lasts less than this many days is new (docs/reading.md).
NEW_STABILITY_DAYS = 21


class KanjiView(BaseModel):
    kanji: str
    means: str
    # Another word it is in; none where no other is written.
    seen_in: SeenIn | None


class WordPageView(BaseModel):
    """What was written ahead of time to learn a word from."""

    # The last mora said high, 0 where the voice never drops; none where the accent is not known.
    accent: int | None
    hook: str | None
    kanji: list[KanjiView]
    mixed: list[MixedUp]


class WordView(BaseModel):
    kind: Literal["word"] = "word"
    id: str
    spellings: list[str]
    readings: list[str]
    # The main meaning, which cards are graded on (004), then the other senses.
    meaning: list[str]
    senses: list[list[str]]
    page: WordPageView | None = None


class FormView(BaseModel):
    name: str
    body: list[Block]


class GrammarView(BaseModel):
    kind: Literal["grammar"] = "grammar"
    id: str
    grammar: Literal["use", "formation", "system"]
    name: Printed
    written: Printed | None
    key: Printed | None
    lesson: list[Block]
    form: FormView | None


class Span(BaseModel):
    """An item or a name where it appears in a passage, with what a tap on it shows."""

    start: int
    end: int
    status: Status
    role: Role | Literal["grammar", "name"]
    # A word, or grammar: the use where settled, otherwise the uses the learner was taught. A
    # name has none, and counts as known (013).
    items: list[str]
    # How a name is read; nothing else has one here.
    reading: str | None


class SourceView(BaseModel):
    """Where a passage or a text comes from, so the learner can read it there."""

    name: str
    link: str
    license: str


class PassageView(BaseModel):
    id: str
    text: str
    translation: str | None
    source: SourceView
    spans: list[Span]
    ruby: list[Ruby]
    items: dict[str, WordView | GrammarView]


class LineView(BaseModel):
    """A line of a text: who says it, and the sentence with its English."""

    passage: str
    speaker: str
    text: str
    # None until the text is translated.
    translation: str | None
    spans: list[Span]
    ruby: list[Ruby]


class TextView(BaseModel):
    """A whole text, with every item in it once, so a tap on any line needs no request."""

    id: str
    source: SourceView
    written: date | None
    # Sent as "register"; a field may not take the name of BaseModel's own register.
    register_: Register | None = Field(alias="register")
    lines: list[LineView]
    items: dict[str, WordView | GrammarView]


@dataclass(frozen=True, slots=True, eq=False)
class Library:
    # The calling thread's connection to the pack.
    db: Callable[[], sqlite3.Connection]
    pack: Pack
    ranking: Ranking
    eligible: NDArray[np.bool_]
    columns: dict[Column, int]
    sources: dict[str, Source]
    word_pages: WordPages


@dataclass(frozen=True, slots=True)
class Viewer:
    """Whom a view is made for: what they know, with their values for reading, and which
    readings they see printed over kanji."""

    state: State
    values: NDArray[np.float64]
    readings: Readings
    settings: Settings


def load_library(path: Path, settings: Settings, word_pages: WordPages = NO_WORD_PAGES) -> Library:
    pack, eligible = read_pack(path), read_eligible(path)
    columns = {column: i for i, column in enumerate(pack.columns)}
    texts = per_thread(lambda: open_texts(path))
    return Library(
        texts,
        pack,
        ranking(pack, settings, eligible, gaps(word_pages, pack)),
        eligible,
        columns,
        read_sources(texts()),
        word_pages,
    )


def gaps(word_pages: WordPages, pack: Pack) -> frozenset[str]:
    """The words whose gap question can be asked: the pack has its sentence."""
    return frozenset(
        page.id
        for page in word_pages.by_word.values()
        if page.gap is not None and page.gap.passage in pack.passage_index
    )


def word_view(library: Library, id: str) -> WordView | None:
    word = read_word(library.db(), id)
    if word is None:
        return None
    senses = read_senses(library.db(), id)
    page = library.word_pages.by_word.get(id)
    return WordView(
        id=id,
        spellings=list(word.spellings),
        readings=list(word.readings),
        meaning=list(word.glosses) if page is None else [page.means],
        senses=[list(sense) for sense in senses[1:]],
        page=None if page is None else word_page_view(page, library.word_pages.kanji),
    )


def word_page_view(page: WordPage, cards: Mapping[str, Kanji]) -> WordPageView:
    kanji = [
        KanjiView(
            kanji=character,
            means=card.means,
            seen_in=next((seen for seen in card.seen_in if seen.word != page.word), None),
        )
        for character in dict.fromkeys(page.word)
        if (card := cards.get(character)) is not None
    ]
    return WordPageView(accent=page.accent, hook=page.hook, kanji=kanji, mixed=page.mixed)


def grammar_view(library: Library, id: str, viewer: Viewer) -> GrammarView | None:
    page = read_page(library.db(), id)
    if page is None or page.kind == "form":
        return None
    form = None if page.form is None else read_page(library.db(), page.form)
    written = form.written if page.written is None and form is not None else page.written

    def ruby(text: str) -> list[Ruby]:
        return page_ruby(library, text, viewer)

    def printed(text: str | None) -> Printed | None:
        return None if text is None else Printed(text=text, ruby=ruby(text))

    form_view = (
        None if form is None else FormView(name=form.name, body=taught(blocks(form.body, ruby)))
    )
    return GrammarView(
        id=id,
        grammar=page.kind,
        name=Printed(text=page.name, ruby=ruby(page.name)),
        written=printed(written),
        key=printed(page.key),
        lesson=taught(blocks(page.body, ruby)),
        form=form_view,
    )


def item_view(library: Library, id: str, viewer: Viewer) -> WordView | GrammarView | None:
    if id in library.pack.grammar:
        return grammar_view(library, id, viewer)
    return word_view(library, id)


def page_ruby(library: Library, text: str, viewer: Viewer) -> list[Ruby]:
    """The ruby a learner sees over the Japanese in a page's text."""
    knows = _knows(library, viewer)
    found: list[Ruby] = []
    for start, end in japanese(text):
        stored = read_page_ruby(library.db(), text[start:end])
        for r in chosen(stored, viewer.readings, knows):
            found.append(Ruby(start=start + r.start, end=start + r.end, kana=r.kana))
    return found


def passage_view(
    library: Library, id: str, viewer: Viewer, asked: str | None
) -> PassageView | None:
    """A passage with every item in it, so a tap needs no further request. No reading is
    printed over the item a card asks about."""
    passage = read_passage(library.db(), id)
    if passage is None:
        return None

    spans, ruby = _printed(library, id, viewer, _new(viewer.state), asked)
    return PassageView(
        id=id,
        text=passage.text,
        translation=read_translation(library.db(), id),
        source=_source_view(library.sources[passage.source], passage.position),
        spans=spans,
        ruby=ruby,
        items=_item_views(library, spans, viewer),
    )


def text_view(library: Library, id: str, viewer: Viewer) -> TextView | None:
    text = read_text(library.db(), id)
    if text is None:
        return None

    new = _new(viewer.state)
    lines: list[LineView] = []
    for line, english in zip(text.lines, read_line_translations(library.db(), id), strict=True):
        passage = read_passage(library.db(), line.passage)
        if passage is None:
            raise LookupError(f"{id} has a line in no passage of the pack")
        spans, ruby = _printed(library, line.passage, viewer, new, None)
        lines.append(
            LineView(
                passage=line.passage,
                speaker=line.speaker,
                text=passage.text,
                translation=english,
                spans=spans,
                ruby=ruby,
            )
        )
    every = [span for line in lines for span in line.spans]
    return TextView(
        id=id,
        source=_source_view(library.sources[text.source], text.position, id),
        written=text.written,
        register=text.register,
        lines=lines,
        items=_item_views(library, every, viewer),
    )


def _printed(
    library: Library, passage: str, viewer: Viewer, new: Set[str], asked: str | None
) -> tuple[list[Span], list[Ruby]]:
    """A passage's items where they appear, and the readings printed over it."""
    state = viewer.state
    forms: dict[tuple[int, int], list[tuple[str, float, float]]] = defaultdict(list)
    for o in read_occurrences(library.db(), passage):
        spelling = None if o.phonetic else o.spelling
        forms[o.start, o.end].append(
            (o.item, o.probability, _value(library, viewer.values, o.item, spelling))
        )
    roles = read_roles(library.db(), passage)
    known = {item for item, mark in state.marks.items() if mark.status == "known"}
    taught = state.introduced.keys() | known
    spans: list[Span] = []
    for (start, end), found in sorted(forms.items()):
        settled = [item for item, p, _ in found if p >= SETTLED]
        shown = settled or [item for item, _, _ in found if item in taught]
        status = _status(found, viewer.settings.retention)
        if status == "known" and shown and all(item in new for item in shown):
            status = "new"
        words: list[Role] = [roles[item] for item, _, _ in found if item in roles]
        role = words[0] if words else "grammar"
        spans.append(
            Span(start=start, end=end, status=status, role=role, items=shown, reading=None)
        )
    names = read_names(library.db(), passage)
    spans += [
        Span(start=n.start, end=n.end, status="known", role="name", items=[], reading=n.reading)
        for n in names
    ]

    hidden = [(span.start, span.end) for span in spans if asked in span.items]
    found = read_ruby(library.db(), passage)
    ruby = [
        r
        for r in chosen(found, viewer.readings, _knows(library, viewer), names)
        if not any(start <= r.start and r.end <= end for start, end in hidden)
    ]
    return sorted(spans, key=lambda span: span.start), ruby


def _item_views(
    library: Library, spans: list[Span], viewer: Viewer
) -> dict[str, WordView | GrammarView]:
    views = {item: item_view(library, item, viewer) for span in spans for item in span.items}
    return {item: view for item, view in views.items() if view is not None}


def _source_view(source: Source, position: int, text: str | None = None) -> SourceView:
    return SourceView(name=source.name, link=source.address(position, text), license=source.license)


def _knows(library: Library, viewer: Viewer) -> Callable[[Column], bool]:
    """Whether a learner knows a word in a spelling: its value is above zero, so its card was
    passed and has not failed since (013)."""

    def knows(column: Column) -> bool:
        index = library.columns.get(column)
        return index is not None and viewer.values[index] > 0

    return knows


def _value(library: Library, values: NDArray[np.float64], item: str, spelling: str | None) -> float:
    column = library.columns.get(Column(item, spelling))
    return 0.0 if column is None else float(values[column])


def _status(found: list[tuple[str, float, float]], retention: float) -> Status:
    """How well a span is understood: a form with several possible uses by each use's share and
    value, as unknowns count it (013), so a rare use not met yet leaves the form known."""
    value = sum(p * v for _, p, v in found) / sum(p for _, p, _ in found)
    if value == 0.0:
        return "unknown"
    if value >= retention:
        return "known"
    return "partly" if any(v == 0.0 for _, _, v in found) else "fading"


def _new(state: State) -> frozenset[str]:
    """Items whose best first card's memory lasts less than three weeks."""
    best: dict[str, float] = {}
    for id, held in state.cards.items():
        card = Card.parse(id)
        if held.passed and len(card.items) == 1 and card.rung in FIRST_RUNGS:
            best[card.items[0]] = max(best.get(card.items[0], 0.0), held.memory.stability)
    return frozenset(item for item, days in best.items() if days < NEW_STABILITY_DAYS)
