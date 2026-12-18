"""Questions on what a text says, written ahead of time, each wrong answer a misreading of the
text tied to the items that lead to it. A trial (docs/status.md): the Library asks them after a
text is read, and records each answer as Exercised (013)."""

from collections.abc import Mapping
from pathlib import Path
from typing import Self

from pydantic import BaseModel, TypeAdapter, model_validator


class Misreading(BaseModel):
    # The items a learner who picked this answer misread.
    items: list[str]
    # Shown to the learner who picked it: what the text says instead.
    note: str


class Question(BaseModel):
    prompt: str
    options: list[str]
    answer: int
    # The lines of the text the answer rests on.
    lines: list[int]
    # Every wrong option, by its place among the options.
    misreadings: dict[int, Misreading]

    @model_validator(mode="after")
    def _every_wrong_option_is_a_misreading(self) -> Self:
        wrong = set(range(len(self.options))) - {self.answer}
        if self.answer not in range(len(self.options)) or self.misreadings.keys() != wrong:
            raise ValueError(f"{self.prompt!r}: each wrong option, and only those, is a misreading")
        if not self.lines or any(not m.items for m in self.misreadings.values()):
            raise ValueError(f"{self.prompt!r}: needs its lines and each misreading's items")
        return self


class Questions(BaseModel):
    # One line that sets the scene and answers nothing.
    setup: str
    # The first is what to find out, shown before the text is read.
    questions: list[Question]


class _Written(Questions):
    text: str


def read_questions(folder: Path) -> Mapping[str, Questions]:
    """Every text's questions in the folder's files, by text."""
    written = TypeAdapter(list[_Written])
    found: dict[str, Questions] = {}
    for path in sorted(folder.glob("*.json")):
        for entry in written.validate_json(path.read_text(encoding="utf-8")):
            if entry.questions:
                found[entry.text] = Questions(setup=entry.setup, questions=entry.questions)
    return found
