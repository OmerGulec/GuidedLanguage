import gzip
import io
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from core.pack import Role
from langs.ja.content import rows

COMMON_TAGS = frozenset({"news1", "ichi1", "spec1", "spec2", "gai1"})

# Paths inside a JMdict <entry>.
_ID = "ent_seq"
_SPELLINGS = "k_ele/keb"
_READINGS = "r_ele/reb"
_PRIORITIES = ("k_ele/ke_pri", "r_ele/re_pri")
_SENSES = "sense"
_GLOSSES = "gloss"
_PARTS_OF_SPEECH = "sense/pos"
_SENSE_PARTS_OF_SPEECH = "pos"
_NOTES = "sense/misc"

_USUALLY_KANA = "uk"

# JMdict's parts of speech by what the word does. A noun that takes する (vs) is a thing; the
# verb classes are actions.
_VERBS = ("v1", "v2", "v4", "v5", "vk", "vn", "vr", "vs-", "vz")
_ADJECTIVES = frozenset(
    {"adj-i", "adj-ix", "adj-na", "adj-pn", "adj-t", "adj-ku", "adj-shiku", "adj-nari"}
)
_ADVERBS = frozenset({"adv", "adv-to"})
_THINGS = frozenset({"n", "n-adv", "n-t", "n-pr", "n-pref", "n-suf", "pn"})

_ENTITY = re.compile(r"&([\w-]+);")
_XML_ENTITIES = frozenset({"amp", "lt", "gt", "quot", "apos"})


@dataclass(frozen=True, slots=True)
class Entry:
    id: int
    spellings: tuple[str, ...]
    readings: tuple[str, ...]
    # Glosses per sense, the main meaning first (004), then in JMdict's order.
    senses: tuple[tuple[str, ...], ...]
    parts_of_speech: frozenset[str]
    common: bool
    role: Role
    # Whether it is written in kana as a rule.
    kana: bool = False

    @property
    def glosses(self) -> tuple[str, ...]:
        return self.senses[0] if self.senses else ()


@dataclass(frozen=True, slots=True)
class Meaning:
    """The main meaning of a word where JMdict's first sense is not the one to learn first."""

    word: str
    glosses: tuple[str, ...]
    # JMdict's senses it covers, by number; the rest are listed after it.
    covers: tuple[int, ...]


def read_meanings(path: Path) -> dict[int, Meaning]:
    return {
        int(id): Meaning(
            word,
            tuple(gloss.strip() for gloss in meaning.split(";")),
            tuple(map(int, covers.split(","))),
        )
        for id, word, meaning, covers in rows(path)
    }


def with_meanings(entries: Iterable[Entry], meanings: Mapping[int, Meaning]) -> list[Entry]:
    """The entries, each with its main meaning first."""
    found = [_with_meaning(entry, meanings.get(entry.id)) for entry in entries]
    missing = meanings.keys() - {entry.id for entry in found}
    if missing:
        raise ValueError(f"no such entries: {', '.join(map(str, sorted(missing)))}")
    return found


def _with_meaning(entry: Entry, meaning: Meaning | None) -> Entry:
    if meaning is None:
        return entry
    if meaning.word not in (*entry.spellings, *entry.readings):
        raise ValueError(f"{entry.id} is not {meaning.word}")
    if not all(1 <= number <= len(entry.senses) for number in meaning.covers):
        raise ValueError(f"{meaning.word} has {len(entry.senses)} senses")
    rest = (s for number, s in enumerate(entry.senses, 1) if number not in meaning.covers)
    return replace(entry, senses=(meaning.glosses, *rest))


def read_jmdict(path: Path) -> Iterator[Entry]:
    raw = path.read_bytes()
    text = (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode()
    # JMdict marks parts of speech with entities such as &v5k;. Keeping the entity name gives
    # a stable code instead of its English description, and makes the DTD unnecessary.
    text = _ENTITY.sub(lambda m: m[0] if m[1] in _XML_ENTITIES else m[1], text)
    for _, element in ET.iterparse(io.BytesIO(text.encode()), events=("end",)):
        if element.tag == "entry":
            yield _entry(element)
            element.clear()


def _entry(element: ET.Element) -> Entry:
    priorities = {tag for path in _PRIORITIES for tag in _texts(element, path)}
    main = element.find(_SENSES)
    return Entry(
        id=int(_texts(element, _ID)[0]),
        spellings=_texts(element, _SPELLINGS),
        readings=_texts(element, _READINGS),
        senses=tuple(
            glosses for sense in element.iterfind(_SENSES) if (glosses := _texts(sense, _GLOSSES))
        ),
        parts_of_speech=frozenset(_texts(element, _PARTS_OF_SPEECH)),
        common=bool(priorities & COMMON_TAGS),
        role="other" if main is None else _role(_texts(main, _SENSE_PARTS_OF_SPEECH)),
        kana=element.find(_SPELLINGS) is None or _USUALLY_KANA in _texts(element, _NOTES),
    )


def _role(parts_of_speech: Sequence[str]) -> Role:
    """What a word does by its main sense: an action, then a describing word, then whichever of
    thing or adverb JMdict lists first, so 元気 (adj-na, n) describes and 今日 (n, adv) is a
    thing."""
    if any(part.startswith(_VERBS) for part in parts_of_speech):
        return "action"
    if not _ADJECTIVES.isdisjoint(parts_of_speech):
        return "describing"
    for part in parts_of_speech:
        if part in _THINGS:
            return "thing"
        if part in _ADVERBS:
            return "describing"
    return "other"


def _texts(element: ET.Element, path: str) -> tuple[str, ...]:
    return tuple(child.text for child in element.iterfind(path) if child.text)
