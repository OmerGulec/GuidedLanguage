"""The words learners added that have no page yet, for whoever writes the next ones (docs/words.md):
`uv run python -m api.added_words` prints each with its spelling, its reading and what it means, the
one meaning the learner picked or every one there is. The learner's own sentences stay out of it,
since what is written here goes to a public repository."""

from collections.abc import Iterable

import console
from api.library import Library, load_library, word_view
from api.word_pages import read_word_pages
from core.settings import Settings
from core.state import Choice, derive
from store.accounts import every_account
from store.database import connect
from store.events import history
from store.paths import PACK, USERS


def without_a_page(chosen: Iterable[tuple[str, Choice]], library: Library) -> list[str]:
    """A line for each word and each way learners told of it."""
    lines: dict[str, None] = {}
    for id, choice in chosen:
        word = word_view(library, id, choice=choice)
        if word is None or id in library.word_pages.by_word:
            continue
        every = [word.meaning, *word.senses] if word.undecided else [word.meaning]
        spelled = (*word.spellings, *word.readings)[0]
        written = choice.spelling or (word.readings[0] if choice.spelling is None else spelled)
        means = " / ".join("; ".join(meaning) for meaning in every)
        lines["\t".join((id, written, word.readings[0], means))] = None
    return list(lines)


if __name__ == "__main__":
    console.use_utf8()
    db = connect(USERS)
    told = [
        said
        for account in every_account(db)
        for said in derive((event for _, event in history(db, account)), Settings()).chosen.items()
    ]
    print("\n".join(without_a_page(told, load_library(PACK, Settings(), read_word_pages()))))
