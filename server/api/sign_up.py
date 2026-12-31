"""Making an account on the first screen (docs/start.md). Whoever can open the app can make one, and
an account sees nothing of another."""

from typing import Annotated, Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel, ConfigDict, Field

from api.server import Server
from api.session import keep_signed_in
from api.settings import in_zone
from store.accounts import create_account, open_session


class NewAccount(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    email: Annotated[str, Field(pattern=r"^\s*[^\s@]+@[^\s@]+\s*$")]
    password: Annotated[str, Field(min_length=1)]
    # The time zone of the learner's device, by which their days begin.
    zone: str


class SignedUp(BaseModel):
    # taken: the email has an account here already, and nothing was made.
    outcome: Literal["made", "taken"]


def routes(server: Server) -> APIRouter:
    router = APIRouter(prefix="/api/account")

    @router.post("")
    def sign_up(body: NewAccount, response: Response) -> SignedUp:
        """An account made is signed in to at once."""
        db, now = server.db(), server.clock()
        account = create_account(db, body.email, body.password, now, in_zone(body.zone))
        if account is None:
            return SignedUp(outcome="taken")
        keep_signed_in(response, open_session(db, account, now), server)
        return SignedUp(outcome="made")

    return router
