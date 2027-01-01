"""Telling a learner whether what they typed is the word a sentence asks for (docs/typing.md), or
how a word is read (docs/today.md). What comes of it is an event like any answer, which the client
posts."""

import re
from collections.abc import Callable
from operator import itemgetter
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from api.library import Library
from api.word_pages import Gap, OtherWord, WordPage
from core.pack import Word
from langs.ja.analyser import is_kana
from langs.ja.lookup import Lookup
from langs.ja.typed import (
    AnotherWord,
    ReadAs,
    SameWord,
    Wanted,
    judge,
    judge_reading,
    sounds_so,
)
from store.texts import read_passage, read_ruby, read_word

NOT_FOUND = 404
LONGEST_TYPED = 100
# A spelling stands for another word than the one asked where the library has it so at least so
# many times, and for each of them at most once in so many for the word asked.
OFTEN = 20
SELDOM = 10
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


class ReadingTry(BaseModel):
    word: str
    spelling: Annotated[str, Field(min_length=1, max_length=LONGEST_TYPED)]
    typed: Annotated[str, Field(min_length=1, max_length=LONGEST_TYPED)]


# Usual: as the spelling is read nearly always, though it stands for another word then.
type Judgement = ReadAs | Literal["usual"]


class ReadSo(BaseModel):
    """How what was typed reads the word."""

    read: Judgement
    # How the spelling is read nearly always, where it was read so.
    usual: str | None = None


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

    @router.post("/reading")
    def reading(sent: ReadingTry) -> ReadSo:
        word = read_word(library.db(), sent.word)
        if word is None:
            raise HTTPException(NOT_FOUND, f"the dictionary has no {sent.word}")
        return read_as(sent.typed, word, sent.spelling, library, lookup)

    return router


def read_as(typed: str, word: Word, spelling: str, library: Library, lookup: Lookup) -> ReadSo:
    """A spelling read as it nearly always is, is no miss. Where the word asked is one that people
    write in kana, as あの is, though 彼の lists as it too, nobody could have read it otherwise."""
    judged = judge_reading(typed, word, spelling, lookup)
    if judged not in ("another", "wrong"):
        return ReadSo(read=judged)
    usual = _usual_reading(word, spelling, library, lookup)
    if usual is None or not sounds_so(typed, usual):
        return ReadSo(read=judged)
    in_kana = library.ranking.spellings.get(word.id, spelling) is None
    return ReadSo(read="usual", usual=usual) if in_kana else ReadSo(read="another")


def _usual_reading(word: Word, spelling: str, library: Library, lookup: Lookup) -> str | None:
    """How a spelling is read where it stands for another word than the one asked, as it nearly
    always does in the library; None where it does not. That may be a word with a particle: 彼の.
    Of the readings a dictionary lists, the first is the one most people give it."""

    def times(id: str, spelling: str | None) -> int:
        return library.written.get(id, {}).get(spelling, 0)

    others = [
        (times(other.id, spelling), other.readings[0])
        for other in lookup.words_written(spelling)
        if other.id != word.id
    ]
    before = lookup.before_particle(spelling)
    if before is not None and before.spelling is not None and word.id not in before.words:
        others.append((times(before.words[0], before.spelling), lookup.reading(spelling)))
    most, reading = max(others, key=itemgetter(0), default=(0, None))
    often = most >= OFTEN and times(word.id, spelling) * SELDOM <= most
    return reading if often else None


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
