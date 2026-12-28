"""The English of the texts, made ahead by agents (`docs/translations.md`).

`uv run python -m pipeline.translating COMMAND`:

    cut SOURCE...    cuts the texts of these sources (rpc, mpc, vn, scp) that have no English into
                     numbered batches, easiest first; their batches not begun are cut again
    cut chosen       cuts the texts listed in content/ja/texts/chosen.txt instead, in its order,
                     fiction before chats; every batch not begun goes, since it may hold one of them
    status           how many batches are at each step, and the next of each
    check BATCH...   checks new English against its batch and lays it beside the Japanese
    finished NAME... lays kept English (001, or a batch's number) beside the Japanese again
    unfit TEXT...    leaves out of the library texts a translator found sexual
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
from pipeline import stories
from pipeline.library import (
    CHATS,
    CHOSEN,
    FICTION,
    LEFT_OUT,
    TRANSLATIONS,
    left_out,
    read_named,
    read_scripts,
)
from pipeline.scripts import Script, one_line, read_translations
from store.paths import DATA, PACK
from store.texts import open_texts

WORK = DATA / "translating"
BATCH_CHARACTERS = 10_000
# Each cut numbers its batches from the next thousand: the chats of December 2026 from 1001.
CUT_SIZE = 1_000
# A line nobody speaks, where a batch names the speaker.
NARRATION = "-"
COMMON_WORDS = 1_000
CHECKED = "checked"
NEXT_SHOWN = 40
KEPT = "*/*.tsv"

JAPANESE = re.compile(
    r"[\u3041-\u3096\u30a1-\u30fa\u3005\u4e00-\u9fff][\u3041-\u3096\u30a1-\u30fc\u3005\u4e00-\u9fff]+"
)
# A person is addressed as @name, with either width of the sign, or by name.
AT = "[@\uff20]"
CALLED = "さん|ちゃん|くん|君|様|さま"
# Somebody called by name, a username the source masks (<CA>さん) or does not list among them;
# after @name, chats often put a space before the さん.
CALLED_BY_NAME = re.compile(rf"[\w<>]+[ \u3000]?(?:{CALLED})(?!\w)")
# A short form of a username keeps its beginning (てばさん for てばさき).
SHORT_FORM = 2
# A name in this many lines of a text is in its English at least once, if it was left as written.
OFTEN = 3


@dataclass(frozen=True, slots=True)
class Correction:
    text: str
    number: int
    english: str


def batch_text(scripts: Iterable[Script]) -> str:
    lines: list[str] = []
    for script in scripts:
        lines += [f"=== {script.name} ===", f"# {script.about}"]
        lines += [
            f"{number}\t{speaker(utterance.speaker)}\t{one_line(utterance.text)}"
            for number, utterance in enumerate(script.utterances)
        ]
    return "\n".join(lines) + "\n"


def speaker(name: str) -> str:
    return name or NARRATION


def characters(script: Script) -> int:
    return sum(len(utterance.text) for utterance in script.utterances)


def batches(scripts: Iterable[Script], limit: int) -> Iterator[list[Script]]:
    """Texts in order, a new batch begun where the next text would pass the limit."""
    batch: list[Script] = []
    for script in scripts:
        if batch and sum(map(characters, batch)) + characters(script) > limit:
            yield batch
            batch = []
        batch.append(script)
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
    scripts: Sequence[Script], given: Mapping[str, Mapping[int, tuple[str, str]]]
) -> list[str]:
    """Where the English cannot belong to its Japanese: a line missing or out of step with who
    speaks, a name not as written, Japanese that is no name."""
    found: list[str] = []
    if set(given) != {script.name for script in scripts}:
        found.append(f"texts differ: {sorted({s.name for s in scripts} ^ set(given))}")
    for script in scripts:
        lines = given.get(script.name, {})
        if list(lines) != list(range(len(script.utterances))):
            found.append(f"{script.name}: {len(lines)} lines for {len(script.utterances)}")
        for number, utterance in enumerate(script.utterances):
            said_by, english = lines.get(number, ("", ""))
            if said_by != speaker(utterance.speaker) or not english:
                found.append(f"{script.name} {number}: out of step or empty")
                break
            found += [
                f"{script.name} {number}: {fault}: {one_line(utterance.text)} | {english}"
                for fault in name_faults(utterance.text, english, script)
            ]
        found += respelled(script, " ".join(english for _, english in lines.values()))
    return found


def name_faults(japanese: str, english: str, script: Script) -> Iterator[str]:
    names = sorted(script.names, key=len, reverse=True)
    # In fiction English may say "she" for a name; `respelled` sees one that is never written.
    for name in () if script.fiction else names:
        called = re.findall(f"{AT}{re.escape(name)}|{re.escape(name)}(?:{CALLED})", japanese)
        if english.count(name) < len(called):
            yield f"{name} is not as written"
    rest = CALLED_BY_NAME.sub(lambda name: "" if name[0] in japanese else name[0], english)
    for run in JAPANESE.findall(rest):
        # In fiction a place or a person who never speaks keeps its name too, as its text has it.
        copied = script.fiction and any(run in line.text for line in script.utterances)
        if not copied and not any(run.startswith(name[:SHORT_FORM]) for name in names):
            yield f"{run} is left in Japanese"


def respelled(script: Script, english: str) -> Iterator[str]:
    """Names of fiction that run through a text and never through its English."""
    if script.fiction:
        for name in sorted(script.names):
            lines = sum(name in utterance.text for utterance in script.utterances)
            if len(name) >= SHORT_FORM and lines >= OFTEN and name not in english:
                yield f"{script.name}: {name} is in {lines} lines and never in the English"


def beside(scripts: Iterable[Script], given: Mapping[str, Mapping[int, str]]) -> str:
    """A batch with the English at the end of each line, for its reviewer."""
    lines: list[str] = []
    for script in scripts:
        lines += [f"=== {script.name} ===", f"# {script.about}"]
        lines += [
            f"{n}\t{speaker(u.speaker)}\t{one_line(u.text)}\t{given[script.name][n]}"
            for n, u in enumerate(script.utterances)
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
    scripts: Sequence[Script],
    given: Mapping[str, Mapping[int, str]],
    corrections: Iterable[Correction],
) -> tuple[dict[str, dict[int, str]], list[str]]:
    """The English with its corrections, and those refused: for a line that is not there, or
    with a name not as written."""
    by_name = {script.name: script for script in scripts}
    english = {name: dict(lines) for name, lines in given.items()}
    refused: list[str] = []
    for c in corrections:
        script = by_name.get(c.text)
        if script is None or c.number not in english[c.text]:
            refused.append(f"{c.text} {c.number}: no such line")
            continue
        faults = [*name_faults(script.utterances[c.number].text, c.english, script)]
        if faults or not c.english.strip():
            refused.append(f"{c.text} {c.number}: {'; '.join(faults) or 'empty'}: {c.english}")
            continue
        english[c.text][c.number] = c.english.strip()
    return english, refused


def kept_text(scripts: Iterable[Script], english: Mapping[str, Mapping[int, str]]) -> str:
    lines: list[str] = []
    for script in scripts:
        lines.append(f"## {script.name}")
        lines += [f"{n}\t{english[script.name][n]}" for n in range(len(script.utterances))]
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


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def names_in(batch: str) -> list[str]:
    text = (WORK / f"{batch}.txt").read_text(encoding="utf-8")
    names = [line.strip("= ") for line in text.splitlines() if line.startswith("=== ")]
    unfit = left_out()
    return [name for name in names if name not in unfit]


def cut_batches() -> list[str]:
    return sorted(path.stem for path in WORK.glob("*.txt") if path.stem.isdigit())


def started(batch: str) -> bool:
    return (WORK / f"{batch}.tsv").exists()


def next_number() -> int:
    """The number of the next batch: after the last one where that is begun, and otherwise from the
    next thousand. Numbers kept in the repository are taken, whichever machine cut them."""
    kept = [path.stem for path in TRANSLATIONS.glob(KEPT)]
    last = max(map(int, [*cut_batches(), *kept]), default=0)
    return last + 1 if started(str(last)) else (last // CUT_SIZE + 1) * CUT_SIZE + 1


def without_english() -> dict[str, Script]:
    """The texts that have no English and are in no batch, by name."""
    waiting = {name for batch in cut_batches() for name in names_in(batch)}
    done = waiting | set(read_translations(TRANSLATIONS, KEPT))
    return {s.name: s for s in read_scripts() if s.english is None and s.name not in done}


def write_batches(cut_texts: Sequence[Sequence[Script]], first: int) -> None:
    for number, batch in enumerate(cut_texts, first):
        write(WORK / f"{number}.txt", batch_text(batch))
    print(f"{sum(map(len, cut_texts))} texts in batches {first} to {first + len(cut_texts) - 1}")


def cut(sources: Sequence[str]) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    for batch in cut_batches():
        if not started(batch) and all(name.split("-")[0] in sources for name in names_in(batch)):
            (WORK / f"{batch}.txt").unlink()
    easy = ease(PACK)
    left = [script for script in without_english().values() if script.source.id in sources]
    left.sort(key=lambda script: (-easy.get(script.name, 0.0), script.name))
    write_batches(list(batches(left, BATCH_CHARACTERS)), next_number())
    if unmeasured := sum(script.name not in easy for script in left):
        print(f"{unmeasured} of them are not in the pack and stand last: build it, then cut again")


def cut_chosen() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    first = next_number()
    for batch in cut_batches():
        if not started(batch):
            (WORK / f"{batch}.txt").unlink()
    left = without_english()
    chosen = CHOSEN.read_text(encoding="utf-8").split()
    texts = [left[name] for name in chosen if name in left]
    # Fiction and chats are translated by different instructions, so no batch holds both.
    fiction = [script for script in texts if script.fiction]
    chats = [script for script in texts if not script.fiction]
    fiction_batches = list(batches(fiction, BATCH_CHARACTERS))
    write_batches([*fiction_batches, *batches(chats, BATCH_CHARACTERS)], first)
    print(f"the first {len(fiction_batches)} are fiction")

    begun = {name for batch in cut_batches() if started(batch) for name in names_in(batch)}
    known = left.keys() | begun | left_out() | set(read_translations(TRANSLATIONS, KEPT))
    if missing := [name for name in chosen if name not in known]:
        print("not in the sources here:", *missing)


def status() -> None:
    kept = {path.stem for path in TRANSLATIONS.glob(KEPT)}
    steps: dict[str, list[str]] = {
        "to translate": [],
        "to check": [],
        "to review": [],
        "to keep": [],
        "kept": [],
    }
    for batch in cut_batches():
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
        thousands = Counter(int(batch) // CUT_SIZE * CUT_SIZE for batch in found)
        counts = ", ".join(f"{count} from {start + 1}" for start, count in thousands.items())
        print(f"{step}: {counts or 0}")
        if step != "kept":
            for start in thousands:
                print(
                    "  ", *[b for b in found if int(b) // CUT_SIZE * CUT_SIZE == start][:NEXT_SHOWN]
                )


def check(wanted: Sequence[str]) -> None:
    for batch in wanted:
        scripts = read_named(names_in(batch))
        try:
            given = read_english((WORK / f"{batch}.tsv").read_text(encoding="utf-8-sig"))
        except ValueError as error:
            print(f"{batch}: not in the output format: {error}")
            continue
        found = problems(scripts, given)
        print(f"{batch}: {'fine' if not found else ''}")
        print(*(f"  {problem}" for problem in found), sep="\n")
        if not found:
            english = {name: {n: e for n, (_, e) in lines.items()} for name, lines in given.items()}
            write(WORK / f"{batch}.beside.txt", beside(scripts, english))


def unfit(names: Sequence[str]) -> None:
    LEFT_OUT.parent.mkdir(parents=True, exist_ok=True)
    write(LEFT_OUT, "".join(f"{name}\n" for name in sorted(left_out() | set(names))))


def kept_in(batch: str) -> Path | None:
    return next(TRANSLATIONS.glob(f"*/{batch}.tsv"), None)


def finished(wanted: Sequence[str]) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    for batch in wanted:
        given = read_translations(TRANSLATIONS, f"*/{batch}.tsv")
        write(WORK / f"{batch}.beside.txt", beside(read_named(given), given))
    print(f"{len(wanted)} laid out")


def keep(wanted: Sequence[str]) -> None:
    for batch in wanted:
        target = kept_in(batch)
        if target is not None:
            given = read_translations(target.parent, target.name)
        else:
            new = read_english((WORK / f"{batch}.tsv").read_text(encoding="utf-8-sig"))
            given = {name: {n: e for n, (_, e) in lines.items()} for name, lines in new.items()}
        scripts = read_named(given)
        findings = (WORK / f"{batch}.findings.tsv").read_text(encoding="utf-8-sig")
        try:
            corrections = read_corrections(findings)
        except ValueError as error:
            print(f"{batch}: not kept: {error}")
            continue
        english, refused = corrected(scripts, given, corrections)
        if target is None:
            fiction = any(script.fiction for script in scripts)
            target = (FICTION if fiction else CHATS) / f"{batch}.tsv"
            target.parent.mkdir(parents=True, exist_ok=True)
        write(target, kept_text(scripts, english))
        for script in scripts:
            if script.source == stories.STORIES:
                stories.keep(script.name)
        print(f"{batch}: kept, {len(corrections) - len(refused)} corrections")
        print(*(f"  refused {line}" for line in refused), sep="\n")


if __name__ == "__main__":
    console.use_utf8()
    match sys.argv[1:]:
        case ["cut", "chosen"]:
            cut_chosen()
        case ["cut", *sources] if sources:
            cut(sources)
        case ["status"]:
            status()
        case ["check", *wanted] if wanted:
            check(wanted)
        case ["finished", *wanted] if wanted:
            finished(wanted)
        case ["unfit", *names] if names:
            unfit(names)
        case ["keep", *wanted] if wanted:
            keep(wanted)
        case _:
            sys.exit(__doc__)
