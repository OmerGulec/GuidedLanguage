import ast
import io
import sys
from pathlib import Path

import pytest

import console

SERVER = Path(__file__).resolve().parents[1]
WORD = "分かる"


def test_output_is_utf8_where_the_platform_would_write_cp1252(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out, err = io.BytesIO(), io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(out, encoding="cp1252"))
    monkeypatch.setattr(sys, "stderr", io.TextIOWrapper(err, encoding="cp1252"))

    console.use_utf8()
    print(WORD, file=sys.stdout, flush=True)
    print(WORD, file=sys.stderr, flush=True)

    assert out.getvalue().decode("utf-8").split() == [WORD]
    assert err.getvalue().decode("utf-8").split() == [WORD]


def test_every_command_makes_its_output_utf8_first() -> None:
    steps = first_steps()

    assert "api/__main__.py" in steps
    assert [path for path, step in steps.items() if step != "console.use_utf8()"] == []


def first_steps() -> dict[str, str]:
    """The first statement under each module's `if __name__ == "__main__":`."""
    packages = [p for p in SERVER.iterdir() if (p / "__init__.py").is_file()]
    found: dict[str, str] = {}
    for path in sorted(f for p in packages for f in p.rglob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.If) and ast.unparse(node.test) == "__name__ == '__main__'":
                found[path.relative_to(SERVER).as_posix()] = ast.unparse(node.body[0])
    return found
