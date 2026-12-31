"""A list of words a learner knows already, as they keep it: typed a word to a line, or copied from
another app, a textbook or a spreadsheet; and the word each line means."""

import html
import re
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import takewhile

from core.pack import Word
from langs.ja.analyser import hiragana, is_kana
from langs.ja.lookup import Lookup
from langs.ja.romaji import kana

# Lines read of one list; whatever a learner knows is less.
MOST_LINES = 20_000
# Another word is worth asking about where it is this common beside the first, and a common word.
WORTH_ASKING = 0.1
COMMON_WORDS = 6_000
# Longer than any form of a word a list has; past it stand sentences.
LONGEST_FORM = 12
# Longer than any word with its reading and what else stands beside it unspaced. What is longer is
# not taken apart, which would take time by the square of its length.
LONGEST_PIECE = 200
# As much of a line that means no word as is named.
LONGEST_NAMED = 40
# How a list ends a form it has in kana: たべます, きれいな. Finding its word takes some 30 ms:
# it is tried in the kanji of every word it may start with, so only so many are tried of one list.
FORM_IN_KANA = re.compile("(?:ます|です|な|て|た|ない)$")
MOST_FORMS_IN_KANA = 500

SURU = "する"
KANJI = "[\u3400-\u4dbf\u4e00-\u9fff々〆]"
KANA = "[ぁ-ゖァ-ヺー]"
JAPANESE = re.compile(f"(?:{KANJI}|{KANA})+")
# A word may start with letters or figures: Tシャツ.
WRITTEN = re.compile(f"[A-Za-z0-9]*(?:{KANJI}|{KANA})+")
KATAKANA = re.compile("[ァ-ヺー]+")
ENGLISH = re.compile("[a-z]{3,}")
# English that says nothing of what a word means.
EMPTY_WORDS = frozenset(
    ("the", "and", "for", "with", "one", "something", "someone", "etc", "sth", "from", "out")
)

# What an export of Anki says ahead of its notes: #separator:tab, #deck column:3.
ANKI_HEAD = re.compile("#([a-z ]+):(.*)")
ANKI_SEPARATORS = {"comma": ",", "semicolon": ";", "pipe": "|", "colon": ":", "space": " "}
SOUND = re.compile(r"\[sound:[^\[\]]*\]")
# A reading over kanji: <ruby>食<rp>(</rp><rt>た</rt><rp>)</rp></ruby>べる.
RUBY_BRACKET = re.compile("<rp>[^<>]*</rp>", re.IGNORECASE)
RUBY = re.compile("<rt[^<>]*>([^<>]*)</rt>", re.IGNORECASE)
LINE_BREAK = re.compile("<(?:br|/?div|/?p)[^<>]*>", re.IGNORECASE)
TAG = re.compile("<[^<>]*>")

BRACKETS = str.maketrans("【】\u3014\u3015《》[]", "()()()()")
IN_BRACKETS = re.compile(r"\(([^()]*)\)")
# Anki parts a kanji with its reading from the kana before it: 食[た]べ 物[もの].
BEFORE_KANJI_READ = re.compile(rf"\s+(?={KANJI}+\[)")
BEFORE_BRACKET = re.compile(r"\s+(?=\()")
KANJI_READ = re.compile(rf"{KANJI}+\(({KANA}+)\)")
BETWEEN_WORDS = re.compile(r"[\s、,;/]+")
# What parts words in Latin letters from each other and from their English, and what may count the
# lines.
BETWEEN_LATIN = re.compile("[,;/]")
BESIDE_LATIN = re.compile(r"\s[-\u2013\u2014]\s|[=:(]")
COUNTED = re.compile(r"^\d+[.)]?\s+")
# と, あ and the like are no words of a list where English starts with them.
ENGLISH_STARTS = frozenset(("to", "a", "an", "the"))
# A long vowel as many type it: koohii for コーヒー.
LONG_VOWEL = re.compile(r"([aeiou])\1")


@dataclass(frozen=True, slots=True)
class Matches:
    known: dict[str, str]
    # Words that fit several entries: the entry most common in the library comes first.
    guessed: dict[str, tuple[str, ...]]
    missing: list[str]


def match(
    wanted: Iterable[tuple[str, str | None]], words: Iterable[Word], frequency: Mapping[str, float]
) -> Matches:
    by_form: dict[str, list[Word]] = defaultdict(list)
    for word in words:
        for form in {*word.spellings, *word.readings, *map(hiragana, word.readings)}:
            by_form[form].append(word)

    def written(form: str) -> list[Word]:
        return [word for one in (form, hiragana(form)) for word in by_form.get(one, ())]

    known: dict[str, str] = {}
    guessed: dict[str, tuple[str, ...]] = {}
    missing: list[str] = []
    for spelling, reading in wanted:
        line = spelling if reading is None else f"{spelling} ({reading})"
        found = fitting(spelling, reading, written, frequency)
        if len(found) == 1:
            known[line] = found[0]
        elif found:
            guessed[line] = tuple(found)
        else:
            missing.append(line)
    return Matches(known, guessed, missing)


def fitting(
    spelling: str,
    reading: str | None,
    written: Callable[[str], Iterable[Word]],
    frequency: Mapping[str, float],
) -> list[str]:
    """The words written or read so, the likeliest first; `written` gives those of a form."""

    def candidates(spelling: str, reading: str | None) -> list[Word]:
        found = {word.id: word for word in written(spelling)}
        fit = [
            w
            for w in found.values()
            if reading is None or hiragana(reading) in map(hiragana, w.readings)
        ]
        # Katakana input should not land on a hiragana-only word that sounds the same.
        exact = [w for w in fit if spelling in (*w.spellings, *w.readings)]
        return sorted(
            exact or fit,
            key=lambda w: (
                not _is_mainly(w, spelling),
                not w.common,
                -frequency.get(w.id, 0),
                w.id,
            ),
        )

    found = candidates(spelling, reading)
    if not found and spelling.endswith(SURU) and spelling != SURU:
        # Lists often add する to a noun; the dictionary files the word under the noun.
        stem_reading = reading.removesuffix(SURU) if reading else None
        found = candidates(spelling.removesuffix(SURU), stem_reading)
    return [word.id for word in found]


def _is_mainly(word: Word, form: str) -> bool:
    """Whether this is how a word is first of all written or read."""
    # A word without kanji has no single main form: JMdict files じゃ under じゃあ.
    if not word.spellings:
        heads = word.readings
    elif is_kana(form):
        heads = word.readings[:1]
    else:
        heads = word.spellings[:1]
    return hiragana(form) in map(hiragana, heads)


@dataclass(frozen=True, slots=True)
class Meant:
    typed: str
    # The word it is taken for, then any other it may well mean.
    words: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class WordsRead:
    """What became of a list."""

    found: list[Meant] = field(default_factory=list[Meant])
    # Lines that mean no word in the dictionary: names, whole sentences, words mistyped.
    missing: list[str] = field(default_factory=list[str])
    # What an earlier line was taken for already.
    twice: list[str] = field(default_factory=list[str])
    # How many lines there were past the most that are read.
    left_over: int = 0


@dataclass(frozen=True, slots=True)
class _Dictionary:
    lookup: Lookup
    # The English of every word there is.
    meanings: Mapping[str, str]
    # How often the library has each word it has.
    frequency: Mapping[str, float]
    # How the library mostly writes each of them; None for kana.
    spellings: Mapping[str, str | None]
    # How often it has the last of the common words.
    common: float


class WordLists:
    def __init__(
        self,
        lookup: Lookup,
        meanings: Mapping[str, str],
        frequency: Mapping[str, float],
        spellings: Mapping[str, str | None],
    ) -> None:
        """`meanings` has the English of every word there is, and `spellings` how the library mostly
        writes each word it has, None for kana."""
        counts = sorted((frequency[id] for id in meanings if id in frequency), reverse=True)
        common = counts[COMMON_WORDS - 1] if len(counts) >= COMMON_WORDS else 0.0
        self._dictionary = _Dictionary(lookup, meanings, frequency, spellings, common)

    def read(self, text: str) -> WordsRead | None:
        """None where the list holds no Japanese."""
        return _Reader(self._dictionary).read(text)


@dataclass(frozen=True, slots=True)
class _Entry:
    """A word as its line has it."""

    line: int
    typed: str
    # In kanji or kana; empty where the line holds no Japanese.
    written: str
    reading: str | None = None
    english: frozenset[str] = frozenset()


class _Forms:
    """The words that what one list has may be a form of."""

    def __init__(self, lookup: Lookup) -> None:
        self._lookup = lookup
        self._found: dict[str, frozenset[str]] = {}
        self._left = MOST_FORMS_IN_KANA

    def words(self, written: str) -> frozenset[str]:
        if written not in self._found:
            self._found[written] = self._look_up(written)
        return self._found[written]

    def _look_up(self, written: str) -> frozenset[str]:
        if len(written) > LONGEST_FORM:
            return frozenset()
        if is_kana(written):
            if self._left == 0 or not FORM_IN_KANA.search(written):
                return frozenset()
            self._left -= 1
        return self._lookup.may_be(written)


class _Reader:
    """Reads one list."""

    def __init__(self, dictionary: _Dictionary) -> None:
        self._dictionary = dictionary
        self._lookup = dictionary.lookup
        self._forms = _Forms(dictionary.lookup)

    def read(self, text: str) -> WordsRead | None:
        rows = _rows(text)
        read, left_over = rows[:MOST_LINES], len(rows[MOST_LINES:])
        if any(JAPANESE.search(cell) for cells in read for cell in cells):
            entries = [entry for n, cells in enumerate(read) for entry in self._entries(n, cells)]
        else:
            entries = self._in_latin(read)
        return None if not entries else self._sorted_out(entries, left_over)

    def _sorted_out(self, entries: Iterable[_Entry], left_over: int) -> WordsRead:
        found: list[Meant] = []
        missing: dict[str, None] = {}
        twice: dict[str, None] = {}
        # The line each word was first taken on, and every word offered beside one.
        taken: dict[str, int] = {}
        offered: set[str] = set()
        for entry in entries:
            words = self._meant(entry)
            if not words:
                missing[_named(entry.typed)] = None
                continue
            first, *others = words
            if first in taken and offered.issuperset(others):
                if taken[first] != entry.line:
                    twice[entry.typed] = None
                continue
            found.append(Meant(entry.typed, words))
            taken.setdefault(first, entry.line)
            offered.update(others)
        return WordsRead(found, list(missing), list(twice), left_over)

    def _in_latin(self, rows: Sequence[Sequence[str]]) -> list[_Entry]:
        """The words of a list in nothing but Latin letters: Japanese as it sounds (neko) where most
        of its lines are; none where it is in English, some of whose words sound like Japanese."""
        lines = [self._as_it_sounds(n, cells) for n, cells in enumerate(rows)]
        japanese = [line for line in lines if any(map(self._meant, line))]
        if 2 * len(japanese) <= len(lines):
            return []
        return [entry for line in lines for entry in line]

    def _as_it_sounds(self, line: int, cells: Sequence[str]) -> list[_Entry]:
        """The words of a line in Latin letters: those of its first cell that has any, whole
        (ohayou gozaimasu), or else as what starts it, where its English follows: neko cat, but not
        take care, though 竹 is take."""
        english = _english(cells)
        for start, holds in ((_before_english, self._meant), (_first_word, self._is_named)):
            for cell in cells:
                typed = [
                    start(COUNTED.sub("", piece.strip())) for piece in BETWEEN_LATIN.split(cell)
                ]
                entries = [_Entry(line, one, self._spelled(one), english=english) for one in typed]
                if any(map(holds, entries)):
                    # What spells no Japanese is the English beside it.
                    return [entry for entry in entries if entry.written]
        return [_Entry(line, " ".join(cells), "")]

    def _spelled(self, typed: str) -> str:
        """The kana that Latin letters spell, a word's where there is one; empty for none."""
        latin = "".join(typed.lower().split())
        spelled = [kana(latin), kana(LONG_VOWEL.sub(r"\1-", latin))]
        words = (one for one in spelled if one is not None and self._lookup.words_written(one))
        return next(words, spelled[0] or "")

    def _entries(self, line: int, cells: Sequence[str]) -> Iterator[_Entry]:
        """The words of a line: those of its first cell in Japanese. What the other cells have says
        how a word is read, or shows it in a sentence."""
        japanese = [cell for cell in cells if JAPANESE.search(cell)]
        if not japanese:
            yield _Entry(line, " ".join(filter(None, cells)), "")
            return

        words = self._words_in(japanese[0])
        if len(words) == 1:
            words = [self._with_beside(words[0], japanese[1:])]
        english = _english(cells)
        for written, reading in words:
            yield _Entry(line, written, written, reading, english)

    def _words_in(self, cell: str) -> list[tuple[str, str | None]]:
        """The words of a cell, each with its reading where that stands behind it, or before it as
        textbooks have it."""
        cell = BEFORE_KANJI_READ.sub("", cell).translate(BRACKETS)
        pieces = [
            word
            for piece in BETWEEN_WORDS.split(BEFORE_BRACKET.sub("", cell))
            if JAPANESE.search(piece)
            for word in self._in_piece(piece)
        ]
        words: list[tuple[str, str | None]] = []
        for written, reading in pieces:
            before = words[-1] if words else None
            if reading is None and before is not None and before[1] is None:
                if self._is_read(before[0], written):
                    words[-1] = (before[0], written)
                    continue
                if self._is_read(written, before[0]):
                    words[-1] = (written, before[0])
                    continue
            words.append((written, reading))
        return words

    def _in_piece(self, piece: str) -> list[tuple[str, str | None]]:
        """A word with what stands in brackets beside it: its reading, whole (食べ物(たべもの)) or
        kanji by kanji (食(た)べる), its kanji (はし(橋)), a part it may be said without (お(さけ)),
        or no part of it (きれい(な))."""
        if len(piece) > LONGEST_PIECE:
            return [(run, None) for run in JAPANESE.findall(piece)[:1]]
        written = [self._listed(found) for found in WRITTEN.findall(IN_BRACKETS.sub("", piece))]
        if len(written) == 1:
            word, beside = written[0], IN_BRACKETS.findall(piece)
            by_kanji = "".join(JAPANESE.findall(KANJI_READ.sub(r"\1", piece)))
            for reading in (by_kanji, *beside):
                if self._is_read(word, reading):
                    return [(word, reading)]
            for in_kanji in beside:
                if self._is_read(in_kanji, word):
                    return [(in_kanji, word)]
        whole = "".join(JAPANESE.findall(piece))
        if "(" in piece and self._lookup.words_written(whole):
            return [(whole, None)]
        return [(word, None) for word in written] or [(whole, None)]

    def _listed(self, written: str) -> str:
        """Without the letters before it, unless they are part of the word: Tシャツ."""
        in_japanese = JAPANESE.search(written)
        assert in_japanese is not None, f"{written} holds no Japanese"
        return written if self._lookup.words_written(written) else in_japanese[0]

    def _with_beside(
        self, word: tuple[str, str | None], beside: Iterable[str]
    ) -> tuple[str, str | None]:
        """A word with the reading that another cell of its line has, or as that cell writes it in
        kanji."""
        written, reading = word
        if reading is not None:
            return word
        for cell in beside:
            other, said = self._words_in(cell)[0]
            if self._is_read(written, other):
                return written, other
            if self._is_read(other, written) or (said is not None and said == written):
                return other, written
        return word

    def _is_read(self, written: str, said: str) -> bool:
        """Whether a word in kanji, or a form of one, is read so: 水 is みず, 開きます あきます or
        ひらきます, but no おちゃ stands for 水."""
        if not JAPANESE.fullmatch(written) or is_kana(written) or not is_kana(said):
            return False
        if words := self._lookup.words_written(written):
            return any(hiragana(said) in map(hiragana, word.readings) for word in words)
        return any(self._lookup.is_read(written, said, id) for id in self._forms.words(written))

    def _meant(self, entry: _Entry) -> tuple[str, ...]:
        """The word an entry means and any other it may well mean; none where it means none."""
        words = self._may_be(entry.written, entry.reading)
        if not words:
            return ()
        if named := self._named_by(entry, words):
            return (named[0],)
        first, *others = words
        return (first, *(word for word in others if self._worth_asking(word, first, entry.written)))

    def _is_named(self, entry: _Entry) -> bool:
        return self._named_by(entry, self._may_be(entry.written, entry.reading)) != []

    def _named_by(self, entry: _Entry, words: Iterable[str]) -> list[str]:
        """Those of the words that the English on its line means."""
        meanings = self._dictionary.meanings
        said = ((word, ENGLISH.findall(meanings.get(word, "").lower())) for word in words)
        return [word for word, english in said if not entry.english.isdisjoint(english)]

    def _may_be(self, written: str, reading: str | None) -> list[str]:
        if written == "":
            return []
        frequency, spellings = self._dictionary.frequency, self._dictionary.spellings
        words = fitting(written, reading, self._lookup.words_written, frequency)
        if not is_kana(written):
            # 止める is とめる before やめる, which our texts have in kana.
            words.sort(key=lambda id: spellings.get(id) != written)
        if not any(word in frequency for word in words):
            # Textbooks list たべます; かいます is 買う before a word our library never has.
            words = self._inflected(written, reading) or words
        if words and KATAKANA.fullmatch(written) and self._is_name(written, words):
            return []
        return words

    def _inflected(self, written: str, reading: str | None) -> list[str]:
        """The words it may be a form of, the most common first; those read so, where it is told
        how."""
        words = self._forms.words(written)
        if reading is not None:
            words = {id for id in words if self._lookup.is_read(written, reading, id)} or words
        frequency = self._dictionary.frequency
        return sorted(words, key=lambda id: (-frequency.get(id, 0), id))

    def _is_name(self, written: str, words: Iterable[str]) -> bool:
        """Whether it is a name that some word only sounds like: トム, 富む."""
        alike = self._lookup.words_written(written)
        so_written = {w.id for w in alike if written in (*w.spellings, *w.readings)}
        return so_written.isdisjoint(words) and self._lookup.is_name(written)

    def _worth_asking(self, word: str, first: str, written: str) -> bool:
        """Whether somebody who wrote this may well mean another word than the first: one mainly
        written or read so, common, and not far less so than the first. Else nearly every word in
        kana had another, that nobody means."""
        often = self._dictionary.frequency
        listed = {one.id: one for one in self._lookup.words_written(written)}.get(word)
        if listed is None or not listed.common or word not in often:
            return False
        if often[word] < max(self._dictionary.common, WORTH_ASKING * often.get(first, 0.0)):
            return False
        # The dictionary writes あれ first of all as 彼, which our texts never do.
        mostly = self._dictionary.spellings.get(word) or listed.readings[0]
        return hiragana(written) in map(hiragana, (mostly, listed.readings[0]))


def _english(cells: Iterable[str]) -> frozenset[str]:
    return frozenset(ENGLISH.findall(" ".join(cells).lower())) - EMPTY_WORDS


def _before_english(piece: str) -> str:
    """Up to a mark that parts a word from its English: neko of neko - cat."""
    return BESIDE_LATIN.split(piece)[0].strip()


def _first_word(piece: str) -> str:
    first = _before_english(piece).partition(" ")[0]
    return "" if first.lower() in ENGLISH_STARTS else first


def _named(line: str) -> str:
    return line if len(line) <= LONGEST_NAMED else f"{line[:LONGEST_NAMED]}…"


def _rows(text: str) -> list[list[str]]:
    """The cells of every line that holds anything, without what Anki says of its export and of each
    note: its deck, its tags."""
    lines = [line for line in text.splitlines() if line.strip()]
    found = map(ANKI_HEAD.match, lines)
    head = [(said[1], said[2].strip()) for said in filter(None, takewhile(bool, found))]
    separator = ANKI_SEPARATORS.get(dict(head).get("separator", "").lower(), "\t")
    of_the_note = {
        int(place) - 1 for name, place in head if name.endswith(" column") and place.isdecimal()
    }
    rows = (line.split(separator) for line in lines[len(head) :])
    shown = ([_plain(c) for n, c in enumerate(row) if n not in of_the_note] for row in rows)
    return [cells for cells in shown if any(cells)]


def _plain(cell: str) -> str:
    """What a cell says, without its sounds and its marks of HTML, in letters of one width."""
    text = RUBY.sub(r"[\1]", RUBY_BRACKET.sub("", SOUND.sub(" ", cell)))
    text = TAG.sub("", LINE_BREAK.sub(" ", text))
    words = unicodedata.normalize("NFKC", html.unescape(text)).split()
    return " ".join(words).strip(' "')
