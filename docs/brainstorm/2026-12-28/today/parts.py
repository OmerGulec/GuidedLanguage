"""The app's own primitives as HTML, for drawings: each has the markup of its file in web/src/ui and
takes its styles from there, so a drawing looks as the app does without being built from it. Those the
drawings propose, Steps with two numbers and Cards, have their styles here."""

import html
import re
from pathlib import Path

UI = Path(__file__).resolve().parents[4] / "web/src/ui"
FONTS = UI.parents[1] / "static/fonts"

# In place of web/src/ui/Steps.svelte: the name starts a step, the number opens what is behind it.
STEPS = """
ol { box-sizing: border-box; width: 100%; max-width: 34rem; margin: 0; padding: var(--space-2) 0;
  border-top: var(--rule) solid var(--ink); border-bottom: var(--rule) solid var(--ink); list-style: none }
li { display: grid; grid-template-columns: 1.6rem 1fr auto; align-items: baseline; column-gap: var(--space-3);
  padding: var(--space-2) var(--space-2) }
.number, .unit { font-size: var(--type-label) }
.name { font-size: var(--type-lead) }
a { color: var(--ink); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 4px }
[aria-current=step] .name { font-weight: 700 }
b { font-size: var(--type-figure) }
b a[aria-current] { padding: 0 0.3em; background: var(--ink); color: var(--paper); text-decoration: none }
.unit { font-variant-caps: all-small-caps; letter-spacing: var(--tracking-label) }
small { grid-column: 2 / -1; font-size: var(--type-small) }
"""

CARDS = """
ul { display: grid; grid-template-columns: repeat(auto-fill, minmax(17rem, 1fr)); gap: var(--space-3);
  width: 100%; margin: 0; padding: 0; list-style: none }
ul.covered { grid-template-columns: repeat(auto-fill, minmax(9.2rem, 1fr)) }
.covered .answers { font-size: 0.7rem }
li { display: flex }
li > * { display: flex; flex-direction: column; box-sizing: border-box; width: 100%; padding: var(--space-3);
  border: var(--rule-hair) solid var(--ink); color: var(--ink); text-decoration: none }
.read { min-height: 1.5em; font-family: var(--mincho); font-size: var(--type-label); line-height: 1.5 }
.read:empty { display: none }
.high { border-top: var(--rule-light) solid var(--ink) }
.drops { border-right: var(--rule-light) solid var(--ink) }
.written { font-family: var(--mincho); font-size: 2.2rem; line-height: 1.25 }
.long { font-size: var(--type-lead); line-height: 1.8 }
.covered .written { font-size: var(--type-title) }
.means { margin-top: var(--space-1); line-height: 1.3 }
.why { margin-top: var(--space-2); font-size: var(--type-small); line-height: 1.35 }
.foot { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0 var(--space-3);
  margin-top: auto; padding-top: var(--space-2) }
.answers { font-family: var(--mincho); font-size: 0.8rem; letter-spacing: 0.1em }
.answers i, s { color: var(--spot); font-style: normal }
.note { font-size: var(--type-label); font-variant-caps: all-small-caps; letter-spacing: var(--tracking-label) }
[lang=ja] { font-family: var(--mincho) }
@media (max-width: 640px) { .written { font-size: 1.9rem } .covered .written { font-size: 1.35rem }
  .covered li > * { padding: var(--space-2) } .covered .answers { letter-spacing: 0.04em } }
"""


def _scoped(name: str, css: str) -> str:
    """Styles that reach a primitive's own markup, its outermost element too, and not what it holds,
    as Svelte's do."""

    def both(rule: re.Match[str]) -> str:
        selector, brace = rule[1].strip(), rule[2]
        if selector.startswith("@"):
            return rule[0]
        reached = []
        for one in re.split(r",(?![^()]*\))", selector):
            plain, colons, drawn = one.strip().partition("::")
            reached += [f":scope:is({plain}){colons}{drawn}", f":scope :is({plain}){colons}{drawn}"]
        return f"\n{', '.join(reached)} {brace}"

    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"([^{};]+)(\{)", both, css)
    return f'@scope ([data-c="{name}"]) to (:scope [data-c]) {{ {css} }}'


def styles() -> str:
    tokens = (UI / "tokens.css").read_text().replace("url('/fonts/", f"url('file://{FONTS}/")
    out = [tokens]
    for file in sorted(UI.glob("*.svelte")):
        found = re.search(r"<style>(.*)</style>", file.read_text(), re.S)
        if found and file.stem != "Steps":
            out.append(_scoped(file.stem, re.sub(r":global\((.*?)\)(?=[\s,{:>])", r"\1", found[1])))
    return "\n".join([*out, _scoped("Steps", STEPS), _scoped("Cards", CARDS)])


def text_of(said: str) -> str:
    """English with its Japanese set as Japanese."""
    japanese = r"([\u3001-\u3002\u3005\u3041-\u30ff\u3400-\u4dbf\u4e00-\u9fff]+)"
    return re.sub(japanese, r'<span lang="ja" style="font-family: var(--mincho)">\1</span>', said)


def stack(*parts: str, gap: str = "normal", wide: bool = False) -> str:
    """Wide where what it holds would not fill the page by itself."""
    return f'<div data-c="Stack" class="{gap}" style="{"width: 100%" if wide else ""}">{"".join(parts)}</div>'


def text(said: str, size: str = "body", more: str = "") -> str:
    return f'<p data-c="Text" class="{size} {more}">{said}</p>'


def label(said: str) -> str:
    return f'<span data-c="Label">{said}</span>'


def japanese(said: str, size: str = "body") -> str:
    return f'<span data-c="Japanese" lang="ja" class="{size}">{said}</span>'


def link(said: str, note: str | None = None, key: str | None = None) -> str:
    kbd = f"<kbd>{key}</kbd>" if key else ""
    if note is None and key is None:
        return f'<a data-c="Link" href="#">{said}</a>'
    small = f"<small>{note}</small>" if note else ""
    return f'<button data-c="Link" class="{"noted" if note else ""}"><span>{said}</span>{kbd}{small}</button>'


def key(said: str, on: str | None = None, quiet: bool = False) -> str:
    kbd = f"<kbd>{on}</kbd>" if on else ""
    return f'<button data-c="Key" class="{"quiet" if quiet else ""}">{said}{kbd}</button>'


def band(title: str, note: str | None = None, progress: int | None = None) -> str:
    said = f"<span>{note}</span>" if note else ""
    head = f'<header data-c="Band" class="{"ruled" if progress is None else ""}"><h1>{title}</h1>{said}</header>'
    if progress is None:
        return head
    return f'{head}<div data-c="Band"><div class="progress"><div style="width: {progress}%"></div></div></div>'


def content(*parts: str, actions: str = "") -> str:
    held = f'<div class="actions more">{actions}</div>' if actions else ""
    # Two roots in one component, so each carries its name.
    return f'<div data-c="Content" style="display: contents"><div class="content"><div>{"".join(parts)}</div></div>{held}</div>'


def frame(inner: str, current: str = "Today") -> str:
    places = "".join(
        f'<a href="#" {"aria-current=page" if p == current else ""}>{p}</a>' for p in ("Today", "Library", "Dictionary", "You")
    )
    return f'<div data-c="Frame" class="frame"><nav>{places}</nav><main><div class="page">{inner}</div></main></div>'


def facing(left: str, right: str) -> str:
    return f'<div data-c="Facing" class="facing"><div class="left">{left}</div><div>{right}</div></div>'


def beside(one: str, other: str) -> str:
    return f'<div data-c="Beside" class="both"><div>{one}</div><div>{other}</div></div>'


def steps(rows: list[dict], current: int | None) -> str:
    out = []
    for n, row in enumerate(rows):
        name = row["name"] if row.get("done") else f'<a href="#">{row["name"]}</a>'
        amount = f"{row['amount']:,}"
        if row.get("lists", True):
            amount = f'<a href="#" {"aria-current=true" if row.get("open") else ""}>{amount}</a>'
        small = f"<small>{text_of(row['said'])}</small>" if row.get("said") else ""
        now = "aria-current=step" if n == current else ""
        out.append(
            f'<li {now}><span class="number">{n + 1}</span><span class="name">{name}</span>'
            f'<span><b>{amount}</b> <span class="unit">{row["unit"]}</span></span>{small}</li>'
        )
    return f'<ol data-c="Steps">{"".join(out)}</ol>'


def mark(standing: str | None) -> str:
    sign = {"held": "○", "fading": "△", "missed": "×", None: ""}[standing]
    return f'<span data-c="Mark" class="{standing or ""}">{sign}</span>'


def tally(rows: list[tuple[str, str | None, str, str]]) -> str:
    """Words beside grammar, as the Dictionary's front has them: a name, its mark, and the two
    amounts; a row without a mark is part of the one above it."""
    body = "".join(
        f'<tr><th class="{"" if standing else "part"}">{mark(standing) if standing else ""}{name}</th><td>{words}</td><td>{grammar}</td></tr>'
        for name, standing, words, grammar in rows
    )
    return f'<table data-c="Tally"><thead><tr><td></td><th>Words</th><th>Grammar</th></tr></thead><tbody>{body}</tbody></table>'


MORA = re.compile(r".[ゃゅょぁぃぅぇぉ]?")


def said_so(reading: str, accent: int | None) -> str:
    """A reading with the line of its pitch, as web/src/ui/accent.ts cuts it."""
    if accent is None:
        return reading
    moras = MORA.findall(reading)
    start, end = (0 if accent == 1 else 1), (accent or len(moras))
    high = "".join(moras[start:end])
    drops = " drops" if accent else ""
    line = f'<span class="high{drops}">{high}</span>' if high else ""
    return "".join(moras[:start]) + line + "".join(moras[end:])


ANSWERS_SAY = f'{mark("held")}right, {mark("missed")}missed, the newest on the right.'


def answers(given: str) -> str:
    """The last answers, o right and x missed, oldest first."""
    marks = "".join("○" if a == "o" else "<i>×</i>" for a in given)
    return f'<span class="answers" role="img" aria-label="Missed {given.count("x")} of the last {len(given)} times">{marks}</span>'


def cards(shown: list[dict], covered: bool = False) -> str:
    out = []
    for card in shown:
        parts = []
        if not covered:
            parts.append(f'<span class="read" lang="ja">{said_so(card.get("reading") or "", card.get("accent"))}</span>')
        size = "written long" if len(card["written"]) > 7 else "written"
        parts.append(f'<span class="{size}" lang="ja">{card["written"]}</span>')
        if not covered:
            parts.append(f'<span class="means">{card["means"]}</span>')
        if card.get("why"):
            parts.append(f'<span class="why">{text_of(card["why"])}</span>')
        foot = (answers(card["answers"]) if card.get("answers") else "") + (f'<span class="note">{card["note"]}</span>' if card.get("note") else "")
        if foot:
            parts.append(f'<span class="foot">{foot}</span>')
        # What is not answered yet opens nothing: its page has the answer.
        opened = ("<div>", "</div>") if covered else ('<a href="#">', "</a>")
        out.append(f"<li>{opened[0]}{''.join(parts)}{opened[1]}</li>")
    return f'<ul data-c="Cards" class="{"covered" if covered else ""}">{"".join(out)}</ul>'


def mark_key(unmet: bool = True) -> str:
    said = "".join(f"<span>{mark(s)}{n}</span>" for s, n in (("held", "Known"), ("fading", "Fading"), ("missed", "Missed last time")))
    return f'<p data-c="MarkKey" class="wide">{said}{"<span>No mark: not met yet</span>" if unmet else ""}</p>'


def entries(rows: list[tuple]) -> str:
    """Rows of the Dictionary: standing, written, reading, meaning, note."""
    out = []
    for standing, written, reading, means, *note in rows:
        read = f'<span class="reading" lang="ja">{reading}</span>' if reading else ""
        said = f'<span class="note">{note[0]}</span>' if note else ""
        out.append(
            f'<li><a href="#">{mark(standing)}<span class="entry"><span class="written opens" lang="ja">{written}</span>'
            f'<span class="said">{read}{means}</span></span>{said}</a></li>'
        )
    return f'<ul data-c="Entries" class="words">{"".join(out)}</ul>'


def fold(title: str, note: str, inner: str, open: bool = True) -> str:
    return (
        f'<section data-c="Fold"><h2><button><span class="arrow {"open" if open else ""}"></span>'
        f'<span class="title">{title}</span><span class="note">{note}</span></button></h2>{inner if open else ""}</section>'
    )


def search(name: str, typed: str) -> str:
    return (
        f'<div data-c="Search"><label><span>{name}</span><input value="{html.escape(typed)}" style="font-family: var(--serif)"></label>'
        f"{link('Clear')}</div>"
    )


def field(name: str, typed: str, small: str = "") -> str:
    note = f'<span style="font-size: var(--type-small); font-variant-caps: normal; letter-spacing: 0">{small}</span>' if small else ""
    return f'<label data-c="Field" style="width: 100%; max-width: 34rem"><span>{name}</span><input value="{html.escape(typed)}">{note}</label>'


def answer_box(name: str, typed: str) -> str:
    return f'<form data-c="Answer"><label><span>{name}</span><input lang="ja" value="{typed}"></label></form>'


def verdict(right: bool, said: str) -> str:
    return f'<div data-c="Verdict"><span class="{"" if right else "wrong"}">{"○" if right else "×"}</span><p>{said}</p></div>'


def passage(before: str, marked: str, after: str, size: str = "line") -> str:
    return f'<p data-c="Passage" lang="ja" class="{size}">{before}<mark>{marked}</mark>{after}</p>'


def choice(legend: str, options: list[str], picked: int) -> str:
    rows = "".join(
        f'<label data-c="Labelled"><input type="radio" name="m" {"checked" if n == picked else ""}><span>{o}</span></label>' for n, o in enumerate(options)
    )
    return f'<fieldset data-c="Choice"><legend>{legend}</legend>{rows}</fieldset>'


def page(inner: str, phone: bool) -> str:
    """A phone has no keyboard to hint at, and the browser that draws has no pointer to tell it so."""
    head = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
    look = styles().replace("(hover: none)", "all" if phone else "not all")
    links = "p a { color: inherit; font-weight: 700; text-underline-offset: 4px }"
    return f'<!doctype html><html lang="en"><head>{head}<style>{look}{links}</style></head><body>{inner}</body></html>'
