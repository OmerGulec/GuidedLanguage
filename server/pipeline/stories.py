"""Short stories written for the SCP Foundation's Japanese wiki (`docs/sources.md`), horror and
the uncanny by its members. Pages change as their authors edit them, so a story's Japanese is
kept in the repository from when it is translated.

`uv run python -m pipeline.stories` fetches the pages not fetched yet, slowly; it can be stopped
and started again."""

import json
import re
import time
import urllib.request
from collections.abc import Container, Iterator
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

import console
from core.pack import Source
from pipeline.scripts import Script, Utterance
from store.paths import CONTENT, DATA

SITE = "https://scp-jp.wikidot.com/"
STORIES = Source("scp", "SCP Foundation Japan", "CC BY-SA 3.0", "full", SITE + "{page}")
LIST = "foundation-tales-jp"
PAGES = DATA / "sources" / "scp-jp"
KEPT = CONTENT / "texts" / "scp"
PAUSE_SECONDS = 1.0

AUTHOR = re.compile(r'<th[^>]*colspan="2">(.*?)</th>', re.DOTALL)
STORY = re.compile(r'<td><a href="/([^"#/]+)">(.*?)</a></td>', re.DOTALL)
PAGE_NUMBER = re.compile(r"WIKIREQUEST\.info\.pageId = (\d+)")
TAG = re.compile(r"<[^>]+>")
JAPANESE = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]")
ADULT = re.compile("アダルトコンテンツ|18歳未満|性的な(?:表現|描写|内容)|セックス|強姦|レイプ")

# A page shorter than this is a picture or a joke in its layout; one longer fills a batch alone.
FEWEST_SENTENCES = 10
MOST_CHARACTERS = 10_000

# What stands on a page around its story.
ASIDE = {
    "page-rate-widget-box",
    "rate-box-with-credit-button",
    "creditRate",
    "modalbox",
    "modalcontainer",
    "license-area",
    "licensebox",
    "footnotes-footer",
    "footnoteref",
    "scp-image-caption",
    "collapsible-block-folded",
    "collapsible-block-unfolded-link",
    "footer-wikiwalk-nav",
    "page-tags",
    "page-options-bottom",
    "rt",
}
UNREAD = {"script", "style", "rt", "rp", "table"}
BREAKS = {"p", "div", "br", "li", "blockquote", "hr", "h1", "h2", "h3", "h4", "h5", "h6"}
EMPTY = {"br", "hr", "img", "input", "link", "meta", "wbr"}
CONTENT_ID = "page-content"

# With either width of the brackets and marks.
OPENING, CLOSING = "「『(（", "」』)）"
ENDS = "。!?！？"


@dataclass(frozen=True, slots=True)
class Story:
    page: str
    number: int
    title: str
    author: str
    sentences: tuple[str, ...]


class Prose(HTMLParser):
    """The text of a page's story, a line for each paragraph."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        # The open elements inside the story, each with whether it is left out.
        self._open: list[tuple[str, bool]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        given = dict(attrs)
        if not self._open:
            if given.get("id") == CONTENT_ID:
                self._open.append((tag, False))
            return
        if tag in BREAKS:
            self.parts.append("\n")
        if tag not in EMPTY:
            classes = set((given.get("class") or "").split())
            aside = self._open[-1][1] or tag in UNREAD or bool(classes & ASIDE)
            self._open.append((tag, aside))

    def handle_endtag(self, tag: str) -> None:
        if any(name == tag for name, _ in self._open):
            while self._open.pop()[0] != tag:
                pass
            if tag in BREAKS:
                self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._open and not self._open[-1][1]:
            self.parts.append(data)


def paragraphs(page: str) -> list[str]:
    prose = Prose()
    prose.feed(page)
    lines = "".join(prose.parts).splitlines()
    return [line.strip() for line in lines if JAPANESE.search(line)]


def sentences(paragraph: str) -> Iterator[str]:
    """A paragraph's sentences; what is said in quotation marks is never cut."""
    start = depth = 0
    for i, character in enumerate(paragraph):
        if character in OPENING:
            depth += 1
        elif character in CLOSING:
            depth = max(0, depth - 1)
        last = i + 1 == len(paragraph)
        if last or (depth == 0 and character in ENDS and paragraph[i + 1] not in ENDS + CLOSING):
            if sentence := paragraph[start : i + 1].strip():
                yield sentence
            start = i + 1


def listed(page: str) -> dict[str, tuple[str, str]]:
    """Per story's page in the wiki's list, its title and author."""
    found: dict[str, tuple[str, str]] = {}
    authors = list(AUTHOR.finditer(page))
    for i, author in enumerate(authors):
        end = authors[i + 1].start() if i + 1 < len(authors) else len(page)
        for story in STORY.finditer(page, author.end(), end):
            title = TAG.sub("", story[2]).strip()
            found.setdefault(story[1], (title, TAG.sub("", author[1]).strip()))
    return found


def read_pages(folder: Path, wanted: Container[str] | None = None) -> Iterator[Story]:
    index = folder / f"{LIST}.html"
    if not index.exists():
        return
    for page, (title, author) in listed(index.read_text(encoding="utf-8")).items():
        path = file(folder, page)
        if not path.exists() or (wanted is not None and named(page) not in wanted):
            continue
        html = path.read_text(encoding="utf-8")
        number = PAGE_NUMBER.search(html)
        if number is None or ADULT.search(html):
            continue
        found = tuple(s for paragraph in paragraphs(html) for s in sentences(paragraph))
        if len(found) >= FEWEST_SENTENCES and sum(map(len, found)) <= MOST_CHARACTERS:
            yield Story(page, int(number[1]), title, author, found)


def read_kept(folder: Path) -> Iterator[Story]:
    for path in sorted(folder.glob("*.json")):
        kept = json.loads(path.read_text(encoding="utf-8"))
        yield Story(**kept | {"sentences": tuple(kept["sentences"])})


def read_stories(
    pages: Path = PAGES, kept: Path = KEPT, wanted: Container[str] | None = None
) -> Iterator[Script]:
    """The stories, or those of the wanted names alone."""
    stories = {story.page: story for story in read_pages(pages, wanted)}
    stories |= {
        story.page: story
        for story in read_kept(kept)
        if wanted is None or named(story.page) in wanted
    }
    for story in stories.values():
        yield Script(
            named(story.page),
            STORIES,
            story.number,
            tuple(Utterance("", sentence) for sentence in story.sentences),
            None,
            f"A short story, {story.title}, by {story.author}, set in the world of the SCP"
            " Foundation (財団), which hunts and holds uncanny objects.",
            fiction=True,
        )


def keep(name: str, pages: Path = PAGES, kept: Path = KEPT) -> None:
    """Keeps a story's Japanese as it was when translated."""
    page = name.removeprefix(f"{STORIES.id}-")
    path = kept / f"{path_name(page)}.json"
    if path.exists():
        return
    story = next(read_pages(pages, {name}))
    kept.mkdir(parents=True, exist_ok=True)
    fields = {field: getattr(story, field) for field in Story.__slots__}
    path.write_text(
        json.dumps(fields, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )


def named(page: str) -> str:
    return f"{STORIES.id}-{page}"


def path_name(page: str) -> str:
    return page.replace(":", "_")


def file(folder: Path, page: str) -> Path:
    return folder / f"{path_name(page)}.html"


def fetch(page: str) -> str:
    request = urllib.request.Request(SITE + page, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return answer.read().decode("utf-8")


def fetch_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    index = folder / f"{LIST}.html"
    if not index.exists():
        index.write_text(fetch(LIST), encoding="utf-8")
    pages = listed(index.read_text(encoding="utf-8"))
    left = [page for page in pages if not file(folder, page).exists()]
    print(f"{len(pages)} stories, {len(left)} to fetch", flush=True)
    for page in left:
        try:
            html = fetch(page)
        except OSError as error:
            print(f"{page}: {error}", flush=True)
        else:
            file(folder, page).write_text(html, encoding="utf-8")
        time.sleep(PAUSE_SECONDS)
    print("done")


if __name__ == "__main__":
    console.use_utf8()
    fetch_all(PAGES)
