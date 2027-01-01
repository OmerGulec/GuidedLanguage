import bz2
import urllib.request
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence, Set
from dataclasses import dataclass, field, replace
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
from langs.ja.analyser import (
    Analyser,
    Lexicon,
    Link,
    names,
    read_links,
    read_readings,
    word,
)
from langs.ja.checks import check_links, check_readings
from langs.ja.counters import Counters, read_counters
from langs.ja.dictionary import Entry, read_jmdict, read_meanings, with_meanings
from langs.ja.grammar import Found, Grammar, read_rules
from langs.ja.homographs import read_homographs
from langs.ja.number_words import NumberWords, read_number_words, words_with_numbers
from langs.ja.phrases import phrase_link, phrase_rules, read_phrases
from langs.ja.register import Politeness, politeness, register
from langs.ja.tokens import Token
from pipeline import grammar as grammar_rules
from pipeline import library as sources
from pipeline.labels import SAMPLES, Place, read_agreed
from pipeline.lessons import Lesson, read_lessons, read_seed_order
from pipeline.scripts import Script, misaligned, named
from pipeline.splits import SPLITS, read_splits, split
from store.pack import write_pack
from store.paths import CONTENT, DATA, GRAMMAR, GRAMMAR_RULES, HOMOGRAPHS, PACK, SEED_ORDER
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
    counters: Counters
    grammar: Grammar
    weights: Mapping[str, float]
    labels: Mapping[Place, str]
    words: dict[str, Word]
    # The entry of each set phrase, by its item.
    phrases: Mapping[str, Entry]
    number_words: NumberWords
    unresolved: set[str] = field(default_factory=set[str])
    passages: dict[str, Passage] = field(default_factory=dict[str, Passage])
    occurrences: list[Occurrence] = field(default_factory=list[Occurrence])
    ruby: dict[str, list[Ruby]] = field(default_factory=dict[str, list[Ruby]])
    names: dict[str, list[Name]] = field(default_factory=dict[str, list[Name]])
    politeness: dict[str, Politeness | None] = field(default_factory=dict[str, Politeness | None])

    def add(
        self, source: str, position: int, text: str, people: Sequence[tuple[int, int]] = ()
    ) -> str:
        """The passage's id. Where the text names its people, those spans are names, whatever
        words the names are made of."""
        pid = passage_id(source, text)
        if pid in self.passages:
            return pid
        self.passages[pid] = Passage(pid, source, position, text)
        tokens = [
            t
            for t in self.analyser.tokens(text)
            if not any(t.start < end and start < t.end for start, end in people)
        ]
        found = words_with_numbers(tokens, self.lexicon, self.counters, self.number_words)
        forms = [over_words(form, found) for form in self.grammar.find(tokens) if form.uses]
        for token, link in words_outside(forms, tokens, found, self.lexicon):
            if link.item not in self.words:
                self.words[link.item] = self.lexicon.unresolved(token)
                self.unresolved.add(link.item)
            self.occurrences.append(
                Occurrence(pid, link.item, link.spelling, link.phonetic, token.start, token.end, 1)
            )
        grammar = [form for form in forms if form.uses[0] not in self.phrases]
        self.occurrences += grammar_occurrences(pid, text, grammar, self.weights, self.labels)
        for form in forms:
            if form.uses[0] in self.phrases:
                parts = [tokens[i] for i in form.tokens]
                link = phrase_link(parts, self.phrases[form.uses[0]])
                self.occurrences.append(
                    Occurrence(
                        pid, link.item, link.spelling, link.phonetic, form.start, form.end, 1
                    )
                )
        self.ruby[pid] = [
            stored(r) for r in analysed.ruby(tokens, found, self.lexicon, self.counters)
        ]
        self.names[pid] = sorted(
            [Name(start, end, text[start:end]) for start, end in people]
            + [Name(t.start, t.end, self.lexicon.reading_here(t)) for t in names(tokens, found)],
            key=lambda name: name.start,
        )
        self.politeness[pid] = politeness(tokens)
        return pid


def build() -> None:
    meanings = read_meanings(CONTENT / "meanings.tsv")
    entries = with_meanings(read_jmdict(fetch(JMDICT_URL)), meanings)
    by_id = {entry.id: entry for entry in entries}
    lexicon = Lexicon(
        entries,
        read_readings(CONTENT / "readings.tsv"),
        read_links(CONTENT / "links.tsv"),
    )
    counters = read_counters(CONTENT / "counters.tsv")
    number_words = read_number_words(CONTENT / "number-words.tsv", by_id)
    analyser = Analyser(read_homographs(HOMOGRAPHS))
    phrases = read_phrases(CONTENT / "phrases.tsv")
    lessons = read_lessons(GRAMMAR).values()
    position = {item: n for n, item in enumerate(read_seed_order(SEED_ORDER))}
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
        counters,
        Grammar(
            [*read_rules(GRAMMAR_RULES), *phrase_rules(phrases, by_id, analyser)],
        ),
        read_splits(SPLITS),
        read_agreed(SAMPLES),
        {w.id: w for w in map(word, entries)},
        {word(by_id[p.entry]).id: by_id[p.entry] for p in phrases},
        number_words,
    )

    sentences: dict[int, str] = {}
    for number, text in tatoeba_sentences(fetch(TATOEBA_URL)):
        if passage_id(TATOEBA.id, text) not in library.passages:
            sentences[number] = library.add(TATOEBA.id, number, text)

    scripts = {script.name: script for script in sources.read_scripts()}
    english = sources.read_english(scripts)
    texts = [text_of(script, library) for script in scripts.values()]
    line_english = {
        (name, number): line for name, lines in english.items() for number, line in lines.items()
    }

    meta = {
        "built": datetime.now(UTC).isoformat(timespec="seconds"),
        "analyser": "fugashi + unidic-lite",
        "dictionary": "JMdict_e",
    }
    # Written beside the pack and moved into place whole, so a server never opens half a pack.
    written = PACK.with_suffix(".partial")
    write_pack(
        written,
        meta,
        [TATOEBA, *sources.SOURCES],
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
        page_ruby(lessons, analyser, lexicon, counters, number_words),
        line_english,
        library.names,
    )
    report(library.words, library.unresolved, len(library.passages), library.occurrences)
    print(f"{len(texts)} texts, {len(english)} translated")

    failures = check_links(analyser, lexicon, counters, number_words, CONTENT / "link-checks.tsv")
    failures += check_readings(
        analyser, lexicon, counters, number_words, CONTENT / "reading-checks.tsv"
    )
    failures += grammar_rules.check()
    failures += misaligned(scripts, english)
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


def text_of(script: Script, library: Library) -> Text:
    lines = tuple(
        Line(library.add(script.source.id, script.number, u.text, named(script, u.text)), u.speaker)
        for u in script.utterances
    )
    endings = register(library.politeness[line.passage] for line in lines)
    return Text(script.name, script.source.id, script.number, lines, script.written, endings)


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


def over_words(form: Found, words: Iterable[tuple[Token, Entry | None]]) -> Found:
    """A form that only marks a word, as a clause marks the noun it describes, over the whole of
    it: 人間関係 and not its 人間, so that a page has one thing to tap there."""
    if set(form.tokens) != set(form.words):
        return form
    for token, _ in words:
        if token.start <= form.start and form.end <= token.end:
            return replace(form, start=token.start, end=token.end)
    return form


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
    lessons: Iterable[Lesson],
    analyser: Analyser,
    lexicon: Lexicon,
    counters: Counters,
    number_words: NumberWords,
) -> dict[str, list[Ruby]]:
    """The ruby of each run of Japanese in the pages."""
    found: dict[str, list[Ruby]] = {}
    for run in page_japanese(lessons):
        tokens = analyser.tokens(run)
        words = words_with_numbers(tokens, lexicon, counters, number_words)
        found[run] = [stored(r) for r in analysed.ruby(tokens, words, lexicon, counters)]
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
