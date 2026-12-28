"""Every text of the library, from all its sources (`docs/sources.md`). Tatoeba's sentences, each
a text of its own, are read by the build."""

from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path

from pipeline import chats, manga, novels, stories, workplace
from pipeline.scripts import Script, clone, read_translations
from store.paths import CONTENT

SOURCES = (
    chats.REAL_PERSONA,
    chats.MULTI_PARTY,
    workplace.WORKPLACE,
    manga.MANGA,
    novels.NOVELS,
    stories.STORIES,
)
# English made ahead by agents (`docs/translations.md`), in a folder for each kind of text.
TRANSLATIONS = CONTENT / "translations"
CHATS = TRANSLATIONS / "chats"
FICTION = TRANSLATIONS / "fiction"
# Texts whose translators found them sexual, one name to a line.
LEFT_OUT = CONTENT / "texts" / "left-out.txt"
# Texts worth translating next, best first, one name to a line.
CHOSEN = CONTENT / "texts" / "chosen.txt"


def left_out(path: Path = LEFT_OUT) -> set[str]:
    return set(path.read_text(encoding="utf-8").split()) if path.exists() else set()


def read_scripts() -> Iterator[Script]:
    unfit = left_out()
    return (script for script in read_sources() if script.name not in unfit)


def read_sources() -> Iterator[Script]:
    yield from chats.read_chats(
        clone(chats.REAL_PERSONA_REPOSITORY), clone(chats.MULTI_PARTY_REPOSITORY)
    )
    yield from workplace.read_workplace(clone(workplace.REPOSITORY))
    yield from manga.read_manga(manga.clone_words())
    yield from novels.read_novels(clone(novels.REPOSITORY))
    yield from stories.read_stories()


def read_named(names: Iterable[str]) -> list[Script]:
    """The texts of these names that wait for English or have it from agents, in their order,
    without reading every source."""
    names = list(names)
    of = {
        source.id: {name for name in names if name.startswith(f"{source.id}-")}
        for source in SOURCES
    }
    chatted = of[chats.REAL_PERSONA.id] | of[chats.MULTI_PARTY.id]
    found: list[Script] = []
    if chatted:
        clones = clone(chats.REAL_PERSONA_REPOSITORY), clone(chats.MULTI_PARTY_REPOSITORY)
        found += chats.read_named(chatted, *clones)
    if wanted := of[novels.NOVELS.id]:
        found += novels.read_novels(clone(novels.REPOSITORY), wanted)
    if wanted := of[stories.STORIES.id]:
        found += stories.read_stories(wanted=wanted)
    by_name = {script.name: script for script in found}
    return [by_name[name] for name in names]


def read_english(scripts: Mapping[str, Script]) -> dict[str, dict[int, str]]:
    """Per text, its English by line number, the source's own or made ahead."""
    given = {
        name: dict(enumerate(script.english))
        for name, script in scripts.items()
        if script.english is not None
    }
    return given | read_translations(TRANSLATIONS, "*/*.tsv")
