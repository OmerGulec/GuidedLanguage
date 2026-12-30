"""Receiving learning events from the client (013)."""

from collections.abc import Callable
from datetime import timedelta
from typing import Annotated, Literal, assert_never

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from api.server import Server
from core import events as core
from core.events import Modality
from store.events import append

ORIGIN = "ours"
# Clocks drift; an instant further ahead than this is a wrong clock, not a fast answer.
LARGEST_LEAD = timedelta(minutes=1)
# What a learner types of a word they add: the sentence it was met in, and where that is from.
LONGEST_SENTENCE = 200
LONGEST_SOURCE = 100


class _Payload(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)


class Introduced(_Payload):
    kind: Literal["introduced"]
    item: str
    reason: Literal["new", "reteach", "explanation", "lesson"]
    passage: str | None = None


class Reviewed(_Payload):
    kind: Literal["reviewed"]
    card: str
    passed: bool
    method: Literal["self", "typed", "choice"]
    answer: str | None = None
    passage: str | None = None


class LookedUp(_Payload):
    kind: Literal["looked-up"]
    item: str
    passage: str
    surface: str
    context: str
    spelling: str | None = core.NOT_TOLD


class Read(_Payload):
    kind: Literal["read"]
    passage: str
    modality: Modality
    text: str | None = None


class Exercised(_Payload):
    kind: Literal["exercised"]
    exercise: Literal["question"]
    passage: str
    passed: bool
    # The items a wrong answer misread; those a right one held.
    items: list[str]
    answer: str | None = None


class Missed(_Payload):
    kind: Literal["missed"]
    item: str
    passage: str
    surface: str
    context: str
    spelling: str | None = core.NOT_TOLD


class Skipped(_Payload):
    kind: Literal["skipped"]
    text: str
    reason: Literal["another", "reads-wrong"]


class Chosen(_Payload):
    kind: Literal["chosen"]
    item: str
    passage: str | None = None
    spelling: str | None = core.NOT_TOLD
    sentence: Annotated[str | None, Field(max_length=LONGEST_SENTENCE)] = None
    meaning: str | None = None
    source: Annotated[str | None, Field(max_length=LONGEST_SOURCE)] = None


class Unchosen(_Payload):
    kind: Literal["unchosen"]
    item: str


class Marked(_Payload):
    kind: Literal["marked"]
    item: str
    status: Literal["known", "ignored", "unknown"]
    # lesson: said in Lessons in place of reading the lesson (014).
    reason: Literal["hand", "lesson"] = "hand"
    spelling: str | None = core.NOT_TOLD


class Retracted(_Payload):
    kind: Literal["retracted"]
    event: str


type Payload = Annotated[
    Introduced
    | Reviewed
    | LookedUp
    | Read
    | Exercised
    | Missed
    | Skipped
    | Chosen
    | Unchosen
    | Marked
    | Retracted,
    Field(discriminator="kind"),
]


class Event(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    id: str
    # JSON carries instants as text, which strict mode alone would refuse.
    at: Annotated[AwareDatetime, Field(strict=False)]
    payload: Payload


class Received(BaseModel):
    added: int
    # Events whose instant is ahead of the server's clock: not kept, so the client can fix them.
    refused: list[str]


def routes(server: Server, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/events")

    @router.post("")
    def receive(events: list[Event], account: Annotated[int, Depends(signed_in)]) -> Received:
        now = server.clock()
        ahead = {e.id for e in events if e.at > now + LARGEST_LEAD}
        kept = [
            core.Event(e.id, e.at, ORIGIN, _payload(e.payload)) for e in events if e.id not in ahead
        ]
        return Received(added=append(server.db(), account, kept, now), refused=sorted(ahead))

    return router


def _payload(
    payload: Introduced
    | Reviewed
    | LookedUp
    | Read
    | Exercised
    | Missed
    | Skipped
    | Chosen
    | Unchosen
    | Marked
    | Retracted,
) -> core.Payload:
    match payload:
        case Introduced(item=item, reason=reason, passage=passage):
            return core.Introduced(item, reason, passage)
        case Reviewed(card=card, passed=passed, method=method, answer=answer, passage=passage):
            return core.Reviewed(card, passed, method, answer, passage)
        case LookedUp(
            item=item, passage=passage, surface=surface, context=context, spelling=spelling
        ):
            return core.LookedUp(item, passage, surface, context, spelling)
        case Read(passage=passage, modality=modality, text=text):
            return core.Read(passage, modality, text)
        case Exercised(
            exercise=exercise, passage=passage, passed=passed, items=items, answer=answer
        ):
            return core.Exercised(passage, exercise, passed, tuple(items), answer)
        case Missed(
            item=item, passage=passage, surface=surface, context=context, spelling=spelling
        ):
            return core.Missed(item, passage, surface, context, spelling)
        case Skipped(text=text, reason=reason):
            return core.Skipped(text, reason)
        case Chosen(item=item) as said:
            return core.Chosen(
                item, said.passage, said.spelling, said.sentence, said.meaning, said.source
            )
        case Unchosen(item=item):
            return core.Unchosen(item)
        case Marked(item=item, status=status, reason=reason, spelling=spelling):
            return core.Marked(item, status, reason, spelling)
        case Retracted(event=event):
            return core.Retracted(event)
        case _:
            assert_never(payload)
