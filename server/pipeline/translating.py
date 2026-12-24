"""The English of the chats, made ahead by agents (`docs/translations.md`).

`uv run python -m pipeline.translating COMMAND`:

    cut              cuts the chats without English into numbered batches, easiest first
    status           how many batches are at each step, and the next of each
    check BATCH...   checks new English against its batch and lays it beside the Japanese
    finished NAME... lays kept English (001, or a batch's number) beside the Japanese again
    keep BATCH...    applies the reviewer's corrections and keeps the English in the repository

A batch is `NUMBER.txt`. Its translator writes `NUMBER.tsv` and its reviewer, who reads
`NUMBER.beside.txt`, writes `NUMBER.findings.tsv`.
"""

import re
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import console
from pipeline import chats as corpora
from pipeline.chats import Chat
from store.paths import DATA, PACK
from store.texts import open_texts

WORK = DATA / "translating"
BATCH_CHARACTERS = 10_000
# Batches cut in December 2026 before the lessons were ordered were numbered from 1.
FIRST_BATCH = 1001
COMMON_WORDS = 1_000
CHECKED = "checked"
NEXT_SHOWN = 40

JAPANESE = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u3005\u4e00-\u9fff]{2,}")
# A username is addressed as @name, with either width of the sign, or by name.
AT = "[@\uff20]"
CALLED = "さん|ちゃん|くん|君|様"
# A short form of a username keeps its beginning (てばさん for てばさき).
SHORT_FORM = 2


@dataclass(frozen=True, slots=True)
class Correction:
    chat: str
    number: int
    english: str


def one_line(text: str) -> str:
    return " ".join(text.split())


def about(chat: Chat) -> str:
    if chat.source == corpora.REAL_PERSONA:
        return "Two strangers, A and B, in a text chat."
    if chat.family:
        return f"Three people in a group chat. {' and '.join(chat.family)} are family."
    return "Three strangers in a group chat."


def batch_text(chats: Iterable[Chat]) -> str:
    lines: list[str] = []
    for chat in chats:
        lines += [f"=== {chat.name} ===", f"# {about(chat)}"]
        lines += [
            f"{number}\t{message.speaker}\t{one_line(message.text)}"
            for number, message in enumerate(chat.messages)
        ]
    return "\n".join(lines) + "\n"


def characters(chat: Chat) -> int:
    return sum(len(message.text) for message in chat.messages)


def batches(chats: Iterable[Chat], limit: int) -> Iterator[list[Chat]]:
    """Chats in order, a new batch begun where the next chat would pass the limit."""
    batch: list[Chat] = []
    for chat in chats:
        if batch and sum(map(characters, batch)) + characters(chat) > limit:
            yield batch
            batch = []
        batch.append(chat)
    if batch:
        yield batch


def read_english(text: str) -> dict[str, dict[int, tuple[str, str]]]:
    """Per chat, speaker and English by message number, as a translator writes them."""
    chats: dict[str, dict[int, tuple[str, str]]] = {}
    lines: dict[int, tuple[str, str]] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            lines = chats.setdefault(line.removeprefix("## ").strip(), {})
        elif line.strip():
            number, speaker, english = line.split("\t", 2)
            lines[int(number)] = (speaker, english.strip())
    return chats


def problems(
    chats: Sequence[Chat], given: Mapping[str, Mapping[int, tuple[str, str]]]
) -> list[str]:
    """Where the English cannot belong to its Japanese: a line missing or out of step with who
    speaks, a username not as written, Japanese that is no username."""
    found: list[str] = []
    if set(given) != {chat.name for chat in chats}:
        found.append(f"chats differ: {sorted({c.name for c in chats} ^ set(given))}")
    for chat in chats:
        lines = given.get(chat.name, {})
        if list(lines) != list(range(len(chat.messages))):
            found.append(f"{chat.name}: {len(lines)} lines for {len(chat.messages)} messages")
        for number, message in enumerate(chat.messages):
            speaker, english = lines.get(number, ("", ""))
            if speaker != message.speaker or not english:
                found.append(f"{chat.name} {number}: out of step or empty")
                break
            found += [
                f"{chat.name} {number}: {fault}: {one_line(message.text)} | {english}"
                for fault in name_faults(message.text, english, usernames(chat))
            ]
    return found


def usernames(chat: Chat) -> set[str]:
    """The nicknames of a three-person chat; two strangers are only lettered."""
    return {m.speaker for m in chat.messages} if chat.source == corpora.MULTI_PARTY else set()


def name_faults(japanese: str, english: str, users: Iterable[str]) -> Iterator[str]:
    names = sorted(users, key=len, reverse=True)
    for name in names:
        called = re.findall(f"{AT}{re.escape(name)}|{re.escape(name)}(?:{CALLED})", japanese)
        if english.count(name) < len(called):
            yield f"{name} is not as written"
    for run in JAPANESE.findall(english):
        if not any(run.startswith(name[:SHORT_FORM]) for name in names):
            yield f"{run} is left in Japanese"


def beside(chats: Iterable[Chat], given: Mapping[str, Mapping[int, str]]) -> str:
    """A batch with the English at the end of each line, for its reviewer."""
    lines: list[str] = []
    for chat in chats:
        lines += [f"=== {chat.name} ===", f"# {about(chat)}"]
        lines += [
            f"{n}\t{m.speaker}\t{one_line(m.text)}\t{given[chat.name][n]}"
            for n, m in enumerate(chat.messages)
        ]
    return "\n".join(lines) + "\n"


def read_corrections(text: str) -> list[Correction]:
    """A reviewer's findings (`check.md`). The last line says how many lines were read, so a
    review cut short is not taken for a clean one."""
    lines = [line.split("\t") for line in text.splitlines() if line.strip()]
    if not lines or lines[-1][0] != CHECKED:
        raise ValueError("the review is not finished")
    return [Correction(name, int(n), english) for name, n, _, _, english, *_ in lines[:-1]]


def corrected(
    chats: Sequence[Chat],
    given: Mapping[str, Mapping[int, str]],
    corrections: Iterable[Correction],
) -> tuple[dict[str, dict[int, str]], list[str]]:
    """The English with its corrections, and those refused: for a line that is not there, or
    with a username not as written."""
    by_name = {chat.name: chat for chat in chats}
    english = {name: dict(lines) for name, lines in given.items()}
    refused: list[str] = []
    for c in corrections:
        chat = by_name.get(c.chat)
        if chat is None or c.number not in english[c.chat]:
            refused.append(f"{c.chat} {c.number}: no such line")
            continue
        japanese = chat.messages[c.number].text
        faults = [*name_faults(japanese, c.english, usernames(chat))]
        if faults or not c.english.strip():
            refused.append(f"{c.chat} {c.number}: {'; '.join(faults) or 'empty'}: {c.english}")
            continue
        english[c.chat][c.number] = c.english.strip()
    return english, refused


def kept_text(chats: Iterable[Chat], english: Mapping[str, Mapping[int, str]]) -> str:
    lines: list[str] = []
    for chat in chats:
        lines.append(f"## {chat.name}")
        lines += [f"{n}\t{english[chat.name][n]}" for n in range(len(chat.messages))]
    return "\n".join(lines) + "\n"


def ease(pack: Path) -> dict[str, float]:
    """The share of each text's words that are among the library's commonest. The tables are read
    straight through: looking each line up in turn takes many times as long from a disk."""
    texts = open_texts(pack)
    words = "FROM occurrences WHERE item LIKE 'w:%' OR item LIKE 'u:%'"
    counts = texts.execute(
        f"SELECT item {words} GROUP BY item ORDER BY count(*) DESC LIMIT ?", (COMMON_WORDS,)
    )
    common = {item for (item,) in counts}

    total: Counter[str] = Counter()
    easy: Counter[str] = Counter()
    for passage, item in texts.execute(f"SELECT passage, item {words}"):
        total[passage] += 1
        easy[passage] += item in common

    text_total: Counter[str] = Counter()
    text_easy: Counter[str] = Counter()
    for text, passage in texts.execute("SELECT text, passage FROM lines"):
        text_total[text] += total[passage]
        text_easy[text] += easy[passage]
    return {text: text_easy[text] / count for text, count in text_total.items() if count}


def repositories() -> tuple[Path, Path]:
    return (
        corpora.clone(corpora.REAL_PERSONA_REPOSITORY),
        corpora.clone(corpora.MULTI_PARTY_REPOSITORY),
    )


def read_named(names: Iterable[str]) -> list[Chat]:
    return list(corpora.read_named(names, *repositories()))


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def names_in(batch: str) -> list[str]:
    text = (WORK / f"{batch}.txt").read_text(encoding="utf-8")
    return [line.strip("= ") for line in text.splitlines() if line.startswith("=== ")]


def cut() -> None:
    if any(WORK.glob("*.txt")):
        sys.exit(f"{WORK} already holds batches")
    WORK.mkdir(parents=True, exist_ok=True)
    done = set(corpora.read_translations(corpora.TRANSLATIONS))
    easy = ease(PACK)
    # RealPersonaChat holds two chats twice.
    chats = {chat.name: chat for chat in corpora.read_chats(*repositories())}
    left = [chat for name, chat in chats.items() if name not in done]
    left.sort(key=lambda chat: (-easy.get(chat.name, 0.0), chat.name))
    count = FIRST_BATCH
    for count, batch in enumerate(batches(left, BATCH_CHARACTERS), FIRST_BATCH):
        write(WORK / f"{count}.txt", batch_text(batch))
    print(f"{len(left)} chats in batches {FIRST_BATCH} to {count}")


def status() -> None:
    cut_batches = sorted(p.stem for p in WORK.glob("*.txt") if p.stem.isdigit())
    kept = {p.stem for p in corpora.TRANSLATIONS.glob("*.tsv")}
    steps: dict[str, list[str]] = {
        "to translate": [],
        "to check": [],
        "to review": [],
        "to keep": [],
        "kept": [],
    }
    for batch in cut_batches:
        if batch in kept:
            steps["kept"].append(batch)
        elif (WORK / f"{batch}.findings.tsv").exists():
            steps["to keep"].append(batch)
        elif (WORK / f"{batch}.beside.txt").exists():
            steps["to review"].append(batch)
        elif (WORK / f"{batch}.tsv").exists():
            steps["to check"].append(batch)
        else:
            steps["to translate"].append(batch)
    for step, found in steps.items():
        print(f"{step}: {len(found)}  {' '.join(found[:NEXT_SHOWN]) if step != 'kept' else ''}")


def check(wanted: Sequence[str]) -> None:
    for batch in wanted:
        chats = read_named(names_in(batch))
        try:
            given = read_english((WORK / f"{batch}.tsv").read_text(encoding="utf-8-sig"))
        except ValueError as error:
            print(f"{batch}: not in the output format: {error}")
            continue
        found = problems(chats, given)
        print(f"{batch}: {'fine' if not found else ''}")
        print(*(f"  {problem}" for problem in found), sep="\n")
        if not found:
            english = {name: {n: e for n, (_, e) in lines.items()} for name, lines in given.items()}
            write(WORK / f"{batch}.beside.txt", beside(chats, english))


def finished(wanted: Sequence[str]) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    for batch in wanted:
        given = corpora.read_translations(corpora.TRANSLATIONS, f"{batch}.tsv")
        chats = read_named(given)
        write(WORK / f"{batch}.beside.txt", beside(chats, given))
    print(f"{len(wanted)} laid out")


def keep(wanted: Sequence[str]) -> None:
    for batch in wanted:
        target = corpora.TRANSLATIONS / f"{batch}.tsv"
        if target.exists():
            given = corpora.read_translations(corpora.TRANSLATIONS, target.name)
        else:
            new = read_english((WORK / f"{batch}.tsv").read_text(encoding="utf-8-sig"))
            given = {name: {n: e for n, (_, e) in lines.items()} for name, lines in new.items()}
        chats = read_named(given)
        findings = (WORK / f"{batch}.findings.tsv").read_text(encoding="utf-8-sig")
        try:
            corrections = read_corrections(findings)
        except ValueError as error:
            print(f"{batch}: not kept: {error}")
            continue
        english, refused = corrected(chats, given, corrections)
        write(target, kept_text(chats, english))
        print(f"{batch}: kept, {len(corrections) - len(refused)} corrections")
        print(*(f"  refused {line}" for line in refused), sep="\n")


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case ["cut"]:
            cut()
        case ["status"]:
            status()
        case ["check", *wanted] if wanted:
            check(wanted)
        case ["finished", *wanted] if wanted:
            finished(wanted)
        case ["keep", *wanted] if wanted:
            keep(wanted)
        case _:
            sys.exit(__doc__)
