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
from itertools import chain

from core.pack import Word
from langs.ja.analyser import Analyser, hiragana, is_kana
from langs.ja.grammar import Grammar
from langs.ja.tokens import Token

GODAN = "五段"
UNINFLECTED = "*"
# How a godan verb's sound changes before て and た, and the endings that change so: よんで is 読む
# or 呼ぶ. The analyser settles on one of them.
SOUND_CHANGES = {"促音便": "うつる", "撥音便": "むぶぬ"}
# 行く alone among the verbs in く says いった, which in kanji may also be 行う.
ENDINGS_OF_IKU = {"い": "うつるく", "行": "うく"}
# What a verb's or an adjective's dictionary form ends in, and what is said in its place.
DICTIONARY_ENDINGS = frozenset("うくぐすつぬぶむるい")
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
# What stands around a form in how a lesson writes it: V-て, clause + N.
FRAME = re.compile(r"[A-Za-z+\s-]+")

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

    def holding(self, typed: str) -> Iterator[str]:
        """The words and forms it is part of."""
        part = filed(typed)
        return (id for id, forms in self._forms if part in forms)

    def parts(self, typed: str) -> list[Part]:
        """What an inflected word, or a few words together, is made of, in the order it stands:
        手伝ってもらった is 手伝う, てもらう and た. Nothing where something in it is no word or
        form listed here, such as a name or a word half typed."""
        if is_kana(typed):
            if inflected := self._inflected(typed):
                return inflected
            # A word, or the start of one, comes apart into others by chance alone.
            if any(self.holding(typed)):
                return []
        return self._parts(self._tokens(typed))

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
        forms = self._rules.find(tokens)
        in_forms = {i for form in forms for i in form.tokens if i not in form.words}

        found: list[tuple[int, Part]] = []
        joined: set[int] = set()
        at = 0
        while at < len(tokens):
            end, words = self._word_from(tokens, at, in_forms)
            if words:
                found.append((tokens[at].start, Part(words, True)))
                if end > at + 1:
                    joined.update(range(at, end))
            elif at not in in_forms:
                return []
            at = end
        found += [
            (form.start, Part(form.uses, False)) for form in forms if joined.isdisjoint(form.tokens)
        ]
        found.sort(key=lambda part: part[0])
        return [part for _, part in found]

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
            found = [id for id in dict.fromkeys(alike) if self._may_be(id, token)]
            if found:
                return self._best(self._filed_under(token, found) or found)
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
