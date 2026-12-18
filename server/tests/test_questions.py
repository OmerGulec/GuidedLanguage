import json
from collections.abc import Mapping
from pathlib import Path

import pytest
from pydantic import ValidationError

from api.questions import read_questions


def question(answer: int, misread: list[str]) -> Mapping[str, object]:
    return {
        "prompt": "Who lent it?",
        "options": ["A lent it to B", "B lent it to A", "Nobody lent it"],
        "answer": answer,
        "lines": [3],
        "misreadings": {
            str(option): {"items": ["kureru"], "note": "くれた: B lent it to A."}
            for option in misread
        },
    }


def written(folder: Path, *entries: Mapping[str, object]) -> Path:
    folder.mkdir(exist_ok=True)
    (folder / "trial.json").write_text(json.dumps(entries), encoding="utf-8")
    return folder


def test_every_wrong_option_must_be_a_misreading_and_no_right_one_may_be(tmp_path: Path) -> None:
    good = {"text": "rpc-1", "setup": "Two people talk.", "questions": [question(1, ["0", "2"])]}
    assert read_questions(written(tmp_path / "good", good))["rpc-1"].questions[0].answer == 1

    for misread in (["0"], ["0", "1", "2"]):
        bad = {"text": "rpc-1", "setup": "Two people talk.", "questions": [question(1, misread)]}
        with pytest.raises(ValidationError):
            read_questions(written(tmp_path / "bad", bad))


def test_a_text_left_without_questions_is_not_asked_about(tmp_path: Path) -> None:
    thin: Mapping[str, object] = {
        "text": "rpc-2",
        "setup": "Greetings.",
        "questions": [],
        "skip_reason": "greetings",
    }
    assert read_questions(written(tmp_path, thin)) == {}
