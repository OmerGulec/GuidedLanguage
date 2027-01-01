"""The pack as the API serves it: core's view for planning, and what the learner reads."""

import sqlite3
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, Field

from api.prose import Block, blocks, taught
from api.ruby import Printed, Ruby, chosen
from api.word_pages import NO_WORD_PAGES, MixedUp, SeenIn, WordPage, WordPages
from core.candidates import Authored, OtherSpelling, Ranking, ranking
from core.cards import FIRST_RUNGS, Card
from core.pack import Column, Pack, Register, Role, Source, Word
from core.passages import SETTLED
from core.settings import Settings
from core.state import Choice, State
from core.values import Values
from langs.ja.content import read_sections
from langs.ja.ruby import japanese
from store.database import per_thread
from store.pack import read_eligible, read_pack, read_words_with_a_meaning
from store.paths import SEED_ORDER
from store.texts import (
    Page,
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
# A word's page names the spelling that is more than this share of all the library has, and any
# other it has at least so many times.
MOSTLY = 0.5
FEWEST_WRITTEN = 10
# The sections of the order grammar is taught in that are past N4, by how their titles begin.
ADVANCED = ("N3", "N2")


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


class SpellingView(BaseModel):
    spelling: str
    # How it is read, where the word's first reading is another.
    reading: str | None
    # What the word means in it, and what tells it from the word's usual spelling; none where they
    # mean the same.
    means: str | None
    apart: str | None


class WordView(BaseModel):
    kind: Literal["word"] = "word"
    id: str
    spellings: list[str]
    readings: list[str]
    # How texts mostly write it; none where no one spelling is most of them.
    usual: str | None
    # The spellings a learner meets it in, kana among them, the most common first.
    written: list[SpellingView]
    # The main meaning, which cards are graded on (004), then the other senses.
    meaning: list[str]
    senses: list[list[str]]
    # Whether the learner chose it without saying which of them it had where they met it, so that no
    # one meaning is the main one.
    undecided: bool = False
    page: WordPageView | None = None


class FormView(BaseModel):
    name: str
    body: list[Block]


class GrammarEntry(BaseModel):
    """What a tap on grammar in a passage shows of it."""

    kind: Literal["grammar"] = "grammar"
    id: str
    grammar: Literal["use", "formation", "system"]
    name: Printed
    written: Printed | None
    key: Printed | None


class GrammarView(GrammarEntry):
    """Grammar with its lesson, as its own page shows it."""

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
    # The dictionary's spelling of a word here; none where it writes the sound, or for the rest.
    spelling: str | None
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
    items: dict[str, WordView | GrammarEntry]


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
    items: dict[str, WordView | GrammarEntry]


@dataclass(frozen=True, slots=True, eq=False)
class Library:
    # The calling thread's connection to the pack.
    db: Callable[[], sqlite3.Connection]
    pack: Pack
    # The pack with the sentences of the gap questions alone.
    gap_lines: Pack
    ranking: Ranking
    eligible: NDArray[np.bool_]
    columns: dict[Column, int]
    sources: dict[str, Source]
    word_pages: WordPages
    # How often the library has each word in each spelling, the most common first.
    written: Mapping[str, Mapping[str | None, int]]


@dataclass(frozen=True, slots=True)
class Viewer:
    """Whom a view is made for: what they know, with their values for reading."""

    state: State
    values: Values
    settings: Settings


def load_library(path: Path, settings: Settings, word_pages: WordPages = NO_WORD_PAGES) -> Library:
    pack, eligible = read_pack(path), read_eligible(path)
    columns = {column: i for i, column in enumerate(pack.columns)}
    texts = per_thread(lambda: open_texts(path))
    course = authored(word_pages, pack)
    asked_in = {pack.passage_index[line] for line in course.gaps.values()}
    return Library(
        texts,
        pack,
        with_only(pack, np.array(sorted(asked_in), dtype=np.int64)),
        ranking(pack, settings, eligible, course, read_words_with_a_meaning(path)),
        eligible,
        columns,
        read_sources(texts()),
        word_pages,
        _written(pack),
    )


def with_only(pack: Pack, lines: NDArray[np.int64]) -> Pack:
    """The pack with these passages alone, as far as values and unknowns read it."""
    place = np.full(len(pack.passages), -1, dtype=np.int32)
    place[lines] = np.arange(len(lines), dtype=np.int32)
    passages = place[pack.appearance_passages]
    kept = passages >= 0
    columns, renumbered = np.unique(pack.appearance_columns[kept], return_inverse=True)
    ids = tuple(pack.passages[line] for line in map(int, lines))
    return replace(
        pack,
        passages=ids,
        passage_index={id: n for n, id in enumerate(ids)},
        columns=tuple(pack.columns[column] for column in map(int, columns)),
        appearance_passages=passages[kept],
        appearance_columns=renumbered.astype(np.int32),
        appearance_probabilities=pack.appearance_probabilities[kept],
    )


def _written(pack: Pack) -> Mapping[str, Mapping[str | None, int]]:
    counts = np.bincount(pack.appearance_columns, minlength=len(pack.columns)).tolist()
    words: dict[str, dict[str | None, int]] = defaultdict(dict)
    for count, column in sorted(zip(counts, pack.columns, strict=True), key=lambda c: -c[0]):
        if column.item not in pack.grammar:
            words[column.item][column.spelling] = count
    return words


def authored(word_pages: WordPages, pack: Pack) -> Authored:
    pages = word_pages.by_word
    return Authored(
        pages=pages.keys(),
        # A question can be asked where the pack has its sentence.
        gaps={
            id: page.gap.passage
            for id, page in pages.items()
            if page.gap is not None and page.gap.passage in pack.passage_index
        },
        other_spellings=[
            OtherSpelling(other.id, other.spelling, other.first)
            for other in word_pages.spellings.values()
        ],
        advanced=frozenset(
            item
            for section in read_sections(SEED_ORDER)
            if section.title.startswith(ADVANCED)
            for item in section.items
        ),
    )


def word_view(
    library: Library, id: str, unasked: str | None = None, choice: Choice | None = None
) -> WordView | None:
    """A word's entry. It says nothing of a spelling the learner is yet to be asked in, which it
    would give away. Of a word they chose that has no page, the main meaning is the one they
    picked."""
    word = read_word(library.db(), id)
    if word is None:
        return None
    page = library.word_pages.by_word.get(id)
    every = meanings(library, word)
    picked = None if page is not None or choice is None else picked_among(every, choice)
    several = page is None and len(every) > 1
    main = every.pop(picked or 0)
    return WordView(
        id=id,
        spellings=list(word.spellings),
        readings=list(word.readings),
        usual=_usual(library, id, word),
        written=[one for one in _written_in(library, id, word) if one.spelling != unasked],
        meaning=main if page is None else [page.means],
        senses=every,
        undecided=several and choice is not None and picked is None,
        page=None if page is None else word_page_view(page, library.word_pages, unasked),
    )


def meanings(library: Library, word: Word) -> list[list[str]]:
    """What the dictionary says a word means, each meaning in its glosses, the main one first."""
    _, *others = read_senses(library.db(), word.id) or [()]
    return [list(word.glosses), *map(list, others)]


def picked_among(every: Sequence[Sequence[str]], choice: Choice) -> int | None:
    """Which of a word's meanings the learner picked; None where they did not, or where the
    dictionary has since put it otherwise."""
    return next(
        (n for n, glosses in enumerate(every) if "; ".join(glosses) == choice.meaning), None
    )


def _usual(library: Library, id: str, word: Word) -> str | None:
    counts, other = library.written.get(id, {}), library.word_pages.spellings.get(id)
    most = next(iter(counts), None)
    if not counts or counts[most] <= MOSTLY * sum(counts.values()):
        return None
    # A word begins with another kanji than the library's most common where that one misleads.
    if most is not None and other is not None and other.first and most != other.spelling:
        return None
    return word.readings[0] if most is None else most


def _written_in(library: Library, id: str, word: Word) -> list[SpellingView]:
    counts, other = library.written.get(id, {}), library.word_pages.spellings.get(id)
    often = [s or word.readings[0] for s, n in counts.items() if n >= FEWEST_WRITTEN]

    def view(spelling: str) -> SpellingView:
        if other is None or spelling != other.spelling:
            return SpellingView(spelling=spelling, reading=None, means=None, apart=None)
        return SpellingView(
            spelling=spelling,
            reading=None if other.reading == word.readings[0] else other.reading,
            means=None if other.narrower is None else other.narrower.means,
            apart=None if other.narrower is None else other.narrower.apart,
        )

    asked = [] if other is None else [other.spelling]
    return [view(spelling) for spelling in dict.fromkeys([*often, *asked])]


def listed(library: Library, id: str, learned: Set[str | None]) -> tuple[str, str] | None:
    """How a word with a page is written and read where the course lists it: as its page has it, or
    where words begin with another spelling, in that if the learner learned it so, else in kana."""
    page, other = library.word_pages.by_word.get(id), library.word_pages.spellings.get(id)
    if other is not None and other.first:
        return other.spelling if other.spelling in learned else other.reading, other.reading
    return None if page is None else (page.word, page.reading)


def word_page_view(page: WordPage, pages: WordPages, unasked: str | None = None) -> WordPageView:
    cards, other = pages.kanji, pages.spellings.get(page.id)
    itself = [page.word] if other is None else [page.word, other.spelling]
    spelled = "".join(spelling for spelling in itself if spelling != unasked)
    kanji = [
        KanjiView(
            kanji=character,
            means=card.means,
            seen_in=next((seen for seen in card.seen_in if seen.word not in itself), None),
        )
        for character in dict.fromkeys(spelled)
        if (card := cards.get(character)) is not None
    ]
    return WordPageView(accent=page.accent, hook=page.hook, kanji=kanji, mixed=page.mixed)


def grammar_entry(library: Library, id: str, viewer: Viewer) -> GrammarEntry | None:
    found = _grammar(library, id, viewer)
    return None if found is None else found[0]


def grammar_view(library: Library, id: str, viewer: Viewer) -> GrammarView | None:
    found = _grammar(library, id, viewer)
    if found is None:
        return None
    entry, page, form = found

    def body(page: Page) -> list[Block]:
        return taught(blocks(page.body, lambda text: page_ruby(library, text, viewer)))

    return GrammarView(
        id=id,
        grammar=entry.grammar,
        name=entry.name,
        written=entry.written,
        key=entry.key,
        lesson=body(page),
        form=None if form is None else FormView(name=form.name, body=body(form)),
    )


def _grammar(
    library: Library, id: str, viewer: Viewer
) -> tuple[GrammarEntry, Page, Page | None] | None:
    """A grammar item's entry, with its page and that of the form it is a use of."""
    page = read_page(library.db(), id)
    if page is None or page.kind == "form":
        return None
    form = None if page.form is None else read_page(library.db(), page.form)
    written = form.written if page.written is None and form is not None else page.written

    def printed(text: str) -> Printed:
        return Printed(text=text, ruby=page_ruby(library, text, viewer))

    entry = GrammarEntry(
        id=id,
        grammar=page.kind,
        name=printed(page.name),
        written=None if written is None else printed(written),
        key=None if page.key is None else printed(page.key),
    )
    return entry, page, form


def item_view(library: Library, id: str, viewer: Viewer) -> WordView | GrammarView | None:
    if id in library.pack.grammar:
        return grammar_view(library, id, viewer)
    return word_view(library, id, choice=viewer.state.chosen.get(id))


def page_ruby(library: Library, text: str, viewer: Viewer) -> list[Ruby]:
    """The ruby a learner sees over the Japanese in a page's text."""
    knows = _knows(library, viewer)
    found: list[Ruby] = []
    for start, end in japanese(text):
        stored = read_page_ruby(library.db(), text[start:end])
        for r in chosen(stored, viewer.settings.readings, knows):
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
    spellings: dict[tuple[int, int], str | None] = {}
    for o in read_occurrences(library.db(), passage):
        column = Column(o.item, None if o.phonetic else o.spelling)
        forms[o.start, o.end].append(
            (o.item, o.probability, _value(library, viewer.values, column))
        )
        if o.item not in library.pack.grammar:
            spellings[o.start, o.end] = column.spelling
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
            Span(
                start=start,
                end=end,
                status=status,
                role=role,
                items=shown,
                spelling=spellings.get((start, end)),
                reading=None,
            )
        )
    names = read_names(library.db(), passage)
    spans += [
        Span(
            start=n.start,
            end=n.end,
            status="known",
            role="name",
            items=[],
            spelling=None,
            reading=n.reading,
        )
        for n in names
    ]

    hidden = [(span.start, span.end) for span in spans if asked in span.items]
    found = read_ruby(library.db(), passage)
    ruby = [
        r
        for r in chosen(found, viewer.settings.readings, _knows(library, viewer), names)
        if not any(start <= r.start and r.end <= end for start, end in hidden)
    ]
    return sorted(spans, key=lambda span: span.start), ruby


def _item_views(
    library: Library, spans: list[Span], viewer: Viewer
) -> dict[str, WordView | GrammarEntry]:
    def view(item: str) -> WordView | GrammarEntry | None:
        if item in library.pack.grammar:
            return grammar_entry(library, item, viewer)
        return item_view(library, item, viewer)

    views = {item: view(item) for item in dict.fromkeys(i for span in spans for i in span.items)}
    return {item: view for item, view in views.items() if view is not None}


def _source_view(source: Source, position: int, text: str | None = None) -> SourceView:
    return SourceView(name=source.name, link=source.address(position, text), license=source.license)


def _knows(library: Library, viewer: Viewer) -> Callable[[Column], bool]:
    """Whether a learner reads a word in a spelling with nothing printed over it: a card of that
    spelling was passed and has not failed since (013)."""

    def knows(column: Column) -> bool:
        index = library.columns.get(column)
        return index is not None and viewer.values.unaided[index] > 0

    return knows


def _value(library: Library, values: Values, column: Column) -> float:
    index = library.columns.get(column)
    return 0.0 if index is None else float(values.counted[index])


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
