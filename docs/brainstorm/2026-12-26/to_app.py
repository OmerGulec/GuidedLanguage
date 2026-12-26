"""What `lean/build.py` shares in making the word pages the app reads, `content/ja/`."""

import json
import re
from pathlib import Path
from typing import Any

import fugashi

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
CONTENT = ROOT / "content" / "ja"
KANJI = re.compile(r"[一-鿿]")
# Read alone in kana, かける is taken for another word, so its accent would be a guess.
ACCENT_UNKNOWN = {"かける"}


def katakana(kana: str) -> str:
    return "".join(chr(ord(c) + 96) if "ぁ" <= c <= "ゖ" else c for c in kana)


def analysed_accent(tagger: fugashi.Tagger, word: str, reading: str) -> int | None:
    """The last high mora, 0 where the voice never drops, where the analyser reads the word alone
    as we do. A verb in kana may be another verb."""
    if word in ACCENT_UNKNOWN:
        return None
    tokens = tagger(word)
    if len(tokens) != 1 or (tokens[0].feature.pos1 == "動詞" and not KANJI.search(word)):
        return None
    found = tokens[0].feature
    if found.kana != katakana(reading) or found.aType in (None, "*", ""):
        return None
    return int(found.aType.split(",")[0])


def mixed_up(written: dict[str, str]) -> dict[str, str]:
    return {k: written[k] for k in ("word", "reading", "means", "apart")}


def keep_kanji(cards: dict[str, Any], character: str, card: dict[str, str]) -> None:
    """One card a kanji, the first meaning written for it, with every word it was shown in."""
    kept = cards.setdefault(character, {"means": card["means"], "seen_in": []})
    seen = {"word": card["word"], "reading": card["reading"], "means": card["word_means"]}
    if seen["word"] not in {s["word"] for s in kept["seen_in"]}:
        kept["seen_in"].append(seen)


def write(path: Path, content: object) -> None:
    path.parent.mkdir(exist_ok=True)
    text = json.dumps(content, ensure_ascii=False, indent=1) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
