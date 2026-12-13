"""What the commands print to."""

import io
import sys


def use_utf8() -> None:
    """Every command calls this first. Before Python 3.15, output to a pipe or a file on Windows
    is in the ANSI code page, which has no Japanese, so printing a word failed there."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
