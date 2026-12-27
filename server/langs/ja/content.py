from dataclasses import dataclass
from pathlib import Path

SECTION = "## "


@dataclass(frozen=True, slots=True)
class Section:
    """Part of the order grammar is taught in, under the title learners see."""

    title: str
    items: tuple[str, ...]


def read_sections(path: Path) -> list[Section]:
    """The seed order (009) as its sections: a title line, then an item to a line."""
    sections: list[tuple[str, list[str]]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(SECTION):
            sections.append((line.removeprefix(SECTION), []))
        elif line.strip() and not line.startswith("#"):
            if not sections:
                raise ValueError(f"{path.name}: {line} is in no section")
            sections[-1][1].append(line)
    return [Section(title, tuple(items)) for title, items in sections]


def rows(path: Path) -> list[list[str]]:
    """Tab-separated rows of an authored content file, without comments and blank lines."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]
