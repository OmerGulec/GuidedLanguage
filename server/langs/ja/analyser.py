import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, cast

import fugashi  # pyright: ignore[reportMissingTypeStubs]

from core.pack import Role, Word
from langs.ja.content import rows
from langs.ja.dictionary import Entry
from langs.ja.homographs import NO_HOMOGRAPHS, Homographs
from langs.ja.misreadings import CUT_SHORT, SURU, settled
from langs.ja.tokens import (
    ADJECTIVAL_NOUN,
    ADJECTIVE,
    ADNOMINAL,
    ADVERB,
    CONJUNCTION,
    INTERJECTION,
    NOUN,
    PREFIX,
    PRONOUN,
    SUFFIX,
    VERB,
    Token,
)

# UniDic part of speech → JMdict part-of-speech prefixes it may link to.
WORD_PARTS_OF_SPEECH: dict[str, tuple[str, ...]] = {
    NOUN: ("n",),
    VERB: ("v",),
    ADJECTIVE: ("adj-i",),
    ADJECTIVAL_NOUN: ("adj-na", "adj-no"),
    ADVERB: ("adv",),
    PRONOUN: ("pn",),
    ADNOMINAL: ("adj-pn",),
    CONJUNCTION: ("conj",),
    INTERJECTION: ("int",),
    PREFIX: ("pref",),
    SUFFIX: ("suf", "n-suf", "ctr"),
}
# What a word the dictionary lacks does, by its part of speech; the rest are "other".
ROLES: dict[str, Role] = {
    NOUN: "thing",
    PRONOUN: "thing",
    VERB: "action",
    ADJECTIVE: "describing",
    ADJECTIVAL_NOUN: "describing",
    ADVERB: "describing",
    ADNOMINAL: "describing",
}
ADVERBIAL = "副詞可能"
# うう, ひい: in more kana an interjection is a word.
LONGEST_CRY = 2
# JMdict's expressions (その時, よくなる) mostly mean what their words say, so they are read as
# their parts here; the set phrases that don't are listed and found apart (langs/ja/phrases.py).
SET_PHRASE = "exp"
# What somebody is called by; what stands before it is a name as a rule.
TITLES = ("さん", "くん", "ちゃん", "さま")


class _Features(Protocol):
    pos1: str
    pos2: str
    pos3: str
    cType: str  # noqa: N815
    cForm: str  # noqa: N815
    lemma: str | None
    lForm: str | None  # noqa: N815
    kana: str | None
    kanaBase: str | None  # noqa: N815
    orthBase: str | None  # noqa: N815


class _Node(Protocol):
    surface: str
    white_space: str
    feature: _Features


@dataclass(frozen=True, slots=True)
class Link:
    item: str
    spelling: str
    phonetic: bool


def names(tokens: Sequence[Token], words: Sequence[tuple[Token, Entry | None]]) -> list[Token]:
    """The names in a text: a person, a place or the like, shown with its reading and counted as
    known (013); not one a dictionary word takes in, as 日本語 takes in 日本."""
    taken = [(word.start, word.end) for word, _ in words]
    return [
        token
        for token in tokens
        if token.is_name
        and not any(start <= token.start and token.end <= end for start, end in taken)
    ]


def word(entry: Entry) -> Word:
    return Word(
        f"w:{entry.id}", entry.spellings, entry.readings, entry.glosses, entry.common, entry.role
    )


_KATAKANA_TO_HIRAGANA = ord("ア") - ord("あ")


def hiragana(text: str) -> str:
    return "".join(chr(ord(c) - _KATAKANA_TO_HIRAGANA) if "ァ" <= c <= "ヶ" else c for c in text)


def is_kana(text: str) -> bool:
    return all("ぁ" <= c <= "ゖ" or "ァ" <= c <= "ヺ" or c == "ー" for c in text)


def _is_katakana(text: str) -> bool:
    return all("ァ" <= c <= "ヺ" or c == "ー" for c in text)


def _filed(form: str) -> str:
    """How the lexicon files a form: kana as hiragana, a spelling with kanji as written, so that
    筋トレ is not looked up as 筋とれ."""
    return hiragana(form) if is_kana(form) else form


def read_links(path: Path) -> dict[tuple[str, str], int]:
    return {(lemma, reading): int(entry) for lemma, reading, entry in rows(path)}


class _Tagger(Protocol):
    def __call__(self, text: str) -> list[_Node]: ...


class Analyser:
    def __init__(self, homographs: Homographs = NO_HOMOGRAPHS) -> None:
        self._homographs = homographs
        self._tagger = cast(_Tagger, fugashi.Tagger())  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]

    def tokens(self, text: str) -> list[Token]:
        tokens: list[Token] = []
        position = 0
        for node in self._tagger(text):
            start = position + len(node.white_space)
            position = start + len(node.surface)
            f = node.feature
            # UniDic lemmas may carry a disambiguating suffix, as in 私-代名詞 or コーヒー-coffee.
            lemma = (f.lemma or node.surface).split("-")[0]
            tokens.append(
                Token(
                    surface=node.surface,
                    lemma=lemma,
                    base=f.orthBase or node.surface,
                    reading=hiragana(f.lForm or node.surface),
                    written_reading=hiragana(f.kanaBase or node.surface),
                    surface_reading=hiragana(f.kana or node.surface),
                    part_of_speech=f.pos1,
                    subtype=f.pos2,
                    conjugation=f.cType,
                    inflection=f.cForm,
                    start=start,
                    end=position,
                    adverbial=f.pos3 == ADVERBIAL,
                )
            )
        return self._homographs.told_apart(settled(tokens))


def joined(tokens: Sequence[Token]) -> Token:
    """Tokens read as one word, whose dictionary form ends in the last token's."""
    *head, last = tokens
    spelling = "".join(t.surface for t in head) + last.base
    reading = "".join(t.surface_reading for t in head) + last.written_reading
    return Token(
        surface="".join(t.surface for t in tokens),
        lemma=spelling,
        base=spelling,
        reading=reading,
        written_reading=reading,
        surface_reading="".join(t.surface_reading for t in tokens),
        part_of_speech=last.part_of_speech,
        subtype=last.subtype,
        conjugation=last.conjugation,
        inflection=last.inflection,
        start=tokens[0].start,
        end=last.end,
    )


def _joins(tokens: Sequence[Token], index: int, start: int) -> bool:
    """Whether the token at index can extend a compound beginning at start."""
    token = tokens[index]
    previous = tokens[index - 1] if index > 0 else None
    # A counter stays with its number, and not with what follows: 一日中 is no 一 + 日中 (daytime).
    # The numbers that are words are found apart (langs/ja/number_words.py).
    after_number = previous is not None and previous.is_number
    touching = index == start or (previous is not None and previous.end == token.start)
    return token.is_word and not after_number and touching


def read_readings(path: Path) -> dict[tuple[str, str], str]:
    return {(lemma, analysed): usual for lemma, analysed, usual in rows(path)}


def _fitting(entries: Iterable[Entry], token: Token) -> list[Entry]:
    """The entries of the token's part of speech."""
    prefixes = WORD_PARTS_OF_SPEECH[token.part_of_speech]
    return [e for e in entries if any(p.startswith(prefixes) for p in e.parts_of_speech)]


def _is_in_figures(token: Token) -> bool:
    """A number the analyser takes for a word, as 10 for テン."""
    return unicodedata.normalize("NFKC", token.surface).isdecimal()


def _is_borrowed(token: Token) -> bool:
    """Whether the analyser knows it for a foreign word or a name, so that a native word that sounds
    alike is another: トム is not 富む, nor エコ 依怙. A single letter is a piece of a name."""
    return _is_katakana(token.surface) and _is_katakana(token.lemma)


def _may_be_a_name(compound: str) -> bool:
    """Whether a compound in kana may be what somebody is called, as アラタ, which only sounds like
    新た, and ユウキさん, like 有機酸."""
    if not is_kana(compound) or compound == hiragana(compound):
        return False
    return _is_katakana(compound) or compound.endswith(TITLES)


def _closest(entries: Iterable[Entry], compound: Token) -> Entry:
    """Of the entries that share a compound's spelling, the one read so. The reading only chooses,
    since sounds change where words join (日曜日 is にちようび, not にちようひ)."""
    return min(
        entries,
        key=lambda e: (compound.reading not in map(hiragana, e.readings), not e.common, e.id),
    )


def _lists(entry: Entry, form: str) -> bool:
    return form in entry.spellings or form in entry.readings


def _written_so(entry: Entry, reading: str, token: Token) -> bool:
    """Whether the dictionary has the word in the token's kana: もてない is not モテる."""
    in_hiragana = token.surface == hiragana(token.surface)
    return reading in (entry.readings if in_hiragana else map(hiragana, entry.readings))


class Lexicon:
    def __init__(
        self,
        entries: Iterable[Entry],
        readings: Mapping[tuple[str, str], str],
        links: Mapping[tuple[str, str], int] | None = None,
    ) -> None:
        self._readings = readings
        self._links = links or {}
        self._by_id: dict[int, Entry] = {}
        self._by_form: dict[str, list[Entry]] = defaultdict(list)
        for entry in entries:
            self._by_id[entry.id] = entry
            for form in {*entry.spellings, *map(hiragana, entry.readings)}:
                self._by_form[form].append(entry)

    def readings(self, token: Token) -> tuple[str, ...]:
        """A word written in kana is matched by how it is written first, then by its lemma."""
        lemma_reading = self._usual(token) or token.reading
        if is_kana(token.surface) and token.written_reading != lemma_reading:
            return (token.written_reading, lemma_reading)
        return (lemma_reading,)

    def _usual(self, token: Token) -> str | None:
        """The usual reading of a word as it is written, one in kana as its lemma is."""
        written = token.lemma if is_kana(token.base) else token.base
        return self._readings.get((written, token.reading))

    def reading_here(self, token: Token) -> str:
        """How a token is read where it stands, with the analyser's unusual readings replaced
        where the word is in its dictionary form (私 is わたし, not わたくし)."""
        usual = self._usual(token)
        is_plain = token.surface == token.base and not token.is_potential
        return usual if usual is not None and is_plain else token.surface_reading

    def usual_reading(self, written: str, listed: str) -> str:
        """The usual one of the dictionary's readings of a word, given the one its parts make."""
        return self._readings.get((written, listed), listed)

    def listed_reading(self, written: str) -> str | None:
        """How the dictionary first reads the commonest word written so."""
        entries = [e for e in self._by_form.get(written, ()) if written in e.spellings]
        entry = min(entries, key=lambda e: (not e.common, e.id), default=None)
        return None if entry is None else hiragana(entry.readings[0])

    def words(self, tokens: Sequence[Token]) -> Iterator[tuple[Token, Entry | None]]:
        """Each word with its entry. A run of tokens that JMdict lists as one word, such as お茶
        or 日本語, becomes one token; the longest such run wins."""
        start = 0
        while start < len(tokens):
            compound = self._compound(tokens, start)
            if compound is not None:
                end, entry = compound
                yield joined(tokens[start:end]), entry
                start = end
                continue

            token = tokens[start]
            if token.is_word and not token.is_free and not _is_in_figures(token):
                yield token, self.entry(token)
            start += 1

    def _compound(self, tokens: Sequence[Token], start: int) -> tuple[int, Entry | None] | None:
        end = start
        while end < len(tokens) and _joins(tokens, end, start):
            end += 1

        for stop in range(end, start + 1, -1):
            compound = joined(tokens[start:stop])
            # そうする and こうする are what they say, not 奏する or 寇する.
            if is_kana(compound.surface) and tokens[stop - 1].lemma == SURU:
                continue
            entries = self._listed(compound)
            is_polite = tokens[start].part_of_speech == PREFIX
            if entries and not is_polite and _may_be_a_name(compound.base):
                entries = [e for e in entries if _lists(e, compound.base)]
                if not entries and _is_katakana(compound.base):
                    return stop, None
            if entries:
                return stop, _closest(entries, compound)
        return None

    def _listed(self, compound: Token) -> list[Entry]:
        return [
            e
            for e in self._by_form.get(_filed(compound.base), ())
            if SET_PHRASE not in e.parts_of_speech
        ]

    def entry(self, token: Token) -> Entry | None:
        # The lemma (居る for いる, 事 for こと) is the analyser's strongest evidence. Matching kana
        # forms first would pick whichever entry shares the reading and has the lowest id.
        kana = is_kana(token.surface)
        if kana and (meant := self._meant(token)) is not None:
            return self._by_id[meant]
        if _is_borrowed(token) and len(token.surface) == 1:
            return None
        written = None if kana else self._as_written(token)
        if written is not None:
            return written
        # A groaned う is not the rabbit.
        cried = kana and token.part_of_speech == INTERJECTION and len(token.base) <= LONGEST_CRY
        # Nor is くりっと, a sound, any noun.
        is_sound = token.surface.endswith(CUT_SHORT) and token.lemma.startswith(token.surface)
        for reading in self.readings(token):
            for forms in ((token.lemma,), (token.base, token.surface)):
                found = {e.id: e for f in forms for e in self._by_form.get(_filed(f), ())}
                if _is_borrowed(token):
                    found = {i: e for i, e in found.items() if any(_lists(e, f) for f in forms)}
                heard = [e for e in found.values() if reading in map(hiragana, e.readings)]
                # Kana that is not how its lemma is read is a word only if the dictionary writes
                # one so: a stammered そ (そう) is not 祖, nor the ソ of ド, レ, ミ.
                if kana and reading != token.reading:
                    stammered = len(reading) == 1 and not cried
                    heard = [
                        e
                        for e in heard
                        if token.lemma in e.spellings
                        or (e.kana and not stammered and _written_so(e, reading, token))
                    ]
                if cried or is_sound:
                    heard = _fitting(heard, token)
                if heard:
                    return self._best(heard, token)

        # Kana the analyser took for another word, as つくね (a dish) for a form of 捏ねる, may
        # still be a word as written.
        written = hiragana(token.surface)
        if kana and (cried or len(written) > 1):
            heard = [
                e
                for e in self._by_form.get(written, ())
                if e.kana
                and _written_so(e, written, token)
                and (not _is_borrowed(token) or _lists(e, token.surface))
            ]
            if cried:
                heard = _fitting(heard, token)
            if heard:
                return self._best(heard, token)
        return None

    def _meant(self, token: Token) -> int | None:
        """The entry the links give a word in kana, for its katakana first."""
        katakana = _is_katakana(token.surface)
        written = self._links.get((token.surface, token.reading)) if katakana else None
        return written or self._links.get((token.lemma, token.reading))

    def _as_written(self, token: Token) -> Entry | None:
        """The word listed under the kanji it is written in, where its lemma is written in others:
        撮る is a word of its own to the dictionary, and 取る to the analyser. A form of 愛する is
        no 愛す."""
        same = token.base == token.lemma or f"{token.base}る" == token.lemma
        if same or token.is_potential or token.is_classical:
            return None
        reading = self._usual(token) or token.written_reading
        heard = [
            e for e in self._by_form.get(token.base, ()) if reading in map(hiragana, e.readings)
        ]
        fitting = _fitting(heard, token)
        return self._best(fitting, token) if fitting else None

    def _best(self, entries: list[Entry], token: Token) -> Entry:
        kana = is_kana(token.surface)
        return min(
            _fitting(entries, token) or entries,
            key=lambda e: (not e.common, kana and not e.kana, e.id),
        )

    def link(self, token: Token, entry: Entry | None) -> Link:
        phonetic = is_kana(token.surface)
        if entry is None:
            return Link(self.unresolved(token).id, token.base, phonetic)
        if phonetic:
            readings = self.readings(token)
            heard = next((r for r in entry.readings if hiragana(r) in readings), None)
            written = next(
                (r for r in entry.readings if hiragana(r) == hiragana(token.surface)), None
            )
            spelling = heard or written or entry.readings[0]
        else:
            spelling = token.base if token.base in entry.spellings else token.lemma
        return Link(word(entry).id, spelling, phonetic)

    def unresolved(self, token: Token) -> Word:
        item = f"u:{token.lemma}/{token.reading}"
        role = ROLES.get(token.part_of_speech, "other")
        return Word(item, (token.base,), (token.reading,), glosses=(), common=False, role=role)
