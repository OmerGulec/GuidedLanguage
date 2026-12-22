"""The first answers judge.py was not written after: its code as it stands, with only the sentences replaced.
Run from server/; reads the pack, writes nothing."""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

GIVEN = {"父", "妹", "車", "写真", "洗う", "撮る", "見せる", "私", "此れ"}
ROUNDS = [
    (GIVEN, "父の車を洗った", "父の車を洗った"),
    # As typed (aratemoratta), then with the small っ it lacks.
    (GIVEN, "父に車を洗ってもらった", "父に僕の車をあらてもらった"),
    (GIVEN, "父に車を洗ってもらった", "父に僕の車を洗ってもらった"),
    (GIVEN, "妹に写真を見せた", "妹に写真を見せた"),
    (GIVEN, "妹に写真を見せてもらった", "妹は僕に写真を見せた"),
    (GIVEN, "父は妹に写真を撮ってもらった", "父は妹に写真を撮ってもらった"),
]

judge = Path("../docs/brainstorm/2026-12-22/judge.py").read_text(encoding="utf-8")
before, rest = judge.split("ROUNDS = [", 1)
after = rest.split("\n]\n", 1)[1]
exec(before + f"ROUNDS = {ROUNDS!r}\n" + after)
