"""Kanji that write two words, told apart by the words around them: お腹が空く is すく and 穴が空く
あく, where the analyser reads both one way.

The rules are in `content/ja/homographs.tsv`, whose head says how they are written. What has a
number in it (何時, 一行) is told apart as it is for its printed reading
(langs/ja/number_contexts.py)."""

from collections import defaultdict
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from langs.ja.alignment import shared_start
from langs.ja.content import rows
from langs.ja.number_contexts import SETTLED_WHOLE
from langs.ja.tokens import PARTICLE, SYMBOL, Token

NOT = "not "
ANY = "*"
TAG = ":"
ENDING = "〜"

FULL_STOP = "句点"
CLAUSE_END = "接続助詞"
SUBJECT = frozenset({"が", "は", "も"})
OBJECT = frozenset({"を"})
OF, TO = "の", "に"
# How far what is near a word stands, and what is said right after it, in tokens.
NEAR, SOON = 8, 4


@dataclass(frozen=True, slots=True)
class Named:
    """The tokens a condition names: by lemma or as written, by how they end, or by tag."""

    words: frozenset[str]
    endings: tuple[str, ...]
    tags: frozenset[str]
    anything: bool

    def __contains__(self, token: object) -> bool:
        assert isinstance(token, Token)
        return (
            self.anything
            or not self.words.isdisjoint((token.lemma, token.surface))
            or token.surface.endswith(self.endings)
            or not self.tags.isdisjoint((token.part_of_speech, token.subtype))
        )


@dataclass(frozen=True, slots=True)
class Here:
    """A token where it stands, and the others of its text."""

    token: Token
    before: Sequence[Token]
    after: Sequence[Token]


def _behind(here: Here, named: Named) -> bool:
    joined = bool(here.before) and here.before[-1].end == here.token.start
    return joined and here.before[-1] in named


def _before(here: Here, named: Named) -> bool:
    joined = bool(here.after) and here.after[0].start == here.token.end
    return joined and here.after[0] in named


def _of(here: Here, named: Named) -> bool:
    return _behind_marked(here, named, OF)


def _to(here: Here, named: Named) -> bool:
    return _behind_marked(here, named, TO)


def _behind_marked(here: Here, named: Named, particle: str) -> bool:
    before = here.before
    return len(before) > 1 and before[-1].surface == particle and before[-2] in named


def _then(here: Here, named: Named) -> bool:
    after = here.after
    return len(after) > 1 and after[0].part_of_speech == PARTICLE and after[1] in named


def _soon(here: Here, named: Named) -> bool:
    return any(token in named for token in _until_stop(here.after[:SOON]))


def _near(here: Here, named: Named) -> bool:
    around = (*_until_stop(here.before[::-1]), *_until_stop(here.after))
    return any(token in named for token in around)


def _subject(here: Here, named: Named) -> bool:
    """Said of these: marked as what the clause is about, or right before with no particle."""
    if _behind(here, named):
        return True
    for noun, particle in _marked(here.before):
        if particle.lemma in OBJECT:
            return False
        if particle.lemma in SUBJECT:
            return noun in named
    return False


def _object(here: Here, named: Named) -> bool:
    return any(noun in named for noun, particle in _marked(here.before) if particle.lemma in OBJECT)


def _until_stop(tokens: Sequence[Token]) -> Iterator[Token]:
    for token in tokens[:NEAR]:
        if token.subtype == FULL_STOP:
            return
        yield token


def _marked(clause: Sequence[Token]) -> Iterator[tuple[Token, Token]]:
    """The words a clause marks with a particle, each with it, the last first."""
    for n in range(len(clause) - 1, 0, -1):
        token = clause[n]
        if token.part_of_speech == SYMBOL or token.subtype == CLAUSE_END:
            return
        if token.part_of_speech == PARTICLE:
            yield clause[n - 1], token


PLACES: Mapping[str, Callable[[Here, Named], bool]] = {
    "behind": _behind,
    "before": _before,
    "of": _of,
    "to": _to,
    "then": _then,
    "soon": _soon,
    "near": _near,
    "subject": _subject,
    "object": _object,
}


@dataclass(frozen=True, slots=True)
class Condition:
    place: str
    named: Named
    holds: bool

    def met(self, here: Here) -> bool:
        return PLACES[self.place](here, self.named) == self.holds


@dataclass(frozen=True, slots=True)
class Rule:
    kana: str
    # What it sounds like where it stands, if that is another: the じま of 石垣島.
    heard: str
    conditions: tuple[Condition, ...]


@dataclass(frozen=True, slots=True)
class Homographs:
    """The rules for each word as written and as the analyser reads it, tried in their order."""

    rules: Mapping[tuple[str, str], Sequence[Rule]] = field(
        default_factory=dict[tuple[str, str], list[Rule]]
    )

    def told_apart(self, tokens: Sequence[Token]) -> list[Token]:
        """The tokens, each written like another word read as the one it is there."""
        found: list[Token] = []
        for index, token in enumerate(tokens):
            found.append(self._settled(Here(token, found, tokens[index + 1 :])))
        return found

    def _settled(self, here: Here) -> Token:
        token = here.token
        if (settle := SETTLED_WHOLE.get(token.surface)) is not None:
            kana = settle(here.before, here.after)
            return token if kana is None else _read_as(token, kana)
        rules = self.rules.get((token.base, token.reading), ())
        rule = next((r for r in rules if all(c.met(here) for c in r.conditions)), None)
        if rule is None:
            return token
        read = _read_as(token, rule.kana)
        return replace(read, surface_reading=rule.heard) if rule.heard else read


NO_HOMOGRAPHS = Homographs()


def read_homographs(path: Path) -> Homographs:
    rules: defaultdict[tuple[str, str], list[Rule]] = defaultdict(list)
    for word, analysed, meant, *where in rows(path):
        kana, _, heard = meant.partition("/")
        rules[word, analysed].append(Rule(kana, heard, tuple(map(_condition, where))))
    return Homographs(dict(rules))


def _condition(written: str) -> Condition:
    place, _, names = written.partition(": ")
    holds = not place.startswith(NOT)
    place = place.removeprefix(NOT)
    if place not in PLACES or not names:
        raise ValueError(f"{written}: no such condition")
    return Condition(place, _named(names.split()), holds)


def _named(names: Sequence[str]) -> Named:
    tags = frozenset(name.removeprefix(TAG) for name in names if name.startswith(TAG))
    endings = tuple(name.removeprefix(ENDING) for name in names if name.startswith(ENDING))
    return Named(frozenset(names), endings, tags, ANY in names)


def _read_as(token: Token, kana: str) -> Token:
    """The token as the word written alike whose dictionary form is read so: 空いた, あいた as 空く
    あく, is すいた as すく."""
    ending = shared_start(token.reading[::-1], kana[::-1])
    old, new = token.reading[: len(token.reading) - ending], kana[: len(kana) - ending]

    def reread(reading: str) -> str:
        return new + reading.removeprefix(old) if reading.startswith(old) else reading

    return replace(
        token,
        reading=kana,
        written_reading=reread(token.written_reading),
        surface_reading=reread(token.surface_reading),
    )
