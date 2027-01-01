import re
from pathlib import Path

from langs.ja.analyser import Analyser, Lexicon
from langs.ja.content import rows
from langs.ja.counters import Counters
from langs.ja.number_words import NumberWords, words_with_numbers
from langs.ja.ruby import ruby, with_readings

READING = re.compile(r"\[.+?\]")


def check_links(
    analyser: Analyser,
    lexicon: Lexicon,
    counters: Counters,
    number_words: NumberWords,
    path: Path,
) -> list[str]:
    """Words that must link to a given dictionary entry; returns a line for each that does not."""
    failures: list[str] = []
    for sentence, surface, spelling, reading in rows(path):
        tokens = analyser.tokens(sentence)
        words = words_with_numbers(tokens, lexicon, counters, number_words)
        entries = {token.surface: entry for token, entry in words}
        entry = entries.get(surface)
        if entry is None:
            failures.append(f"{sentence} {surface}: not linked, expected {spelling} ({reading})")
        elif spelling not in (*entry.spellings, *entry.readings) or reading not in entry.readings:
            found = f"{(entry.spellings or entry.readings)[0]} ({entry.readings[0]})"
            failures.append(
                f"{sentence} {surface}: linked to {found}, expected {spelling} ({reading})"
            )
    return failures


def check_readings(
    analyser: Analyser,
    lexicon: Lexicon,
    counters: Counters,
    number_words: NumberWords,
    path: Path,
) -> list[str]:
    """Sentences that must have the readings printed over them that they are written with;
    returns a line for each that has others."""
    failures: list[str] = []
    for (expected,) in rows(path):
        text = READING.sub("", expected)
        tokens = analyser.tokens(text)
        words = words_with_numbers(tokens, lexicon, counters, number_words)
        printed = with_readings(text, ruby(tokens, words, lexicon, counters))
        if printed != expected:
            failures.append(f"{printed}: expected {expected}")
    return failures
