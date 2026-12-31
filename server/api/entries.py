"""How the Dictionary lists words and grammar: a line for each, with where it stands."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from api.library import Library, listed, meanings, picked_among
from api.search import Search
from api.standing import Standing, Standings
from api.word_pages import WordPage
from core.candidates import ranked
from core.events import NOT_TOLD
from core.pack import Word
from core.state import Choice
from langs.ja.analyser import Analyser
from langs.ja.content import Section, read_sections
from langs.ja.grammar import Grammar, read_rules
from langs.ja.homographs import read_homographs
from langs.ja.lookup import Lookup
from store.paths import GRAMMAR_RULES, HOMOGRAPHS, SEED_ORDER
from store.texts import read_page

# The most common words, all of which the course teaches (001).
COURSE_WORDS = 5000
# Of a word without a page, how many of its main meaning's glosses a line shows.
GLOSSES_LISTED = 2


class WordRow(BaseModel):
    kind: Literal["word"] = "word"
    id: str
    standing: Standing
    written: str
    # None for a word shown in kana.
    reading: str | None
    means: str


class GrammarRow(BaseModel):
    kind: Literal["grammar"] = "grammar"
    id: str
    # None for a system, which is never asked and in no count.
    standing: Standing | None
    # None where no one form writes it.
    written: str | None
    name: str


type ItemRow = Annotated[WordRow | GrammarRow, Field(discriminator="kind")]


@dataclass(frozen=True, slots=True)
class Named:
    """How a grammar item is listed."""

    name: str
    written: str | None
    # The form it is a use of.
    form: str | None


@dataclass(frozen=True, slots=True, eq=False)
class Index:
    """What the Dictionary lists, whoever looks: made once, from the pack."""

    # Every word that has a meaning, the most common in the library first.
    words: Mapping[str, Word]
    # The place of each word that can be taught among the most common.
    place: Mapping[str, int]
    # The English each word is found by.
    meanings: Mapping[str, str]
    grammar: Mapping[str, Named]
    sections: Sequence[Section]
    search: Search
    lookup: Lookup


def index(library: Library, words: Iterable[Word]) -> Index:
    ranking = library.ranking
    meant = {word.id: word for word in words if word.glosses}
    used = [w for w in ranked(ranking.frequency, ranking.grammar.keys()) if w in meant]
    listed = {id: meant[id] for id in used} | meant
    taught = [item for item in used if item in ranking.teachable]

    grammar = {
        item: _named(library, item) for item in ranking.order if item in library.pack.grammar
    }
    written = {id: named.written for id, named in grammar.items() if named.written is not None}
    lookup = Lookup(
        list(listed.values()),
        len(used),
        written,
        Analyser(read_homographs(HOMOGRAPHS)),
        Grammar(read_rules(GRAMMAR_RULES)),
    )
    pages = library.word_pages.by_word
    meanings = {id: _found_by(word, pages.get(id)) for id, word in listed.items()}
    names = {id: named.name for id, named in grammar.items()}
    return Index(
        words=listed,
        place={item: n for n, item in enumerate(taught, 1)},
        meanings=meanings,
        grammar=grammar,
        sections=sections(list(grammar), read_sections(SEED_ORDER)),
        search=Search(lookup, meanings | names),
        lookup=lookup,
    )


def _found_by(word: Word, page: WordPage | None) -> str:
    """The English a word is found by: its page's, and the dictionary's, which has "to change"
    where the page says "to change something"."""
    return "; ".join(word.glosses if page is None else [page.means, *word.glosses])


def _named(library: Library, item: str) -> Named:
    page = read_page(library.db(), item)
    assert page is not None, f"the pack has {item} and no page of it"
    form = None if page.form is None else read_page(library.db(), page.form)
    written = form.written if page.written is None and form is not None else page.written
    return Named(page.name, written, page.form)


def sections(order: Iterable[str], titled: Sequence[Section]) -> list[Section]:
    """The pack's grammar under the seed order's titles. The pack may be older than that file: an
    item the file does not list goes with the one before it."""
    title_of = {item: section.title for section in titled for item in section.items}
    found: dict[str, list[str]] = {section.title: [] for section in titled}
    title = titled[0].title
    for item in order:
        title = title_of.get(item, title)
        found[title].append(item)
    return [Section(title, tuple(items)) for title, items in found.items() if items]


@dataclass(frozen=True, slots=True)
class Shelf:
    """The Dictionary as one learner sees it now."""

    library: Library
    index: Index
    standings: Standings

    def lists(self, item: str) -> bool:
        known = item in self.index.words or item in self.index.grammar
        return known and not self.standings.ignores(item)

    def is_system(self, item: str) -> bool:
        grammar = self.library.pack.grammar.get(item)
        return grammar is not None and grammar.kind == "system"

    def word_row(self, id: str) -> WordRow:
        word, page = self.index.words[id], self.library.word_pages.by_word.get(id)
        as_listed = listed(self.library, id, self.standings.learned_in(id))
        written, reading = as_listed or (self._spelling(word), word.readings[0])
        choice = self.standings.state.chosen.get(id)
        if choice is not None and choice.spelling != NOT_TOLD:
            # As the learner met it.
            written = choice.spelling or word.readings[0]
        means = self._meaning(word, choice) if page is None else page.means
        return WordRow(
            id=id,
            standing=self.standings.standing(id),
            written=written,
            reading=None if written in (reading, *word.readings) else reading,
            means=means,
        )

    def _meaning(self, word: Word, choice: Choice | None) -> str:
        """The start of its main meaning; of a word the learner chose, that of the meaning they
        picked, or until they do, a word of each."""
        if choice is None:
            return "; ".join(word.glosses[:GLOSSES_LISTED])
        every = meanings(self.library, word)
        picked = 0 if len(every) == 1 else picked_among(every, choice)
        if picked is not None:
            return "; ".join(every[picked][:GLOSSES_LISTED])
        return "; ".join(meaning[0] for meaning in every)

    def _spelling(self, word: Word) -> str:
        """The spelling it is taught in, or the dictionary's first of a word the library lacks."""
        spellings = self.library.ranking.spellings
        if word.id in spellings:
            return spellings[word.id] or word.readings[0]
        return (*word.spellings, *word.readings)[0]

    def grammar_row(self, id: str) -> GrammarRow:
        named = self.index.grammar[id]
        standing = None if self.is_system(id) else self.standings.standing(id)
        return GrammarRow(id=id, standing=standing, written=named.written, name=named.name)

    def row(self, item: str) -> WordRow | GrammarRow:
        return self.grammar_row(item) if item in self.index.grammar else self.word_row(item)

    def words(self) -> list[str]:
        """The course's words, which are the most common and any other with a page, and those
        learned or chosen past them; the most common first."""
        pages = self.library.word_pages.by_word
        course = [
            id for id, place in self.index.place.items() if place <= COURSE_WORDS or id in pages
        ]
        standings = self.standings
        past = {*standings.learned, *standings.state.chosen} - set(course)
        return [
            id for id in (*course, *(w for w in self.index.words if w in past)) if self.lists(id)
        ]

    def grammar(self) -> list[str]:
        """The grammar that counts: a system is only read."""
        return [id for id in self.index.grammar if self.lists(id) and not self.is_system(id)]
