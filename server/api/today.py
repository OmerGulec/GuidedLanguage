"""Today (005): the day's work as numbered steps, with what is left and what is done."""

from collections import Counter
from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api.library import Library
from api.server import Server
from api.study import Day, item_of, planned, sequence
from core.cards import SPELLING, Card
from core.days import study_day
from core.plan import Situation


class Today(BaseModel):
    day: date
    # Left: items of Lessons, steps of Reviews, items of New, words to read.
    lessons: int
    reviews: int
    new: int
    reading: int
    # Done today: pages read in Lessons, cards of items learned on earlier days answered and words
    # typed, and new items met, with the words first asked in another spelling.
    lessons_read: int
    reviewed: int
    met: int


def routes(server: Server, library: Library, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/today")

    @router.get("")
    def today(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Today:
        return today_of(planned(server, library, account, Situation(sound, keyboard)), library)

    return router


def today_of(day: Day, library: Library) -> Today:
    when = day.study_day
    pages = Counter(page.reason for page in day.state.taught.values() if page.day == when)
    return Today(
        day=when,
        lessons=len({item_of(step, library) for step in sequence("lessons", day, library)}),
        reviews=len(sequence("reviews", day, library)),
        new=len({item_of(step, library) for step in sequence("new", day, library)}),
        reading=day.plan.reading["reading"],
        lessons_read=pages["lesson"],
        reviewed=sum(
            study_day(held.asked, day.settings) == when and not day.first_asked_today(card)
            for card, held in day.state.cards.items()
        )
        + sum(study_day(typed.at, day.settings) == when for typed in day.state.typed.values()),
        met=pages["new"]
        + sum(
            Card.parse(card).rung == SPELLING and held.learned == when
            for card, held in day.state.cards.items()
        ),
    )
