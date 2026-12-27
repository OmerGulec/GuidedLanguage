"""Finding words and grammar by how they are written, whatever form a word is in.

The lexicon that links the library's words needs JMdict's parts of speech, which a pack does not
keep. Here one word is told from another by what the analyser says of it instead: 帰る inflects as
かえった does, and 変える does not.
"""

import re
import threading
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence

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
# What stands around a form in how a lesson writes it: V-て, clause + N.
FRAME = re.compile(r"[A-Za-z+\s-]+")


# Two pairs of kana sound alike, so that who heard つづく may write つずく.
SAID_ALIKE = str.maketrans("ぢづ", "じず")


def filed(form: str) -> str:
    """How a form is looked up: kana by its sound, a spelling with kanji as written."""
    return hiragana(form).translate(SAID_ALIKE) if is_kana(form) else form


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

    def made_of(self, typed: str) -> list[str]:
        """What an inflected word, or a few words together, is made of, in the order it stands:
        手伝ってもらった is 手伝う, てもらう and た. Every word it may be where kana fits several.
        Nothing for kana that is not all accounted for, as a word half typed is not."""
        with self._reading:
            tokens = self._analyser.tokens(typed)
        forms = self._rules.find(tokens)
        in_forms = {i for form in forms for i in form.tokens if i not in form.words}

        found: list[tuple[int, Sequence[str]]] = []
        joined: set[int] = set()
        at = 0
        while at < len(tokens):
            end, words = self._word_from(tokens, at, in_forms)
            if words:
                found.append((tokens[at].start, words))
                if end > at + 1:
                    joined.update(range(at, end))
            elif at not in in_forms and is_kana(typed):
                return []
            at = end
        found += [(form.start, form.uses) for form in forms if joined.isdisjoint(form.tokens)]
        found.sort(key=lambda part: part[0])
        return list(dict.fromkeys(item for _, items in found for item in items))

    def _word_from(
        self, tokens: Sequence[Token], at: int, in_forms: set[int]
    ) -> tuple[int, list[str]]:
        """The word that starts at a token, and where it ends. A run the dictionary lists whole
        (自転車, 気がする) is one word, the longest there is, but in kana alone, where そうする
        would be 奏する."""
        for end in range(len(tokens), at + 1, -1):
            *head, last = tokens[at:end]
            written = "".join(token.surface for token in head) + last.base
            listed = [] if is_kana(written) else self._by_form.get(written, [])
            if words := self._best(listed):
                return end, words
        return at + 1, [] if at in in_forms else self._words_of(tokens[at])

    def _words_of(self, token: Token) -> list[str]:
        """The words a token may be: those written as its dictionary form is here, else as the
        analyser files it (会う for 会える)."""
        for forms in (_dictionary_forms(token), [token.lemma]):
            alike = [id for form in forms for id in self._by_form.get(filed(form), ())]
            found = [id for id in dict.fromkeys(alike) if self._may_be(id, token)]
            if found:
                return self._best(found)
        return []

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
        with self._reading:
            return self._analyser.tokens(form)[-1].conjugation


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
