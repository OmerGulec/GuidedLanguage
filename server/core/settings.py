from dataclasses import dataclass
from typing import Literal
from zoneinfo import ZoneInfo

from fsrs.scheduler import DEFAULT_PARAMETERS

UTC = ZoneInfo("UTC")
FSRS_PARAMETERS = tuple(DEFAULT_PARAMETERS)

# Readings printed over the text: never, over words not yet known, or over every word written in
# kanji.
type Readings = Literal["off", "unknown", "kanji"]


@dataclass(frozen=True, slots=True)
class Settings:
    zone: ZoneInfo = UTC
    day_start_hour: int = 4
    retention: float = 0.9
    scheduler_parameters: tuple[float, ...] = FSRS_PARAMETERS
    lapses_before_suspension: int = 8
    marked_stability_days: float = 60
    marked_spread_days: float = 60
    new_budget: int = 10
    # Grammar uses, formations and systems a day, within the new budget (009).
    grammar_cap: int = 2
    # How many of them may be from N3 on, whose lessons would otherwise run far ahead of the words.
    advanced_grammar_cap: int = 1
    # Grammar lessons a day, those that come before reviews first and new grammar in what they
    # leave (014). A higher grammar cap raises it.
    lessons_per_day: int = 3
    # Words chosen with Learn this a day, first among new words and within the budget (009).
    chosen_per_day: int = 3
    # Other spellings of known words asked for the first time a day, within the new budget and at
    # most half of it, and how long the word's memory must last before (009).
    spellings_per_day: int = 2
    well_known_days: float = 21
    # Rank is frequency over effort (009): a grammar use takes longer to learn than a word.
    word_effort: float = 1.0
    grammar_effort: float = 3.0
    # Marks nobody has checked come up for review within this many days (014).
    doubtful_review_days: float = 21
    review_cap: int = 200
    # The day's reading, in words (013): where it starts and what each word met adds, about ten
    # minutes at the pace assumed in docs/reading.md; the share it grows by after a day read past
    # it and shrinks by after one left unfinished; and the due cards past which it is halved, as
    # at about nine seconds a card they alone take over twenty minutes.
    reading_start: int = 100
    reading_per_word: float = 0.2
    reading_step: float = 0.1
    halving_due: int = 150
    spacing_days: int = 3
    # The most days a word is away before it was typed right into its sentence, and ever; how many
    # are typed a day; and how long past the date its memory sets a word waits to be typed before
    # it is read without (013).
    untyped_interval_days: int = 60
    longest_interval_days: int = 365
    typed_per_day: int = 30
    typing_wait_days: int = 14
    # A known word counts in every spelling whose reading is printed over it (013).
    readings: Readings = "unknown"
