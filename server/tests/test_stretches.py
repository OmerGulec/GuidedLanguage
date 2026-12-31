from dataclasses import replace

import numpy as np

from core.pack import Column
from core.stretches import Stretch, longest_stretches
from core.unknowns import unknowns
from tests.packs import pack_of

KNOWN = Column("known", None)
OTHER = Column("other", None)
ALSO = Column("also", None)
NEW = Column("new", None)
NEWER = Column("newer", None)
FORM = Column("form", None)


def longest(*passages: tuple[Column, ...], value: dict[Column, float]) -> list[Stretch]:
    pack = pack_of(*passages, grammar={"form"}, texts=[range(len(passages))])
    values = np.array([value.get(c, 1.0) for c in pack.columns])
    return longest_stretches(values, unknowns(values, pack), pack)


def test_a_sentence_with_two_unknowns_breaks_the_stretch() -> None:
    plain = (KNOWN, OTHER, ALSO)
    hard = (NEW, NEWER, KNOWN)
    found = longest(plain, plain, hard, plain, plain, plain, value={NEW: 0.0, NEWER: 0.0})

    assert found == [Stretch(0, 3, 5, 3)]


def test_unknown_words_beyond_one_in_twenty_end_the_stretch() -> None:
    plain = tuple(Column(f"w{i}", None) for i in range(4))
    one_new = (*plain[:3], NEW)
    found = longest(one_new, plain, plain, plain, value={NEW: 0.0})

    assert found == [Stretch(0, 1, 3, 3)]
    assert longest(one_new, value={NEW: 0.0}) == []


def test_short_sentences_neither_break_nor_lengthen_a_stretch() -> None:
    plain = (KNOWN, OTHER, ALSO)
    found = longest(plain, (NEW, NEWER), plain, value={NEW: 0.0, NEWER: 0.0})

    assert found == [Stretch(0, 0, 2, 2)]


def test_lines_read_before_in_the_text_neither_break_nor_lengthen_a_stretch() -> None:
    plain = (KNOWN, OTHER, ALSO)
    forgotten = (NEW, NEWER, KNOWN)
    pack = pack_of(plain, forgotten, plain, plain, texts=[range(4), range(4)])
    values = np.array([0.0 if c in (NEW, NEWER) else 1.0 for c in pack.columns])

    found = longest_stretches(values, unknowns(values, pack), pack, {"t0": {"p1", "p3"}})

    assert found == [Stretch(0, 0, 2, 2), Stretch(1, 2, 3, 2)]


def test_a_line_said_again_lengthens_a_stretch_once() -> None:
    plain, hard = (KNOWN, OTHER, ALSO), (NEW, NEWER, KNOWN)
    pack = pack_of(plain, plain, hard, texts=[(0, 0, 1, 0), (0, 0, 2, 0, 0, 1, 1)])
    values = np.array([0.0 if c in (NEW, NEWER) else 1.0 for c in pack.columns])

    found = longest_stretches(values, unknowns(values, pack), pack)

    assert found == [Stretch(0, 0, 2, 2), Stretch(1, 3, 5, 2)]


def test_a_form_with_two_possible_uses_is_one_word_of_a_sentences_three() -> None:
    plain = (KNOWN, OTHER, ALSO)
    two_uses = (FORM, Column("form.other", None), NEW)
    pack = pack_of(plain, two_uses, plain, grammar={"form", "form.other"}, texts=[range(3)])
    # The page marks two words in the middle line: the form, and the new word.
    marked = replace(pack, passage_words=np.array([3, 2, 3], dtype=np.int32))
    values = np.array([0.0 if c in two_uses else 1.0 for c in pack.columns])

    assert longest_stretches(values, unknowns(values, marked), marked) == [Stretch(0, 0, 2, 2)]


def test_grammar_stays_out_of_the_share_known() -> None:
    plain = tuple(Column(f"w{i}", None) for i in range(4))
    with_form = (*plain[:3], FORM)
    found = longest(plain, with_form, plain, value={FORM: 0.0})

    assert found == [Stretch(0, 0, 2, 3)]


def test_a_text_with_nothing_readable_has_no_stretch() -> None:
    assert longest((NEW, NEWER, KNOWN), value={NEW: 0.0, NEWER: 0.0}) == []
