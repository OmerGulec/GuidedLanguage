"""Today (005): the day's work as numbered steps, with what is left and what is done."""

from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api.library import Library
from api.server import Server
from api.study import item_of, planned, sequence
from core.days import study_day
from core.plan import Situation


class Today(BaseModel):
    day: date
    # Left: steps of Reviews, items of New, passages to read.
    reviews: int
    new: int
    reading: int
    # Done today: cards learned on earlier days answered, and new items met.
    reviewed: int
    met: int


def routes(server: Server, library: Library, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/today")

    @router.get("")
    def today(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Today:
        day = planned(server, library, account, Situation(sound, keyboard))
        when = day.study_day

        return Today(
            day=when,
            reviews=len(sequence("reviews", day, library)),
            new=len({item_of(step, library) for step in sequence("new", day, library)}),
            reading=sum(len(passages) for passages in day.plan.passages.values()),
            reviewed=sum(
                held.learned < when and study_day(held.memory.last_review, day.settings) == when
                for held in day.state.cards.values()
            ),
            met=sum(study_day(at, day.settings) == when for at in day.state.introduced.values()),
        )

    return router
