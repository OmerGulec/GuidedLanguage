"""The learner's settings (You): the study day, daily amounts and how the reader looks."""

from collections.abc import Callable
from dataclasses import replace
from typing import Annotated, Literal
from zoneinfo import ZoneInfo, available_timezones

from fastapi import APIRouter, Depends
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from api.server import Server
from core.settings import Readings, Settings
from store.settings import read_settings, write_settings

HOURS_IN_DAY = 24
_DEFAULTS = Settings()

# The reading page's ink: what each word does (its role), what the learner knows, or black only.
# What the learner knows is underlined whichever is chosen.
type Colour = Literal["role", "knowledge", "off"]


def _zone(name: str) -> str:
    if name not in available_timezones():
        raise ValueError(f"unknown time zone {name}")
    return name


class LearnerSettings(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")
    zone: Annotated[str, AfterValidator(_zone)] = "UTC"
    day_start_hour: Annotated[int, Field(ge=0, lt=HOURS_IN_DAY)] = _DEFAULTS.day_start_hour
    new_budget: Annotated[int, Field(ge=0)] = _DEFAULTS.new_budget
    grammar_cap: Annotated[int, Field(ge=0)] = _DEFAULTS.grammar_cap
    chosen_per_day: Annotated[int, Field(ge=0)] = _DEFAULTS.chosen_per_day
    review_cap: Annotated[int, Field(ge=0)] = _DEFAULTS.review_cap
    # A tap is a lookup whichever is chosen.
    readings: Readings = _DEFAULTS.readings
    colour: Colour = "role"
    # A fine rule under each word of the reading page, where one word ends and the next begins.
    boundaries: bool = False


def in_zone(zone: str) -> str:
    """The settings an account made on a device in a time zone starts with, as they are stored: the
    zone alone, and the rest as the app has it. A name of a zone we lack is left out."""
    known = LearnerSettings(zone=zone) if zone in available_timezones() else LearnerSettings()
    return known.model_dump_json(exclude_unset=True)


def as_made(stored: str | None) -> bool:
    """Whether an account's settings are still those it was made with."""
    return stored is None or LearnerSettings.model_validate_json(stored).model_fields_set <= {
        "zone"
    }


def learner_settings(server: Server, account: int) -> LearnerSettings:
    stored = read_settings(server.db(), account)
    return LearnerSettings() if stored is None else LearnerSettings.model_validate_json(stored)


def core_settings(settings: LearnerSettings) -> Settings:
    return replace(
        Settings(),
        zone=ZoneInfo(settings.zone),
        day_start_hour=settings.day_start_hour,
        new_budget=settings.new_budget,
        grammar_cap=settings.grammar_cap,
        chosen_per_day=settings.chosen_per_day,
        review_cap=settings.review_cap,
        readings=settings.readings,
    )


def routes(server: Server, signed_in: Callable[..., int]) -> APIRouter:
    router = APIRouter(prefix="/api/settings")

    @router.get("")
    def get(account: Annotated[int, Depends(signed_in)]) -> LearnerSettings:
        return learner_settings(server, account)

    @router.put("")
    def put(body: LearnerSettings, account: Annotated[int, Depends(signed_in)]) -> LearnerSettings:
        write_settings(server.db(), account, body.model_dump_json())
        return body

    return router
