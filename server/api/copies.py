"""A copy of a learner's answers, to keep somewhere else: every event as it is stored, and the
settings (005). `python -m api.restore` puts one back."""

from collections.abc import Callable
from dataclasses import asdict
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from pydantic import BaseModel, field_validator

from api.server import Server
from api.settings import LearnerSettings, learner_settings
from store.copies import last_copy, record_copy
from store.events import StoredEvent, count_answers, read_stored, readable
from store.settings import read_settings


class Copy(BaseModel):
    app: Literal["GuidedLanguage"] = "GuidedLanguage"
    saved: datetime
    # None where the learner never changed any.
    settings: LearnerSettings | None
    events: list[StoredEvent]

    @field_validator("events")
    @classmethod
    def _all_readable(cls, events: list[StoredEvent]) -> list[StoredEvent]:
        strange = next((event for event in events if not readable(event)), None)
        if strange is not None:
            raise ValueError(f"{strange.id} is no event this version of the app can read")
        return events


class AnswersKept(BaseModel):
    """What there is to save."""

    total: int
    brought_along: int
    last_copy: datetime | None


def routes(server: Server, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/answers")

    @router.get("")
    def get(account: Annotated[int, Depends(signed_in)]) -> AnswersKept:
        db = server.db()
        return AnswersKept(**asdict(count_answers(db, account)), last_copy=last_copy(db, account))

    @router.get("/copy", response_class=Response)
    def copy(account: Annotated[int, Depends(signed_in)]) -> Response:
        db, saved = server.db(), server.clock()
        chosen = None if read_settings(db, account) is None else learner_settings(server, account)
        content = Copy(saved=saved, settings=chosen, events=read_stored(db, account))
        record_copy(db, account, saved)
        name = f"guidedlanguage-{saved:%Y-%m-%d}.json"
        return Response(
            content.model_dump_json(),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{name}"'},
        )

    return router
