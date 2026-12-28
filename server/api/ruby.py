"""Readings printed over kanji, chosen by the learner's readings setting (v1, Library): none, over
words not yet known, or over every word written in kanji."""

from collections.abc import Callable, Iterable, Sequence
from typing import assert_never

from pydantic import BaseModel

from core.pack import Column
from core.settings import Readings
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
    found: Iterable[texts.Ruby],
    readings: Readings,
    known: Callable[[Column], bool],
    names: Sequence[texts.Name] = (),
) -> list[Ruby]:
    """The ruby a learner sees. Names and numbers belong to no word and are never learned, so
    their readings count as not yet known; and a name's reading is printed whatever the setting,
    since a name counts as known only because its reading is shown (013)."""

    def named(ruby: texts.Ruby) -> bool:
        return any(name.start <= ruby.start and ruby.end <= name.end for name in names)

    match readings:
        case "off":
            shown: list[texts.Ruby] = [r for r in found if named(r)]
        case "unknown":
            shown = [r for r in found if r.word is None or not known(r.word)]
        case "kanji":
            shown = list(found)
        case _:
            assert_never(readings)
    return [Ruby(start=r.start, end=r.end, kana=r.kana) for r in shown]
