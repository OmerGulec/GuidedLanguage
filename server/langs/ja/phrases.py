"""Set phrases (気がする, つまらない, もしかして): several tokens that JMdict lists as one word and
that a learner who knows the parts would not understand. Each is a word of its own, and its tokens
are then neither words nor grammar.

A phrase is found by the tokens it is made of, each by its lemma and part of speech, and by its
form for all but the last, which may inflect (気がしない). They are rules like the grammar's, so
that where a phrase and a form want the same token, the longer has it (006).
"""

from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from langs.ja.analyser import Analyser, Link, Token, is_kana, word
from langs.ja.content import rows
from langs.ja.dictionary import Entry
from langs.ja.grammar import Rule, Test

UNINFLECTED = "*"


def read_phrases(path: Path) -> dict[str, int]:
    """Each phrase as the dictionary writes it, with its JMdict entry."""
    return {phrase: int(entry) for entry, phrase in rows(path)}


def phrase_rules(
    phrases: Mapping[str, int], entries: Mapping[int, Entry], analyser: Analyser
) -> list[Rule]:
    return [
        phrase_rule(analyser.tokens(phrase), _entry(phrase, entries.get(id)))
        for phrase, id in phrases.items()
    ]


def _entry(phrase: str, entry: Entry | None) -> Entry:
    if entry is None or phrase not in (*entry.spellings, *entry.readings):
        raise ValueError(f"{phrase} is not its entry's")
    return entry


def phrase_rule(tokens: Sequence[Token], entry: Entry) -> Rule:
    last = len(tokens) - 1
    tests = (_test(token, inflects=i == last) for i, token in enumerate(tokens))
    return Rule(tuple(tests), (word(entry).id,))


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
