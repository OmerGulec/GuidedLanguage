import gzip
import io
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from core.pack import Role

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
    # Glosses per sense, in JMdict's order. The first sense is the main meaning (004).
    senses: tuple[tuple[str, ...], ...]
    parts_of_speech: frozenset[str]
    common: bool
    role: Role

    @property
    def glosses(self) -> tuple[str, ...]:
        return self.senses[0] if self.senses else ()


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
