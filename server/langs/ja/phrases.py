"""Set phrases (気がする, つまらない, もしかして): several tokens that JMdict lists as one word and
that a learner who knows the parts would not understand. Each is a word of its own, and its tokens
are then neither words nor grammar.

A phrase is found by the tokens it is made of, each by its lemma, part of speech and form; only a
last one listed in its dictionary form may inflect (気がしない). They are rules like the grammar's,
so that where a phrase and a form want the same token, the longer has it (006).
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from langs.ja.analyser import Analyser, Link, is_kana, word
from langs.ja.content import rows
from langs.ja.dictionary import Entry
from langs.ja.grammar import Rule, Test
from langs.ja.tokens import Token

UNINFLECTED = "*"
# How a phrase that may be found in other forms too ends in the list: 気がする, ごめんなさい.
INFLECTING = ("終止形", "命令形")
OPENS = "^"


@dataclass(frozen=True, slots=True)
class Phrase:
    # As the dictionary writes it, and its JMdict entry.
    text: str
    entry: int
    # Where it must stand, where the same words also mean what they say. At the start of a clause:
    # ところが is "but" there, and a place elsewhere. Before one of these marks: それに、 is
    # "besides", and それに触る touches that.
    opens: bool = False
    followed_by: frozenset[str] = frozenset()


def read_phrases(path: Path) -> list[Phrase]:
    return [_phrase(int(entry), text, "".join(place)) for entry, text, *place in rows(path)]


def _phrase(entry: int, text: str, place: str) -> Phrase:
    return Phrase(text, entry, OPENS in place, frozenset(place.removeprefix(OPENS)))


def phrase_rules(
    phrases: Iterable[Phrase], entries: Mapping[int, Entry], analyser: Analyser
) -> list[Rule]:
    return [
        phrase_rule(
            analyser.tokens(phrase.text),
            _entry(phrase.text, entries.get(phrase.entry)),
            phrase.opens,
            phrase.followed_by,
        )
        for phrase in phrases
    ]


def _entry(phrase: str, entry: Entry | None) -> Entry:
    if entry is None or phrase not in (*entry.spellings, *entry.readings):
        raise ValueError(f"{phrase} is not its entry's")
    return entry


def phrase_rule(
    tokens: Sequence[Token],
    entry: Entry,
    opens: bool = False,
    followed_by: frozenset[str] = frozenset(),
) -> Rule:
    tests = [_test(token, inflects=False) for token in tokens[:-1]]
    tests.append(_test(tokens[-1], inflects=_may_inflect(tokens[-1])))
    if followed_by:
        tests.append(Test(followed_by, True, (), "condition"))
    return Rule(tuple(tests), (word(entry).id,), opens=opens)


def _may_inflect(token: Token) -> bool:
    """Whether the last token of a phrase may stand in another form than it is listed in: 気がする
    may, but なぜなら, whose なら is a form of だ, is no なぜだ."""
    return token.inflection.startswith(INFLECTING)


def _test(token: Token, inflects: bool) -> Test:
    tags = [(token.part_of_speech,)]
    if not inflects and token.inflection != UNINFLECTED:
        tags.append((token.inflection.split("-")[0],))
    return Test(frozenset({token.lemma}), True, tuple(tags), "form")


def phrase_link(tokens: Iterable[Token], entry: Entry) -> Link:
    """A phrase where it stands, in the dictionary's spelling nearest to how it is written."""
    *head, last = tokens
    written = "".join(token.surface for token in head) + last.base
    item = word(entry).id
    if is_kana(written) or not entry.spellings:
        return Link(item, entry.readings[0], True)
    return Link(item, written if written in entry.spellings else entry.spellings[0], False)
