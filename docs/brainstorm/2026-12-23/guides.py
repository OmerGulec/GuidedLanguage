"""Keeps the text of guide pages in data/guides/, which is not in the repository, so a page is fetched once.
Run from server/: guides.py SITE/NAME URL [SITE/NAME URL ...]. A page already kept is not fetched again."""

import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

GUIDES = Path("../data/guides")
SKIPPED = {"script", "style", "noscript", "svg", "nav", "footer", "form", "iframe"}
BREAKS = {"p", "br", "li", "tr", "div", "h1", "h2", "h3", "h4", "h5", "table", "blockquote", "section"}
PAUSE = 2.0


class Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skipping = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.skipping += tag in SKIPPED
        if tag in BREAKS:
            self.parts.append("\n")
        if tag in ("td", "th"):
            self.parts.append(" | ")
        # Keeps readings apart from the words they stand over: 学生(がくせい).
        if tag == "rt":
            self.parts.append("(")

    def handle_endtag(self, tag: str) -> None:
        self.skipping = max(0, self.skipping - (tag in SKIPPED))
        if tag == "rt":
            self.parts.append(")")
        if tag in BREAKS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)


def text_of(html: str) -> str:
    parser = Text()
    parser.feed(html)
    lines = (" ".join(line.split()) for line in "".join(parser.parts).splitlines())
    return "\n".join(line for line in lines if line)


sys.stdout.reconfigure(encoding="utf-8")
pairs = list(zip(sys.argv[1::2], sys.argv[2::2], strict=True))
for name, url in pairs:
    kept = GUIDES / f"{name}.txt"
    if kept.exists():
        print(f"kept      {name}  {kept.stat().st_size:,} bytes")
        continue
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; lesson-author)"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8", errors="replace")
    except OSError as error:
        print(f"failed    {name}  {error}")
        continue
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(f"{url}\n\n{text_of(html)}\n", encoding="utf-8", newline="\n")
    print(f"fetched   {name}  {kept.stat().st_size:,} bytes")
    time.sleep(PAUSE)
