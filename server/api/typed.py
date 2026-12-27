"""Telling a learner whether what they typed into a sentence is the word it asks for
(docs/typing.md). What comes of it is an event like any answer, which the client posts."""

import re
from collections.abc import Callable, Iterable
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from api.library import Library
from api.word_pages import Gap, OtherWord, WordPage
from core.cards import CLOZE, Card
from core.events import Event, Retracted, Reviewed
from langs.ja.analyser import is_kana
from langs.ja.lookup import Lookup
from langs.ja.typed import AnotherWord, SameWord, Wanted, judge
from store.texts import read_passage, read_ruby

NOT_FOUND = 404
LONGEST_TYPED = 100
# The kana a word ends in after its kanji.
OKURIGANA = re.compile(r"(?<=[^ぁ-ゖ])[ぁ-ゖ]+$")
SENTENCE_END = re.compile(r"(?<=[.!?])(?<!Mr\.)(?<!Mrs\.)(?<!Ms\.)\s+")
# One kana is in too much else to say that a line names a word.
SHORTEST_NAMED = 2


class Try(BaseModel):
    word: str
    typed: Annotated[str, Field(min_length=1, max_length=LONGEST_TYPED)]


class Right(BaseModel):
    kind: Literal["right"] = "right"
    # Whether it is as the sentence has it, and no other form of the word.
    as_asked: bool


class Another(BaseModel):
    """Some other word, which may fit as well."""

    kind: Literal["another"] = "another"
    # Why it is wrong here, where its page says so, without what gives the word away.
    why: str | None
    # How the word wanted starts; None where that would be all of it.
    starts: str | None


type Judged = Annotated[Right | Another, Field(discriminator="kind")]


def routes(library: Library, lookup: Lookup, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/study", dependencies=[Depends(signed_in)])

    @router.post("/typed")
    def typed(sent: Try) -> Judged:
        page = library.word_pages.by_word.get(sent.word)
        if page is None or page.gap is None:
            raise HTTPException(NOT_FOUND, f"{sent.word} has no sentence to be typed into")
        match judge(sent.typed, _wanted(page, page.gap, library), lookup):
            case SameWord(as_asked=as_asked):
                return Right(as_asked=as_asked)
            case AnotherWord(other=other, starts=starts):
                why = None if other is None else untold(page.gap.others[other], page, page.gap)
                return Another(why=why, starts=starts)

    return router


def _wanted(page: WordPage, gap: Gap, library: Library) -> Wanted:
    return Wanted(
        word=page.id,
        written=gap.answer,
        read=_read_there(gap, library),
        others=[other.form for other in gap.others],
    )


def _read_there(gap: Gap, library: Library) -> str:
    """The word left out as it is read in its sentence."""
    passage = read_passage(library.db(), gap.passage)
    assert passage is not None, f"the pack lacks {gap.passage}, whose word was asked"
    read, at = "", gap.start
    for ruby in read_ruby(library.db(), gap.passage):
        if at <= ruby.start and ruby.end <= gap.end:
            read += passage.text[at : ruby.start] + ruby.kana
            at = ruby.end
    return read + passage.text[at : gap.end]


def untold(other: OtherWord, page: WordPage, gap: Gap) -> str | None:
    """What the page says of a wrong word while the right one is still asked: its sentences that
    don't name it, if any."""
    if other.why is None:
        return None
    # 起こす names itself in 起こして too, as far as that is not in the 起きて that was typed.
    kanji = len(OKURIGANA.sub("", page.word))
    stems = (page.word[:end] for end in range(kanji, len(page.word)))
    stem = next((stem for stem in stems if stem not in other.form), page.word)
    names = {page.word, page.reading, gap.answer, stem}
    named = [name for name in names if len(name) >= SHORTEST_NAMED or not is_kana(name)]
    told = [s for s in SENTENCE_END.split(other.why) if not any(name in s for name in named)]
    return " ".join(told) or None


def at_first_try(events: Iterable[Event]) -> list[bool]:
    """Whether each word typed so far was right at the first try, in the order they were asked.
    Once 95 of the first 100 are, the question catches nothing and goes (docs/typing.md)."""
    events = sorted(events, key=lambda event: (event.at, event.id))
    undone = {e.payload.event for e in events if isinstance(e.payload, Retracted)}
    answers = [e.payload for e in events if e.id not in undone and isinstance(e.payload, Reviewed)]
    return [
        answer.passed and answer.answer is not None and "\n" not in answer.answer
        for answer in answers
        if answer.method == "typed" and Card.parse(answer.card).rung == CLOZE
    ]
