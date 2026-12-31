"""Words a learner knows already, pasted as a list (014, docs/start.md): what each line means, and
the lists pasted before. Its words are marked known by events like any other, which the client
posts under the ids given here."""

from collections.abc import Callable
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from api.entries import Index, Shelf, WordRow
from api.events import ORIGIN
from api.library import Library
from api.server import Server
from api.settings import core_settings, learner_settings
from api.standing import Standings
from core.cards import Card
from core.days import study_day
from core.events import Event, Retracted
from core.state import State
from langs.ja.wordlist import WordLists
from store.events import append
from store.word_lists import WordList, mark_id, new_list, read_lists


class Pasted(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    text: str


class MayBe(BaseModel):
    """A word a line may mean."""

    row: WordRow
    # Whether the learner met it here or brought it along before, so that it is not marked again.
    yours: bool


class LineRead(BaseModel):
    typed: str
    # The word it is taken for first, then any other it may well mean.
    words: list[MayBe]


class ListRead(BaseModel):
    kind: Literal["read"] = "read"
    # What the ids of the events that mark its words known start with; a slash and the word follow.
    id: str
    lines: list[LineRead]
    # Lines that mean no word of the dictionary, and those that say a word again.
    missing: list[str]
    twice: list[str]
    # How many lines there were past the most that are read of one list.
    left_over: int


class NoJapanese(BaseModel):
    kind: Literal["no japanese"] = "no japanese"


type Outcome = Annotated[ListRead | NoJapanese, Field(discriminator="kind")]


class PastedBefore(BaseModel):
    """A list whose words count as known."""

    id: str
    day: date
    words: int
    # Those no question has asked yet, which are new again once the list is taken back.
    unasked: int


def routes(
    server: Server, library: Library, listed: Index, signed_in: Callable[..., int]
) -> APIRouter:
    router = APIRouter(prefix="/api/word-lists")
    lists = WordLists(
        listed.lookup, listed.meanings, library.ranking.frequency, library.ranking.spellings
    )

    def state_of(account: int) -> State:
        return server.learners.state(account, core_settings(learner_settings(server, account)))

    def lists_of(account: int, state: State) -> list[tuple[WordList, list[str]]]:
        """An account's lists, each with its words that no question has asked yet."""
        asked = {item for card in state.cards for item in Card.parse(card).items}
        return [
            (one, [word for word in one.words if word in state.marks and word not in asked])
            for one in read_lists(server.db(), account)
        ]

    @router.get("")
    def pasted_before(account: Annotated[int, Depends(signed_in)]) -> list[PastedBefore]:
        settings = core_settings(learner_settings(server, account))
        return [
            PastedBefore(
                id=one.id,
                day=study_day(one.at, settings),
                words=len(one.words),
                unasked=len(unasked),
            )
            for one, unasked in lists_of(account, state_of(account))
        ]

    @router.post("/read")
    def read(pasted: Pasted, account: Annotated[int, Depends(signed_in)]) -> Outcome:
        """What a list says. Nothing is kept of it."""
        found = lists.read(pasted.text)
        if found is None:
            return NoJapanese()
        settings = core_settings(learner_settings(server, account))
        state = server.learners.state(account, settings)
        shelf = Shelf(library, listed, Standings(state, library.ranking, settings, server.clock()))
        return ListRead(
            id=new_list(),
            lines=[
                LineRead(typed=line.typed, words=[_may_be(word, shelf) for word in line.words])
                for line in found.found
            ],
            missing=found.missing,
            twice=found.twice,
            left_over=found.left_over,
        )

    @router.delete("/{id:path}", status_code=status.HTTP_204_NO_CONTENT)
    def take_back(id: str, account: Annotated[int, Depends(signed_in)]) -> None:
        """Its words that no question has asked yet are new again."""
        every = {one.id: unasked for one, unasked in lists_of(account, state_of(account))}
        if id not in every:
            raise HTTPException(status.HTTP_404_NOT_FOUND)
        now = server.clock()
        marks = [mark_id(id, word) for word in every[id]]
        undone = [Event(f"taken-back/{mark}", now, ORIGIN, Retracted(mark)) for mark in marks]
        append(server.db(), account, undone, now)

    return router


def _may_be(word: str, shelf: Shelf) -> MayBe:
    standings = shelf.standings
    if standings.met(word) or standings.ignores(word):
        return MayBe(row=shelf.word_row(word), yours=True)
    return MayBe(row=_as_asked(word, shelf), yours=False)


def _as_asked(word: str, shelf: Shelf) -> WordRow:
    """As the library mostly writes it, which is how a word marked known without its spelling is
    asked (013): それ, though New begins it as 其れ."""
    row, spelling = shelf.word_row(word), shelf.library.ranking.spellings.get(word)
    kana = row.reading or row.written
    if spelling is None:
        return row.model_copy(update={"written": kana, "reading": None})
    return row.model_copy(update={"written": spelling, "reading": kana})
