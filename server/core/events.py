from dataclasses import dataclass
from datetime import datetime
from typing import Literal

type Modality = Literal["reading", "listening"]
# Another text, or This reads wrong; either way the text is not offered again.
type SkipReason = Literal["another", "reads-wrong"]


# The spelling in events that name none: those from before it was kept, and marks made elsewhere
# than in a text.
NOT_TOLD = ""


@dataclass(frozen=True, slots=True)
class Introduced:
    item: str
    # lesson: in Lessons, where grammar credited from elsewhere is taught before its reviews (014).
    reason: Literal["new", "reteach", "explanation", "lesson", "import"]
    # The passage the item was met in, if any.
    passage: str | None = None


@dataclass(frozen=True, slots=True)
class Reviewed:
    card: str
    passed: bool
    # "import": answered in another app, which did not record how.
    method: Literal["self", "typed", "choice", "import"]
    # What was picked, a line for each question, or typed, a line for each try; None for a learner
    # who marked themselves or said they did not know.
    answer: str | None = None
    # The passage the card showed, if any (013).
    passage: str | None = None


@dataclass(frozen=True, slots=True)
class LookedUp:
    item: str
    passage: str
    surface: str
    context: str
    # The word's spelling there, as the dictionary lists it; None where it writes the sound.
    spelling: str | None = NOT_TOLD


@dataclass(frozen=True, slots=True)
class Read:
    passage: str
    modality: Modality
    # The text it was read in, since one sentence (はい) is in thousands of texts; none for a
    # sentence read on its own.
    text: str | None = None


@dataclass(frozen=True, slots=True)
class Exercised:
    passage: str
    kind: Literal["dictation", "question"]
    passed: bool
    items: tuple[str, ...]
    answer: str | None = None


@dataclass(frozen=True, slots=True)
class Missed:
    item: str
    passage: str
    surface: str
    context: str
    # As of a look-up.
    spelling: str | None = NOT_TOLD


@dataclass(frozen=True, slots=True)
class Skipped:
    text: str
    reason: SkipReason


@dataclass(frozen=True, slots=True)
class Chosen:
    """Learn this, on a word not met yet (009); or, of a word chosen before, all that is now said of
    it."""

    item: str
    # The line of a text it was looked up in, a second example when it is taught.
    passage: str | None = None
    # As of a look-up: it is learned as it was spelled where it was met.
    spelling: str | None = NOT_TOLD
    # The learner's own sentence, for a word met elsewhere than in the library.
    sentence: str | None = None
    # Which of its meanings it had there, as the dictionary puts it; None until picked.
    meaning: str | None = None
    # Where it is from, in the learner's words.
    source: str | None = None


@dataclass(frozen=True, slots=True)
class Unchosen:
    """Don't learn this, on a word chosen and not asked yet."""

    item: str


@dataclass(frozen=True, slots=True)
class Marked:
    item: str
    status: Literal["known", "ignored", "unknown"]
    # placement: passed in the reading check; course: from a course table; lesson: said in Lessons
    # in place of reading the lesson (014).
    reason: Literal["hand", "placement", "course", "import", "lesson"]
    # As of a look-up, for a word marked where it stood in a text.
    spelling: str | None = NOT_TOLD


@dataclass(frozen=True, slots=True)
class Retracted:
    event: str


type Payload = (
    Introduced
    | Reviewed
    | LookedUp
    | Read
    | Exercised
    | Missed
    | Skipped
    | Chosen
    | Unchosen
    | Marked
    | Retracted
)


@dataclass(frozen=True, slots=True)
class Event:
    id: str
    at: datetime
    origin: str
    payload: Payload
    # Whether it was recorded since a word must be typed before it is away for long: an answer from
    # before keeps the date it set (013).
    limits_intervals: bool = True
