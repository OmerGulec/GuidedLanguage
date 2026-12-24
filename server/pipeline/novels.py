"""Scenes from ten visual novels by Rosebleu, given out by its head when the brand closed
(`docs/sources.md`)."""

import json
import re
from collections import Counter
from collections.abc import Container, Iterator
from dataclasses import dataclass
from datetime import date
from functools import cache
from pathlib import Path

from core.pack import Source
from pipeline.scripts import Script, Utterance, one_line

REPOSITORY = "https://gitlab.com/open_contents_datasets/Rosebleu"
NOVELS = Source("vn", "Rosebleu", "Apache 2.0, (C)Rosebleu", "full", REPOSITORY)
# The corpus writes the narration as spoken by "the main character", who has a name where they
# speak aloud.
NARRATOR = "主人公"
SUFFIX = "_converted"
# Its adult scenes are marked by the last letter of the file's name.
ADULT = "h"
# Those it leaves unmarked are told by their words: one of these, or several of the milder.
SEXUAL = re.compile(
    "セックス|乳首|勃起|射精|精液|愛液|膣|陰茎|ペニス|クリトリス|フェラ|オナニー|ち○|ま○こ|おちん|秘部|秘裂|淫|喘"
)
SUGGESTIVE = re.compile(
    "おっぱい|挿入|絶頂|処女|童貞|エッチ|裸|脱|パンツ|下着|胸を揉|犯さ|犯し|押し倒|欲情|夜這い|シーツ|体を重ね|一つになっ|ひとつにな"
)
MOST_SUGGESTIVE = 1
# A speaker with this many lines in a game is one of its characters, not 店員 or 魔物Ａ.
CHARACTER_LINES = 100
FEWEST_LINES = 10
# A game takes scenes from the one before it. A line this long is hardly said twice by chance, and
# a scene with half of these said before is told already.
TELLING_CHARACTERS = 8
REPEATED_SHARE = 0.5


@dataclass(frozen=True, slots=True)
class Game:
    title: str
    released: date


GAMES = {
    "01": Game("Stellar☆Theater", date(2009, 6, 26)),
    "02": Game("Stellar☆Theater encore", date(2011, 6, 24)),
    "03": Game("Tiny Dungeon 〜BLACK and WHITE〜", date(2010, 6, 25)),
    "04": Game("Tiny Dungeon 〜BLESS of DRAGON〜", date(2010, 12, 24)),
    "05": Game("Tiny Dungeon 〜BIRTH for YOURS〜", date(2011, 7, 29)),
    "06": Game("Tiny Dungeon 〜BRAVE or SLAVE〜", date(2012, 7, 27)),
    "07": Game("Endless Dungeon", date(2014, 3, 28)),
    "08": Game("いんぴゅり〜ヒトとアナタとアヤカシと〜", date(2013, 2, 28)),
    "09": Game("世界を救うだけの簡単なお仕事", date(2014, 9, 26)),
    "10": Game("戦乙女らんなばうとっ!", date(2015, 3, 27)),
}


def read_novels(clone: Path, wanted: Container[str] | None = None) -> Iterator[Script]:
    """The scenes of the games, each told once, or those of the wanted names alone."""
    told: set[str] = set()
    for folder in sorted(clone.glob("[01][0-9]_*")):
        game = folder.name[:2]
        # A scene is numbered by its place in its game, those left out counted too.
        for place, path in enumerate(scenes(folder), 1):
            name = f"{NOVELS.id}-{game}-{path.stem.removesuffix(SUFFIX)}"
            if wanted is not None and name not in wanted:
                continue
            utterances = read_scene(path)
            if not fit(path, utterances):
                continue
            telling = {u.text for u in utterances if len(u.text) >= TELLING_CHARACTERS}
            repeated = len(telling & told) >= REPEATED_SHARE * max(1, len(telling))
            told |= telling
            if not repeated or wanted is not None:
                yield Script(
                    name,
                    NOVELS,
                    int(game) * 1000 + place,
                    utterances,
                    GAMES[game].released,
                    f"A scene of the visual novel {GAMES[game].title}. Lines with no speaker are"
                    " narration, mostly the main character's thoughts.",
                    characters(folder),
                    fiction=True,
                )


def scenes(folder: Path) -> list[Path]:
    return sorted(folder.rglob(f"*{SUFFIX}.jsonl"))


def read_scene(path: Path) -> tuple[Utterance, ...]:
    rows = [json.loads(row) for row in path.read_text(encoding="utf-8-sig").splitlines() if row]
    return tuple(
        Utterance("" if row["speaker"] == NARRATOR else row["speaker"], one_line(row["utterance"]))
        for row in rows
        if row["utterance"].strip()
    )


def fit(path: Path, utterances: tuple[Utterance, ...]) -> bool:
    """Whether a scene is long enough to read and may be shown: no sexual content, as far as is
    cheap to tell."""
    text = "\n".join(utterance.text for utterance in utterances)
    return len(utterances) >= FEWEST_LINES and not (
        path.stem.removesuffix(SUFFIX).lower().endswith(ADULT)
        or SEXUAL.search(text)
        or len(SUGGESTIVE.findall(text)) > MOST_SUGGESTIVE
    )


@cache
def characters(folder: Path) -> frozenset[str]:
    lines = Counter(u.speaker for path in scenes(folder) for u in read_scene(path) if u.speaker)
    return frozenset(name for name, count in lines.items() if count >= CHARACTER_LINES)
