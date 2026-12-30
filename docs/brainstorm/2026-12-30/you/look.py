"""Pages in the app's look, from the primitives drawn for Today (../../2026-12-28/today/parts.py),
styled without @scope, which a page printer doesn't know: each element carries the name of the
component it belongs to, as Svelte does it."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

TODAY = Path(__file__).resolve().parents[2] / "2026-12-28/today"
sys.path.insert(0, str(TODAY))

import parts  # noqa: E402

UI = parts.UI
FONTS = parts.FONTS
VOID = {"input", "br", "img", "meta"}


def _named(selector: str, name: str) -> str:
    """A component's selector, each part of it holding only for the component's own elements."""
    kept: list[str] = []

    def keep(found: re.Match[str]) -> str:
        kept.append(found[1])
        return f"\x00{len(kept) - 1}\x00"

    selector = re.sub(r":global\(((?:[^()]|\([^()]*\))*)\)", keep, selector)
    out = []
    for word in re.split(r"(\s*[>+~]\s*|\s+)", selector.strip()):
        if not word or re.fullmatch(r"\s*[>+~]?\s*", word) or word.startswith("\x00"):
            out.append(word)
            continue
        plain, colon, rest = word.partition(":")
        out.append(f"{plain}.c-{name}{colon}{rest}")
    return re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m[1])], "".join(out))


def _scoped(css: str, name: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    def rule(found: re.Match[str]) -> str:
        selector = found[1].strip()
        if selector.startswith("@"):
            return found[0]
        return ", ".join(_named(one, name) for one in re.split(r",(?![^()]*\))", selector)) + " {"

    return re.sub(r"([^{};]+)\{", rule, css)


def styles(more: dict[str, str]) -> str:
    out = [(UI / "tokens.css").read_text(encoding="utf-8").replace("/fonts/", "fonts/")]
    for file in sorted(UI.glob("*.svelte")):
        found = re.search(r"<style>(.*)</style>", file.read_text(encoding="utf-8"), re.S)
        if found:
            out.append(_scoped(found[1], file.stem))
    return "\n".join([*out, *(_scoped(css, name) for name, css in more.items())])


def for_width(css: str, phone: bool) -> str:
    """The styles as they hold on one width, for a printer that asks no width."""
    out, at = [], 0
    for found in re.finditer(r"@media \(([^)]*)\)\s*\{", css):
        if found.start() < at:
            continue
        depth, end = 1, found.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(css[end], 0)
            end += 1
        narrow = found[1] == "max-width: 640px" and phone
        out += [css[at : found.start()], css[found.end() : end - 1] if narrow else ""]
        at = end
    return "".join([*out, css[at:]])


class _Naming(HTMLParser):
    """Gives each element the name of the component around it."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.names: list[str] = [""]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        given = dict(attrs)
        name = given.get("data-c") or self.names[-1]
        if name:
            given["class"] = f"{given.get('class') or ''} c-{name}".strip()
        said = "".join(f" {k}" if v is None else f' {k}="{v}"' for k, v in given.items())
        self.out.append(f"<{tag}{said}>")
        if tag not in VOID:
            self.names.append(name)

    def handle_endtag(self, tag: str) -> None:
        if tag not in VOID:
            self.names.pop()
            self.out.append(f"</{tag}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """A shape in a picture, which must end where it stands."""
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        self.out.append(data)

    def handle_entityref(self, name: str) -> None:
        self.out.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.out.append(f"&#{name};")


def named(inner: str) -> str:
    naming = _Naming()
    naming.feed(inner)
    return "".join(naming.out)
