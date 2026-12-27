"""Where the scripts of a run read and write. Importing it lets them import those of LEAN, and the server's code."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SERVER = ROOT / "server"
LEAN = ROOT / "docs" / "brainstorm" / "2026-12-26" / "lean"
# What only a run needs, and git doesn't keep.
DEV = ROOT / "data" / "dev"
PARTS = DEV / "parts"
JUDGING = DEV / "judging"

for folder in (PARTS, JUDGING):
    folder.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(LEAN), str(SERVER)]
sys.stdout.reconfigure(encoding="utf-8")
