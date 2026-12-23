"""Keeps the text of guide pages in data/guides/, which is not in the repository, so a page is fetched once.
Run from server/:
  guides.py SITE/NAME URL [SITE/NAME URL ...]   keeps each page; one already kept is not fetched again
  guides.py --links SITE URL                    keeps the page's links as data/guides/SITE/links.tsv (text, URL)"""

import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

GUIDES = Path("../data/guides")
SKIPPED = {"script", "style", "noscript", "svg", "iframe"}
BREAKS = {"p", "br", "li", "tr", "div", "h1", "h2", "h3", "h4", "h5", "table", "blockquote", "section"}
# The line where each site's lesson ends and its menu, word list or comments begin.
ENDS = {
    "imabi": {"Beginners 1"},
    "tofugu": {"Vocabulary", "Sources and Additional Readings"},
    "bunpro": {"Vocab Coverage"},
    "taekim": {"Guide to Japanese grammar"},
}
PAUSE = 2.0


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skipping = 0
        self.parts: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.href: str | None = None
        self.label: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.skipping += tag in SKIPPED
        if tag in BREAKS:
            self.parts.append("\n")
        if tag in ("td", "th"):
            self.parts.append(" | ")
        # Keeps readings apart from the words they stand over: 学生(がくせい).
        if tag == "rt":
            self.parts.append("(")
        if tag == "a":
            self.href, self.label = dict(attrs).get("href"), []

    def handle_endtag(self, tag: str) -> None:
        self.skipping = max(0, self.skipping - (tag in SKIPPED))
        if tag == "rt":
            self.parts.append(")")
        if tag in BREAKS:
            self.parts.append("\n")
        if tag == "a" and self.href:
            self.links.append((" ".join("".join(self.label).split()), self.href))
            self.href = None

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)
            self.label.append(data)


def read(url: str) -> Page:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; lesson-author)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
    page = Page()
    page.feed(html)
    return page


def lesson(page: Page, site: str) -> str:
    lines = [" ".join(line.split()) for line in "".join(page.parts).splitlines()]
    lines = [line for line in lines if line]
    ends = ENDS.get(site, set())
    # A page's own table of contents may name its last sections, so an end counts only past the start.
    end = next((n for n, line in enumerate(lines) if n > 40 and line in ends), len(lines))
    return "\n".join(lines[:end])


def keep_links(site: str, url: str) -> None:
    rows = {urljoin(url, href): text for text, href in read(url).links if text and not href.startswith("#")}
    kept = GUIDES / site / "links.tsv"
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text("".join(f"{text}\t{link}\n" for link, text in rows.items()), encoding="utf-8", newline="\n")
    print(f"{len(rows)} links in {kept}")


def keep_page(name: str, url: str) -> None:
    kept = GUIDES / f"{name}.txt"
    if kept.exists():
        print(f"kept      {name}")
        return
    try:
        text = lesson(read(url), name.split("/")[0])
    except OSError as error:
        print(f"failed    {name}  {error}")
        return
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(f"{url}\n\n{text}\n", encoding="utf-8", newline="\n")
    print(f"fetched   {name}  {len(text):,} characters")
    time.sleep(PAUSE)


sys.stdout.reconfigure(encoding="utf-8")
if sys.argv[1] == "--links":
    keep_links(*sys.argv[2:4])
else:
    for name, url in zip(sys.argv[1::2], sys.argv[2::2], strict=True):
        keep_page(name, url)
