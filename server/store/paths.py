from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CONTENT = ROOT / "content" / "ja"
QUESTIONS = CONTENT / "questions"
WORD_PAGES = CONTENT / "words"
KANJI = CONTENT / "kanji.json"
PACK = DATA / "packs" / "ja" / "pack.sqlite"
USERS = DATA / "users.sqlite"
