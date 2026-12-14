import bz2
import urllib.request
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence, Set
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import console
from core.pack import (
    Column,
    GrammarItem,
    Line,
    Occurrence,
    Passage,
    Source,
    Text,
    Word,
    passage_id,
)
from langs.ja import ruby as analysed
from langs.ja.analyser import Analyser, Lexicon, Link, Token, names, read_readings, word
from langs.ja.checks import check_links
from langs.ja.dictionary import Entry, read_jmdict
from langs.ja.grammar import Found, Grammar, read_rules
from langs.ja.register import Politeness, politeness, register
from pipeline import chats as corpora
from pipeline import grammar as grammar_rules
from pipeline.chats import Chat
from pipeline.labels import SAMPLES, Place, read_agreed
from pipeline.lessons import GRAMMAR, Lesson, read_lessons, read_seed_order
from pipeline.splits import SPLITS, read_splits, split
from store.pack import write_pack
from store.paths import CONTENT, DATA, PACK
from store.texts import Name, Page, Ruby, write_texts

JMDICT_URL = "https://www.edrdg.org/pub/Nihongo/JMdict_e.gz"
TATOEBA_URL = "https://downloads.tatoeba.org/exports/per_language/jpn/jpn_sentences.tsv.bz2"
ENGLISH_URL = "https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2"
LINKS_URL = "https://downloads.tatoeba.org/exports/per_language/jpn/jpn-eng_links.tsv.bz2"
TATOEBA = Source(
    "tatoeba", "Tatoeba", "CC BY 2.0 FR", "full", "https://tatoeba.org/en/sentences/show/{position}"
)
UNRESOLVED_SHOWN = 15
WORDS_SHOWN = 20


def fetch(url: str) -> Path:
    path = DATA / "sources" / url.rsplit("/", 1)[1]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def tatoeba_sentences(path: Path) -> Iterator[tuple[int, str]]:
    with bz2.open(path, "rt", encoding="utf-8") as lines:
        for line in lines:
            number, _, text = line.rstrip("\n").split("\t", 2)
            yield int(number), text


def tatoeba_links(path: Path) -> Iterator[tuple[int, int]]:
    with bz2.open(path, "rt", encoding="utf-8") as lines:
        for line in lines:
            source, target = line.split("\t")
            yield int(source), int(target)


def translations(
    links: Iterable[tuple[int, int]], sentences: Iterable[tuple[int, str]], wanted: Set[int]
) -> dict[int, str]:
    """One translation per wanted sentence: the oldest, which has had the most readers."""
    chosen: dict[int, int] = {}
    for sentence, translation in links:
        if sentence in wanted and (sentence not in chosen or translation < chosen[sentence]):
            chosen[sentence] = translation
    needed = set(chosen.values())
    texts = {number: text for number, text in sentences if number in needed}
    return {sentence: texts[t] for sentence, t in chosen.items() if t in texts}


def page(lesson: Lesson, sentences: Mapping[int, str]) -> Page:
    """A lesson's page, its examples as the library's passages for the Tatoeba sentences it
    cites; a sentence the library lacks is left out."""
    h = lesson.header
    examples = tuple(sentences[n] for n in lesson.examples if n in sentences)
    return Page(lesson.id, h.kind, h.name, h.written, h.label, h.form, h.key, lesson.text, examples)


@dataclass
class Library:
    """The library's passages as they are added, with the words, forms and readings found in
    them. A sentence a source repeats is one passage."""

    analyser: Analyser
    lexicon: Lexicon
    grammar: Grammar
    weights: Mapping[str, float]
    labels: Mapping[Place, str]
    words: dict[str, Word]
    unresolved: set[str] = field(default_factory=set[str])
    passages: dict[str, Passage] = field(default_factory=dict[str, Passage])
    occurrences: list[Occurrence] = field(default_factory=list[Occurrence])
    ruby: dict[str, list[Ruby]] = field(default_factory=dict[str, list[Ruby]])
    names: dict[str, list[Name]] = field(default_factory=dict[str, list[Name]])
    politeness: dict[str, Politeness | None] = field(default_factory=dict[str, Politeness | None])

    def add(self, source: str, position: int, text: str, speakers: Set[str] = frozenset()) -> str:
        """The passage's id. A speaker addressed by name is a name there, whatever words the
        name is made of."""
        pid = passage_id(source, text)
        if pid in self.passages:
            return pid
        self.passages[pid] = Passage(pid, source, position, text)
        named = corpora.addressed(text, speakers)
        tokens = [
            t
            for t in self.analyser.tokens(text)
            if not any(t.start < end and start < t.end for start, end in named)
        ]
        found = list(self.lexicon.words(tokens))
        forms = [form for form in self.grammar.find(tokens) if form.uses]
        for token, link in words_outside(forms, tokens, found, self.lexicon):
            if link.item not in self.words:
                self.words[link.item] = self.lexicon.unresolved(token)
                self.unresolved.add(link.item)
            self.occurrences.append(
                Occurrence(pid, link.item, link.spelling, link.phonetic, token.start, token.end, 1)
            )
        self.occurrences += grammar_occurrences(pid, text, forms, self.weights, self.labels)
        self.ruby[pid] = [stored(r) for r in analysed.ruby(tokens, found, self.lexicon)]
        self.names[pid] = sorted(
            [Name(start, end, text[start:end]) for start, end in named]
            + [Name(t.start, t.end, self.lexicon.reading_here(t)) for t in names(tokens, found)],
            key=lambda name: name.start,
        )
        self.politeness[pid] = politeness(tokens)
        return pid


def build() -> None:
    entries = list(read_jmdict(fetch(JMDICT_URL)))
    lexicon = Lexicon(entries, read_readings(CONTENT / "readings.tsv"))
    analyser = Analyser()
    lessons = read_lessons(GRAMMAR).values()
    position = {item: n for n, item in enumerate(read_seed_order(GRAMMAR))}
    graph = [
        GrammarItem(
            i.id, i.header.kind, tuple(i.prerequisites), i.header.nuance, position.get(i.id)
        )
        for i in lessons
        if i.header.kind != "form"
    ]
    library = Library(
        analyser,
        lexicon,
        Grammar(read_rules(grammar_rules.RULES)),
        read_splits(SPLITS),
        read_agreed(SAMPLES),
        {w.id: w for w in map(word, entries)},
    )

    sentences: dict[int, str] = {}
    for number, text in tatoeba_sentences(fetch(TATOEBA_URL)):
        if passage_id(TATOEBA.id, text) not in library.passages:
            sentences[number] = library.add(TATOEBA.id, number, text)

    chats = {
        c.name: c
        for c in corpora.read_chats(
            corpora.clone(corpora.REAL_PERSONA_REPOSITORY),
            corpora.clone(corpora.MULTI_PARTY_REPOSITORY),
        )
    }
    english = corpora.read_translations(corpora.TRANSLATIONS)
    texts = [text_of(chat, library) for chat in chats.values()]
    line_english = {
        (name, number): line for name, lines in english.items() for number, line in lines.items()
    }

    meta = {
        "built": datetime.now(UTC).isoformat(timespec="seconds"),
        "analyser": "fugashi + unidic-lite",
        "dictionary": "JMdict_e",
    }
    sources = [TATOEBA, corpora.REAL_PERSONA, corpora.MULTI_PARTY]
    # Written beside the pack and moved into place whole, so a server never opens half a pack.
    written = PACK.with_suffix(".partial")
    write_pack(
        written,
        meta,
        sources,
        library.words.values(),
        graph,
        library.passages.values(),
        library.occurrences,
        texts,
    )
    tatoeba_english = translations(
        tatoeba_links(fetch(LINKS_URL)), tatoeba_sentences(fetch(ENGLISH_URL)), set(sentences)
    )
    write_texts(
        written,
        {sentences[n]: line for n, line in tatoeba_english.items()}
        | passage_translations(texts, line_english),
        {word(entry).id: entry.senses for entry in entries},
        [page(lesson, sentences) for lesson in lessons],
        library.ruby,
        page_ruby(lessons, analyser, lexicon),
        line_english,
        library.names,
    )
    report(library.words, library.unresolved, len(library.passages), library.occurrences)
    print(f"{len(texts)} texts, {len(english)} translated")

    failures = check_links(analyser, lexicon, CONTENT / "link-checks.tsv")
    failures += grammar_rules.check()
    failures += corpora.misaligned(chats, english)
    failures += [
        f"{lesson.id} cites Tatoeba {number}, which the library lacks"
        for lesson in lessons
        for number in lesson.examples
        if number not in sentences
    ]
    for failure in failures:
        print(f"check failed: {failure}")

    try:
        written.replace(PACK)
    except PermissionError:
        message = (
            f"{PACK} is open in a running server: "
            f"stop it, then rename {written.name} to {PACK.name}"
        )
        raise SystemExit(message) from None
    print(f"written {PACK}")
    if failures:
        raise SystemExit(1)


def text_of(chat: Chat, library: Library) -> Text:
    speakers = {m.speaker for m in chat.messages}
    lines = tuple(
        Line(library.add(chat.source.id, chat.number, m.text, speakers), m.speaker)
        for m in chat.messages
    )
    endings = register(library.politeness[line.passage] for line in lines)
    return Text(chat.name, chat.source.id, chat.number, lines, chat.written, endings)


def passage_translations(
    texts: Iterable[Text], line_translations: Mapping[tuple[str, int], str]
) -> dict[str, str]:
    """A passage's translation where a card shows it alone: that of the first line that has
    one."""
    found: dict[str, str] = {}
    for text in texts:
        for number, line in enumerate(text.lines):
            english = line_translations.get((text.id, number))
            if english is not None:
                found.setdefault(line.passage, english)
    return found


def words_outside(
    forms: Iterable[Found],
    tokens: Sequence[Token],
    words: Iterable[tuple[Token, Entry | None]],
    lexicon: Lexicon,
) -> Iterator[tuple[Token, Link]]:
    """Each word with its link, less those that are part of a grammar form (こと and できる in
    ことができる). A word a form only frames stays a word (待つ in お待ちになる)."""
    taken = [(tokens[i].start, tokens[i].end) for f in forms for i in f.tokens if i not in f.words]
    for token, entry in words:
        if not any(start < token.end and token.start < end for start, end in taken):
            yield token, lexicon.link(token, entry)


def page_ruby(
    lessons: Iterable[Lesson], analyser: Analyser, lexicon: Lexicon
) -> dict[str, list[Ruby]]:
    """The ruby of each run of Japanese in the pages."""
    found: dict[str, list[Ruby]] = {}
    for run in page_japanese(lessons):
        tokens = analyser.tokens(run)
        words = list(lexicon.words(tokens))
        found[run] = [stored(r) for r in analysed.ruby(tokens, words, lexicon)]
    return found


def page_japanese(lessons: Iterable[Lesson]) -> set[str]:
    """Each run of Japanese in what a page shows: its name, written form, key and text. Markup
    is never Japanese, so a run found in the Markdown is one the server finds in its blocks."""
    shown = (
        text
        for lesson in lessons
        for text in (lesson.header.name, lesson.header.written, lesson.header.key, lesson.text)
        if text is not None
    )
    return {text[start:end] for text in shown for start, end in analysed.japanese(text)}


def stored(found: analysed.Ruby) -> Ruby:
    link = found.word
    word = None if link is None else Column(link.item, None if link.phonetic else link.spelling)
    return Ruby(found.start, found.end, found.kana, word)


def grammar_occurrences(
    passage: str,
    text: str,
    forms: Iterable[Found],
    weights: Mapping[str, float],
    labels: Mapping[Place, str],
) -> Iterator[Occurrence]:
    """Each use a form may have, with its probability: its label's use where two models agree,
    and elsewhere, until the model pass labels every passage, the shares measured on a sample
    (006)."""
    for form in forms:
        spelling = text[form.start : form.end]
        label = labels.get((passage, form.start))
        uses = {label: 1.0} if label in form.uses else split(form.uses, weights)
        for use, share in uses.items():
            yield Occurrence(passage, use, spelling, True, form.start, form.end, share)


def report(
    words: dict[str, Word], unresolved: set[str], passages: int, occurrences: list[Occurrence]
) -> None:
    in_words = [o for o in occurrences if o.item in words]
    linked = sum(o.item not in unresolved for o in in_words)
    print(f"{passages} passages, {len(in_words)} word occurrences")
    print(f"linked to JMdict: {linked / len(in_words):.1%}")
    print(f"grammar occurrences: {len(occurrences) - len(in_words)}")

    passages_per_item = Counter(item for _, item in {(o.passage, o.item) for o in in_words})
    ranked = [item for item, _ in passages_per_item.most_common()]

    top_unresolved = [item for item in ranked if item in unresolved][:UNRESOLVED_SHOWN]
    print("most frequent unresolved:", " ".join(label(words[item]) for item in top_unresolved))

    print("most frequent words:")
    for item in ranked[:WORDS_SHOWN]:
        word = words[item]
        print(f"  {passages_per_item[item]:>6}  {label(word)}  {'; '.join(word.glosses)}")


def label(word: Word) -> str:
    return word.spellings[0] if word.spellings else word.readings[0]


if __name__ == "__main__":
    console.use_utf8()
    build()
