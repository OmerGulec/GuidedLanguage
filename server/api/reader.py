"""The reader (v1, Library): the best next passage, read on past the day's amount (009, 013).

The client shows the passage with everything a tap needs, posts lookups, misses and the passage
read as events, and asks for the next.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api.library import Library, PassageView, passage_view
from api.server import Server
from api.study import planned
from core.plan import Situation, next_passages


class Reading(BaseModel):
    # None once every passage that may be shown has been read.
    passage: PassageView | None
    # Passages left in the day's reading, the one shown included.
    left: int


def routes(server: Server, library: Library, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/reader")

    @router.get("/next")
    def next_passage(
        account: Annotated[int, Depends(signed_in)], sound: bool = False, keyboard: bool = False
    ) -> Reading:
        day = planned(server, library, account, Situation(sound, keyboard))
        read = day.state.read["reading"].keys()
        found = next_passages(day.unknown, library.pack, read, library.eligible, 1)

        view = None if not found else passage_view(library, found[0], day.viewer, None)
        return Reading(passage=view, left=len(day.plan.passages["reading"]))

    return router
