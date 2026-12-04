"""Readings printed over kanji, chosen by the learner's readings setting (v1, Library): none, over
words not yet known, or over every word written in kanji."""

from collections.abc import Callable, Iterable
from typing import assert_never

from pydantic import BaseModel

from api.settings import Readings
from core.pack import Column
from store import texts


class Ruby(BaseModel):
    start: int
    end: int
    kana: str


class Printed(BaseModel):
    """Text with the readings printed over its kanji."""

    text: str
    ruby: list[Ruby]


def chosen(
    found: Iterable[texts.Ruby], readings: Readings, known: Callable[[Column], bool]
) -> list[Ruby]:
    """The ruby a learner sees. Names and numbers belong to no word and are never learned, so
    their readings count as not yet known."""
    match readings:
        case "off":
            shown: list[texts.Ruby] = []
        case "unknown":
            shown = [r for r in found if r.word is None or not known(r.word)]
        case "kanji":
            shown = list(found)
        case _:
            assert_never(readings)
    return [Ruby(start=r.start, end=r.end, kana=r.kana) for r in shown]
