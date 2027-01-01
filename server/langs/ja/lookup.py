"""Finding words and grammar by how they are written, whatever form a word is in.

The lexicon that links the library's words needs JMdict's parts of speech, which a pack does not
keep. Here one word is told from another by what the analyser says of it instead: 帰る inflects as
かえった does, and 変える does not.
"""

import re
import threading
import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import chain, product

from core.pack import Word
from langs.ja.analyser import SURU, Analyser, hiragana, is_kana
from langs.ja.grammar import Grammar
from langs.ja.tokens import PARTICLE, SUFFIX, Token

GODAN = "五段"
UNINFLECTED = "*"
# How a godan verb's sound changes before て and た, and the endings that change so: よんで is 読む
# or 呼ぶ. The analyser settles on one of them.
SOUND_CHANGES = {"促音便": "うつる", "撥音便": "むぶぬ"}
# 行く alone among the verbs in く says いった, which in kanji may also be 行う.
ENDINGS_OF_IKU = {"い": "うつるく", "行": "うく"}
# What a verb's or an adjective's dictionary form ends in, and what is said in its place.
DICTIONARY_ENDINGS = frozenset("うくぐすつぬぶむるい")
# The two verbs whose stem changes its sound, with all it may be: こない is 来ない.
IRREGULAR_STEMS = {"する": ("す", "し", "さ", "せ"), "くる": ("く", "き", "こ")}
# What is said after each changed ending, by what the analyser files it under. It also reads what
# nobody says: うんてん, 運転, with the kanji of 売る as 売んてん.
AFTER_SOUND_CHANGE = frozenset({"て", "た", "たり", "てる", "ちゃう"})
AFTER_ENDING = {
    "連用形-促音便": AFTER_SOUND_CHANGE,
    "連用形-撥音便": AFTER_SOUND_CHANGE,
    "連用形-イ音便": AFTER_SOUND_CHANGE,
    "連用形-一般": AFTER_SOUND_CHANGE
    | {"ます", "たい", "ながら", "ない", "無い", "易い", "難い", "過ぎる"},
    "未然形-一般": frozenset({"ない", "ず", "れる", "られる", "せる", "させる"}),
    "仮定形-一般": frozenset({"ば"}),
    "語幹-一般": frozenset({"そう", "過ぎる"}),
}
# Of these, what is worth telling beside a word of the same sound: した is 下 and する, and つかれる
# only 疲れる, though 付かれる is a form too.
PLAINLY_AFTER = frozenset({"て", "た", "ます", "たい", "ない"})
# The endings that stand alone: 飲もう, 飲め, 飲める.
STANDS_ALONE = frozenset({"意志推量形", "命令形", "終止形-一般"})
# The analyser's marks of what leans on the word before it: the いる of 降っている, the そう of
# 降りそう.
LEANING = frozenset({"非自立可能", "助動詞語幹"})
FINAL_PARTICLE = "終助詞"
KATAKANA = re.compile(r"[ァ-ヺー]+")
# What stands around a form in how a lesson writes it: V-て, clause + N.
FRAME = re.compile(r"[A-Za-z+\s-]+")

# The place among the library's words past which nobody typing a wrong form of a common word means
# one: うごって is 動く, not 雨後 and って.
MEANT_BY_LEARNERS = 10_000
# Kana that a word must start with, but for its last, for a wrong ending to be told from another
# word.
SHORTEST_STEM = 2

# Two pairs of kana sound alike, so that who heard つづく may write つずく.
SAID_ALIKE = str.maketrans("ぢづ", "じず")


def filed(form: str) -> str:
    """How a form is looked up: kana by its sound, a spelling with kanji as written, and letters
    of either width (Ｔシャツ)."""
    form = unicodedata.normalize("NFKC", form)
    return hiragana(form).translate(SAID_ALIKE) if is_kana(form) else form


@dataclass(frozen=True, slots=True)
class Part:
    """A word in what was typed, every one it may be where kana fits several, or a form by its
    uses."""

    items: Sequence[str]
    is_word: bool


@dataclass(frozen=True, slots=True)
class Place:
    """A word where a sentence has it."""

    # It, or where kana fits several, all it may be, the most common first.
    words: Sequence[str]
    # The first as the dictionary lists it in the spelling it has there; None where it is in kana.
    spelling: str | None


class Lookup:
    """Items are found by id, those of one form in the order they were given."""

    def __init__(
        self,
        words: Sequence[Word],
        used: int,
        grammar: Mapping[str, str],
        analyser: Analyser,
        rules: Grammar,
    ) -> None:
        """Words are given with the most common first, of which the library uses the first so many;
        grammar with how each item is written."""
        self._words = {word.id: word for word in words}
        self._place = {word.id: place for place, word in enumerate(words)}
        self._used = used
        self._grammar = {id: _forms(written) for id, written in grammar.items()}
        self._forms = [
            (word.id, " ".join(map(filed, (*word.spellings, *word.readings)))) for word in words
        ]
        self._forms += [(id, " ".join(forms)) for id, forms in self._grammar.items()]
        self._by_form: dict[str, list[str]] = defaultdict(list)
        for id, forms in self._forms:
            for form in dict.fromkeys(forms.split()):
                self._by_form[form].append(id)
        self._stems = _stems(words[:used])
        self._rules = rules
        self._analyser = analyser
        # One analyser, which holds what it is reading, answers every request.
        self._reading = threading.Lock()

    def written_so(self, typed: str) -> list[str]:
        """The words and forms written or read exactly so."""
        return list(self._by_form.get(filed(typed), ()))

    def words_written(self, spelling: str) -> list[Word]:
        return [self._words[id] for id in self.written_so(spelling) if id in self._words]

    def holding(self, typed: str) -> Iterator[str]:
        """The words and forms it is part of."""
        part = filed(typed)
        return (id for id, forms in self._forms if part in forms)

    def parts(self, typed: str) -> list[Part]:
        """What an inflected word, or a few words together, is made of, in the order it stands:
        手伝ってもらった is 手伝う, てもらう and た. Nothing where something in it is no word or
        form listed here, such as a name or a word half typed."""
        if typed == "":
            return []
        if is_kana(typed):
            if inflected := self._inflected(typed):
                return inflected
            # A word, or the start of one, comes apart into others by chance alone.
            if any(self.holding(typed)):
                return []
        return self._parts(self._tokens(typed))

    def in_sentence(self, text: str) -> tuple[list[Place], list[str]]:
        """The words of a sentence in the order they stand, each once, past its marks and its
        grammar; and what in it is no word listed here, such as a name."""
        tokens = self._tokens(text)
        runs = list(self._runs(tokens, self._in_forms(tokens)))
        unlisted = [tokens[at].start for at, _, words in runs if not words]
        # A name in katakana is torn into words by chance, with something left over: ガン and ダル.
        names = [
            name
            for name in KATAKANA.finditer(text)
            if any(name.start() <= start < name.end() for start in unlisted)
        ]
        places: dict[str, Place] = {}
        lacking: dict[str, None] = {}
        for at, end, joined in runs:
            start = tokens[at].start
            words = self._meant_there(joined, tokens[at:end])
            if name := next((n for n in names if n.start() <= start < n.end()), None):
                lacking[name[0]] = None
            elif words:
                spelling = self._spelling(words[0], tokens[at:end])
                places.setdefault(words[0], Place(words, spelling))
            elif tokens[at].is_word and not tokens[at].is_number:
                lacking[tokens[at].surface] = None
        return list(places.values()), list(lacking)

    def before_particle(self, spelling: str) -> Place | None:
        """The word in a spelling that reads as one with の or は after it: 彼 in 彼の, though the
        dictionary lists the whole as あの."""
        first, *after = self._tokens(spelling)
        particles = all(token.part_of_speech == PARTICLE for token in after)
        words = self._words_of(first)
        if not words or not particles or not after or after[0].surface not in ("の", "は"):
            return None
        return Place(words, self._spelling(words[0], [first]))

    def is_name(self, text: str) -> bool:
        """Whether the analyser takes it, or what it starts with, for a name."""
        return self._tokens(text)[0].is_name

    def is_line(self, text: str) -> bool:
        """Whether it ends as a sentence does, and is more than one word in a form of its own:
        結界だ, but not 古かった or 静かな."""
        tokens = self._tokens(text)
        last = tokens[-1]
        ends = last.subtype == FINAL_PARTICLE or last.inflection.startswith("終止形")
        return ends and not _is_inflected(tokens)

    def _meant_there(self, words: list[str], tokens: Sequence[Token]) -> list[str]:
        """The words a sentence means where a run of it can be listed as one. With a particle at
        its end, that is so only where the whole is the commoner: 実は, but not 今日は, which is
        also こんにちは; and never with の, since 彼の is not あの. And a name is no word that only
        sounds like it: トム, 富む."""
        first, last = tokens[0], tokens[-1]
        if len(tokens) > 1 and last.part_of_speech == PARTICLE:
            alone = self._words_of(first)
            if words and alone:
                commoner = self._place[alone[0]] < self._place[words[0]]
                return alone if commoner or last.surface == "の" else words
        if len(tokens) == 1 and first.is_name:
            forms = {id: (*self._words[id].spellings, *self._words[id].readings) for id in words}
            return [id for id in words if first.surface in forms[id]]
        return words

    def _spelling(self, id: str, tokens: Sequence[Token]) -> str | None:
        *head, last = tokens
        before = "".join(token.surface for token in head)
        written = {filed(before + form) for form in (last.base, *_dictionary_forms(last))}
        return next((s for s in self._words[id].spellings if filed(s) in written), None)

    def reading(self, typed: str) -> str:
        return filed("".join(token.surface_reading for token in self._tokens(typed)))

    def may_be(self, typed: str) -> frozenset[str]:
        """The words it is, or is one form of, that a learner may mean: 割った and わった are 割る,
        確認して is 確認."""
        first, *rest = [part.items for part in self.parts(typed) if part.is_word] or [()]
        alone = all(self._words[id].spellings[:1] == (SURU,) for items in rest for id in items)
        return self._meant([*self.written_so(typed), *(first if alone else ())])

    def _meant(self, words: Iterable[str]) -> frozenset[str]:
        return frozenset(id for id in words if self._place.get(id, self._used) < MEANT_BY_LEARNERS)

    def is_form_of(self, typed: str, id: str) -> bool:
        """Whether it is a form of this word, also where the analyser would rather read another in
        it (あいた as 会った beside 空いた). What the dictionary lists as another word is that word,
        such as もしかして beside もし, unless it is as plainly a form of this one."""
        written_so = self.written_so(typed)
        if id in written_so:
            return True

        as_typed = self._starting_with(id, self._tokens(typed))
        inflects = any(map(_is_inflected, filter(None, (as_typed, *self._in_kanji_of(id, typed)))))
        if self._meant(written_so):
            return inflects and id in self.may_be(typed)
        return inflects or (as_typed is not None and all(map(_leans, as_typed[1:])))

    def is_read(self, form: str, said: str, id: str) -> bool:
        """Whether a form in kanji is read so where it is of this word: 開きます is あきます of あく
        and ひらきます of ひらく."""
        return filed(form) in _with_kanji(said, self._words[id])

    def is_wrong_form_of(self, typed: str, id: str) -> bool:
        """Whether it is this word with an ending nobody gives it: まちて, 食べりたい."""
        if any(read and all(map(_leans, read[1:])) for read in self._in_kanji_of(id, typed)):
            return True
        word, form = self._words[id], filed(typed)
        stems = [
            filed(written)[:-1]
            for written in (*word.spellings, *word.readings)
            if written[-1] in DICTIONARY_ENDINGS
        ]
        return any(
            form.startswith(stem) and (len(stem) >= SHORTEST_STEM or not is_kana(stem))
            for stem in stems
        )

    def _in_kanji_of(self, id: str, typed: str) -> Iterator[list[Token] | None]:
        written = _with_kanji(typed, self._words[id])
        return (self._starting_with(id, self._tokens(text)) for text in written)

    def _starting_with(self, id: str, tokens: list[Token]) -> list[Token] | None:
        """The tokens from the last of the word on, where they start with this word."""
        word = self._words[id]
        forms = set(map(filed, (*word.spellings, *word.readings)))
        for end in range(len(tokens), 0, -1):
            *head, last = tokens[:end]
            if filed("".join(token.surface for token in head) + last.base) in forms:
                return tokens[end - 1 :]
        return tokens if tokens and id in self._words_of(tokens[0]) else None

    def _inflected(self, typed: str) -> list[Part]:
        """Kana as one inflected word, any it may be. The analyser settles on one reading, and
        のみます is のみ, "only", to it; so each word it may start with is tried in its kanji."""
        is_inflected = _is_plainly_inflected if self.written_so(typed) else _is_inflected
        sound = filed(typed)
        found: dict[str, list[Part]] = {}
        for word, written in chain([(None, typed)], self._respelled(typed)):
            tokens = self._tokens(written)
            read_so = sound.startswith(filed(tokens[0].surface_reading))
            if not (read_so and is_inflected(tokens)):
                continue
            match self._parts(tokens):
                case [Part(items, True), *forms] if not any(part.is_word for part in forms):
                    for id in items:
                        if word in (None, id):
                            found.setdefault(id, forms)
                case _:
                    pass
        words = self._best(found)
        return [Part(words, True), *found[words[0]]] if words else []

    def _respelled(self, typed: str) -> Iterator[tuple[str, str]]:
        """The words whose stem it starts with, and what was typed with that stem in kanji."""
        sound = filed(typed)
        for end in range(1, len(sound)):
            for word, stem in self._stems.get(sound[:end], ()):
                yield word, stem + sound[end:]

    def _tokens(self, text: str) -> list[Token]:
        with self._reading:
            return self._analyser.tokens(text)

    def _parts(self, tokens: Sequence[Token]) -> list[Part]:
        forms, in_forms = self._rules.find(tokens), self._in_forms(tokens)
        found: list[tuple[int, Part]] = []
        joined: set[int] = set()
        for at, end, words in self._runs(tokens, in_forms):
            if words:
                found.append((tokens[at].start, Part(words, True)))
                if end > at + 1:
                    joined.update(range(at, end))
            else:
                return []
        found += [
            (form.start, Part(form.uses, False)) for form in forms if joined.isdisjoint(form.tokens)
        ]
        found.sort(key=lambda part: part[0])
        return [part for _, part in found]

    def _in_forms(self, tokens: Sequence[Token]) -> set[int]:
        """The tokens that are part of a form and no word by themselves."""
        forms = self._rules.find(tokens)
        return {i for form in forms for i in form.tokens if i not in form.words}

    def _runs(
        self, tokens: Sequence[Token], in_forms: set[int]
    ) -> Iterator[tuple[int, int, list[str]]]:
        """Each word from the token it starts at to where it ends; and with no words, each token
        that is neither one nor part of a form."""
        at = 0
        while at < len(tokens):
            end, words = self._word_from(tokens, at, in_forms)
            if words or at not in in_forms:
                yield at, end, words
            at = end

    def _word_from(
        self, tokens: Sequence[Token], at: int, in_forms: set[int]
    ) -> tuple[int, list[str]]:
        """The word that starts at a token, and where it ends. A run the dictionary lists whole
        (自転車, 気がする) is one word, the longest there is; in kana alone only one of nouns and
        the like, since そうする would be 奏する."""
        for end in range(len(tokens), at + 1, -1):
            *head, last = tokens[at:end]
            written = "".join(token.surface for token in head) + last.base
            plain = in_forms.isdisjoint(range(at, end)) and all(
                token.conjugation == UNINFLECTED for token in tokens[at:end]
            )
            listed = self._by_form.get(filed(written), []) if plain or not is_kana(written) else []
            if words := self._best(listed):
                return end, words
        return at + 1, [] if at in in_forms else self._words_of(tokens[at])

    def _words_of(self, token: Token) -> list[str]:
        """The words a token may be: those written as its dictionary form is here, else as the
        analyser files it; for 会える first as it does, under 会う."""
        written, filed_under = _dictionary_forms(token), [token.lemma]
        order = (filed_under, written) if token.is_potential else (written, filed_under)
        for forms in order:
            alike = [id for form in forms for id in self._by_form.get(filed(form), ())]
            found = self._best(id for id in alike if self._may_be(id, token))
            if found:
                return self._filed_under(token, found) or found
        return []

    def _filed_under(self, token: Token, words: Iterable[str]) -> list[str]:
        """Of words alike in kana, those the analyser means where it is written so (さん after a
        name, not 酸); none for an inflected word, which it often takes for another."""
        if token.conjugation != UNINFLECTED:
            return []
        return [
            id
            for id in words
            if token.lemma in (self._words[id].spellings or self._words[id].readings)
        ]

    def _best(self, items: Iterable[str]) -> list[str]:
        """The words among them, less those the library never uses while it uses another, the most
        common first."""
        words = sorted({id for id in items if id in self._words}, key=self._place.__getitem__)
        return [id for id in words if self._place[id] < self._used] or words

    def _may_be(self, id: str, token: Token) -> bool:
        """Whether a word is the one the analyser files the token under, or inflects as it does."""
        word = self._words.get(id)
        if word is None or not token.is_word:
            return False
        if token.conjugation == UNINFLECTED or token.lemma in word.spellings:
            return True
        wanted = GODAN if _changed_sound(token) else token.conjugation
        return any(
            self._conjugation(form).startswith(wanted) for form in word.spellings or word.readings
        )

    def _conjugation(self, form: str) -> str:
        return self._tokens(form)[-1].conjugation


def _is_inflected(tokens: Sequence[Token]) -> bool:
    """Whether it starts with a word in a form that what follows asks for."""
    first, *rest = tokens
    if first.conjugation == UNINFLECTED:
        return False
    if not rest:
        return first.inflection in STANDS_ALONE
    after = rest[0]
    if first.inflection == "連用形-撥音便" and after.surface[0] not in "でだじ":
        return False
    return after.lemma in AFTER_ENDING.get(first.inflection, ())


def _leans(token: Token) -> bool:
    """Whether it is no word of its own after another."""
    return not token.is_word or token.part_of_speech == SUFFIX or token.subtype in LEANING


def _with_kanji(typed: str, word: Word) -> Iterator[str]:
    """What was typed in kana with the stem of a word as the word is written: まちて as 待ちて."""
    sound = filed(typed)
    for spelling, reading in product(word.spellings, map(filed, word.readings)):
        if len(spelling) == 1 or filed(spelling[-1]) != reading[-1]:
            continue
        for stem in IRREGULAR_STEMS.get(reading, (reading[:-1],)):
            if stem != "" and sound.startswith(stem):
                yield spelling[:-1] + sound[len(stem) :]


def _is_plainly_inflected(tokens: Sequence[Token]) -> bool:
    if len(tokens) == 1 or tokens[0].is_potential:
        return False
    after = tokens[1]
    slurred = after.lemma == "ない" and len(after.surface) == 1
    return after.lemma in PLAINLY_AFTER and not slurred and _is_inflected(tokens)


def _stems(words: Iterable[Word]) -> Mapping[str, list[tuple[str, str]]]:
    """The words that may inflect by how their stem sounds, each with the stem as it is written:
    飲む, のむ under の with 飲."""
    stems: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for word in words:
        for spelling in word.spellings[:1]:
            for reading in word.readings:
                ending = spelling[-1]
                if (
                    ending in DICTIONARY_ENDINGS
                    and reading.endswith(ending)
                    and not is_kana(spelling)
                ):
                    stems[filed(reading[:-1])].append((word.id, spelling[:-1]))
    return stems


def _forms(written: str) -> list[str]:
    """The forms a lesson writes: V-て・V-た is て and た."""
    return [filed(form) for part in written.split("・") if (form := FRAME.sub("", part))]


def _changed_sound(token: Token) -> str | None:
    """The endings a godan verb may have where its sound changed; None elsewhere."""
    if not token.conjugation.startswith(GODAN):
        return None
    return next(
        (e for change, e in SOUND_CHANGES.items() if token.inflection.endswith(change)), None
    )


def _dictionary_forms(token: Token) -> list[str]:
    endings = _changed_sound(token)
    if endings is None:
        return [token.base]
    stem = token.surface[:-1]
    return [stem + ending for ending in ENDINGS_OF_IKU.get(stem, endings)]
