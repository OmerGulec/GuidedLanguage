"""The progress on You, drawn: python3 screens.py OUT. See README.md."""

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

from look import FONTS, for_width, named, parts, styles

HERE = Path(__file__).resolve().parent
KINDS = ["Chats", "Manga", "Talk at work", "Stories", "Visual novels"]
WEEK = 7
# With more days than this, a bar is a week's average.
MOST_BARS = 100
# Answers the learner of the owner's size brought from another app.
BROUGHT = 27_995

FIGURE = """
figure { display: flex; flex-direction: column; gap: var(--space-3); width: 100%; margin: 0 }
.keys { display: flex; flex-direction: column; gap: var(--space-2); margin: 0; padding: 0; list-style: none }
li { display: flex; align-items: baseline; gap: var(--space-3) }
b { flex: none; width: 1.3em; font-size: var(--type-figure); line-height: 1.1; text-align: right }
i { flex: none; align-self: center; width: 1.1rem; height: 1.1rem; background: var(--ink) }
i.part { background: var(--ink-boundary) }
svg { display: block; width: 100%; height: auto; overflow: visible }
.panel { font-size: var(--type-label); font-variant-caps: all-small-caps; letter-spacing: var(--tracking-label) }
.keyed { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 var(--space-4) }
.small { display: flex; align-items: baseline; gap: 0.4em; font-size: var(--type-small); white-space: nowrap }
.small i { width: 0.75rem; height: 0.75rem }
i.missed { background: var(--spot) }
@media (max-width: 640px) { .panel { width: 100% } li { gap: var(--space-2) } }
"""


# A page printer lays nested columns out again and again; the same spacing as plain blocks takes a second.
PRINTED = """
.c-Frame.frame, .c-Frame.page, .c-Content.content > div, .c-Stack, section.c-Section, .choices.c-Section, figure.c-Growth, .keys.c-Growth { display: block }
.c-Stack.tight > * + *, .keys.c-Growth > * + * { margin-top: var(--space-2) }
.c-Stack.normal > * + *, section.c-Section > * + *, .choices.c-Section > * + * { margin-top: var(--space-4) }
.c-Stack.loose > * + * { margin-top: var(--space-5) }
figure.c-Growth > * + * { margin-top: var(--space-3) }
.c-Stack > div, .c-Stack > section, .c-Stack > figure, .choices.c-Section > div { width: 100% }
.c-Link.noted { display: block; width: 100%; white-space: normal } .c-Link.noted > small { display: block }
"""


def mean(day: dict, of: str) -> float:
    return 100 * sum(day[kind][of] for kind in KINDS) / len(KINDS)


def said(day: date) -> str:
    return f"{day.day} {day:%B}"


def scale(top: float) -> int:
    return next(limit for limit in (10, 20, 30, 40, 60, 80, 100) if top <= limit)


def figure(days: list[dict], width: int, phone: bool, remark: str) -> str:
    """How much can be read above, the reviews of the same days below, on one line of time."""
    left, high, low = 34, (170 if phone else 230), (62 if phone else 78)
    small = 13 if phone else 15
    first = date.fromisoformat(days[1]["day"])
    slots = len(days) - 1
    slot = (width - left) / slots

    def at(n: float) -> float:
        return left + n * slot

    limit = scale(max(mean(d, "all") + mean(d, "one") for d in days))

    def up(value: float) -> float:
        return high - value / limit * high

    grid = "".join(
        f'<line x1="{left}" x2="{width}" y1="{up(v):.1f}" y2="{up(v):.1f}" stroke="var(--ink-faint)" stroke-width="1"/>'
        f'<text x="{left - 8}" y="{up(v) + small / 3:.1f}" text-anchor="end" font-size="{small}">{v}</text>'
        for v in range(0, limit + 1, limit // 2)
    )
    whole = [(at(n), up(mean(d, "all"))) for n, d in enumerate(days)]
    either = [(at(n), up(mean(d, "all") + mean(d, "one"))) for n, d in enumerate(days)]

    def area(top: list[tuple[float, float]]) -> str:
        line = " L".join(f"{x:.1f} {y:.1f}" for x, y in top)
        return f"M{left} {high} L{line} L{width} {high} Z"

    gap = " L".join(f"{x:.1f} {y:.1f}" for x, y in whole)
    reading = (
        f'<path d="{area(either)}" fill="var(--ink-boundary)"/><path d="{area(whole)}" fill="var(--ink)"/>'
        f'<path d="M{gap}" fill="none" stroke="var(--paper)" stroke-width="2"/>'
        f'<line x1="{left}" x2="{width}" y1="{high}" y2="{high}" stroke="var(--ink)" stroke-width="1.5"/>'
    )

    worked = [(day.get("reviews", 0), day.get("right", 0)) for day in days[1:]]
    if slots > MOST_BARS:
        weeks = [worked[n : n + WEEK] for n in range(0, slots, WEEK)]
        worked = [(sum(a for a, _ in week) / len(week), sum(r for _, r in week) / len(week)) for week in weeks]
        slot *= WEEK
    most = max(asked for asked, _ in worked)
    cap = next(limit for limit in (10, 20, 50, 100, 200, 300) if most <= limit * 1.05)
    thick = min(slot - (2 if slot > 5 else 0.6), 20)
    bars = [f'<text x="{left - 8}" y="{small * 0.7:.1f}" text-anchor="end" font-size="{small}">{cap}</text>',
            f'<line x1="{left}" x2="{width}" y1="0" y2="0" stroke="var(--ink-faint)" stroke-width="1"/>']
    for n, (asked, right) in enumerate(worked):
        if not asked:
            continue
        x = left + n * slot + (slot - thick) / 2
        wide = min(thick, width - x)
        tall, held = asked / cap * low, right / cap * low
        bars.append(f'<rect x="{x:.1f}" y="{low - held:.1f}" width="{wide:.1f}" height="{held:.1f}" fill="var(--ink)"/>')
        if asked > right:
            bars.append(f'<rect x="{x:.1f}" y="{low - tall:.1f}" width="{wide:.1f}" height="{max(tall - held - 1, 1):.1f}" fill="var(--spot)"/>')
    bars.append(f'<line x1="{left}" x2="{width}" y1="{low}" y2="{low}" stroke="var(--ink)" stroke-width="1.5"/>')

    slot = (width - left) / slots
    ticks, foot, clear = [], low + small * 1.5, -1000.0
    for n in range(slots):
        day = first + timedelta(days=n)
        if slots <= 2 * WEEK * 3:
            step = 1 if slots <= WEEK else WEEK
            if n % step:
                continue
            name = said(day) if n == 0 else str(day.day) if day.day > step else said(day)
        elif day.day == 1 or n == 0:
            name = f"{day:%B}" if day.day == 1 else said(day)
        else:
            continue
        x = at(n) + (slot / 2 if slots <= WEEK else 0)
        if x < clear or x + small * 0.55 * len(name) > width + 4:
            continue
        clear = x + small * 0.6 * len(name) + 14
        ticks.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{low}" y2="{low + 5}" stroke="var(--ink)" stroke-width="1"/>'
                     f'<text x="{x:.1f}" y="{foot:.1f}" font-size="{small}">{name}</text>')

    now = days[-1]
    all_known, but_one = round(mean(now, "all")), round(mean(now, "one"))
    keys = (
        f'<ul class="keys"><li><i></i><b>{all_known}</b><span>where you know everything</span></li>'
        f'<li><i class="part"></i><b>{but_one}</b><span>more where one thing is missing</span></li></ul>'
    )
    svg = 'font-family="Schola, serif" fill="var(--ink)"'
    top = small / 2
    return (
        f'<figure data-c="Growth">{keys}{parts.text(remark) if remark else ""}'
        f'<svg viewBox="0 {-top} {width} {high + top + 2}" width="{width}" height="{high + top + 2}" {svg} role="img" aria-label="Lines of 100, day by day">{grid}{reading}</svg>'
        f'<div class="keyed"><span class="panel">Reviews a day{", by week" if slots > MOST_BARS else ""}</span>'
        f'<span class="small"><i></i>right first time</span><span class="small"><i class="missed"></i>missed</span></div>'
        f'<svg viewBox="0 {-top} {width} {foot + top + 5}" width="{width}" height="{foot + top + 5:.1f}" {svg} role="img" aria-label="Reviews, day by day">{"".join(bars)}{"".join(ticks)}</svg>'
        "</figure>"
    )


def by_kind(now: dict) -> str:
    rows = "".join(
        f'<tr><th>{kind}</th><td>{round(100 * now[kind]["all"])}</td><td>{round(100 * now[kind]["one"])}</td></tr>'
        for kind in KINDS
    )
    head = "<thead><tr><td></td><th>Everything</th><th>One missing</th></tr></thead>"
    return f'<table data-c="Tally">{head}<tbody>{rows}</tbody></table>'


def right_share(days: list[dict]) -> int:
    week = days[1:][-WEEK:]
    return round(100 * sum(day.get("right", 0) for day in week) / sum(day.get("reviews", 0) for day in week))


def last_week(days: list[dict]) -> str:
    week = days[1:][-WEEK:]
    total = {of: sum(day.get(of, 0) for day in week) for of in ("reviews", "right", "new", "read")}
    return (
        f'{total["reviews"]:,} reviews, {right_share(days)} of every 100 right first time. '
        f'{total["new"]} new words and grammar points. {total["read"]:,} words read.'
    )


def section(title: str, *inner: str) -> str:
    return f'<section data-c="Section"><h2>{title}</h2><div class="choices">{"".join(inner)}</div></section>'


def you(days: list[dict], phone: bool, remark: str, answers: str, since: str = "") -> str:
    text, label, link, stack = parts.text, parts.label, parts.link, parts.stack
    missed = 100 - right_share(days)
    planned = "About one in ten missed is as planned." if 5 <= missed <= 15 else ""
    left = figure(days, 350 if phone else 687, phone, remark)
    right = stack(
        stack(label("By kind of text"), by_kind(days[-1]), gap="tight", wide=True),
        stack(label("The last 7 days"), text(f"{last_week(days)} {planned}"), gap="tight"),
        stack(
            label("How this is counted"),
            text(
                "Lines from the Library, as many of each kind, with readings printed over kanji you don't know yet. "
                f"Words and grammar both count. {since}The app goes by your answers. Whether you understood a line, it can't tell.",
                "small",
            ),
            gap="tight",
        ),
        gap="loose",
        wide=True,
    )
    saved = section(
        "Your answers",
        text(answers),
        link("Save a copy", note="A file with all of them, to keep somewhere else. One command on the PC puts them back. Last saved 20 December."),
    )
    settings = section(
        "How Japanese is shown",
        parts.choice("Colour", ["What each word does", "What you know", "None"], 0),
        text("And the rest of the settings, as they are now.", more="italic"),
    )
    page = stack(section("Of 100 lines of real Japanese", parts.beside(left, right)), saved, settings, gap="loose", wide=True)
    return parts.frame(parts.band("You", note='<a href="#">Settings</a>') + parts.content(page), current="You")


def learner(name: str, days: int | None = None) -> list[dict]:
    return json.loads((HERE / "days.json").read_text(encoding="utf-8"))[name][:days]


def screens() -> dict[str, tuple[str, bool, int]]:
    """Each screen's page, whether it is a phone's, and how tall it is."""
    size, beginner, back = learner("owner size", 19), learner("beginner", 7), learner("after a break")
    every_word = round(mean(size[-1], "words"))
    grammar = f"You know every word in {every_word} of them, but not always the grammar yet."
    words = f"You know {round(mean(beginner[-1], 'token'))} of every 100 words in them."
    def answered(days: list[dict], brought: int = 0) -> str:
        total = f"{brought + sum(day.get('answers', 0) for day in days):,} so far"
        return f"{total}, {brought:,} of them from Renshuu." if brought else f"{total}."

    lines = [mean(day, "all") + mean(day, "one") for day in back]
    away = [n for n, day in enumerate(back) if n and not day["reviews"] and not day["new"]]
    returned = (
        f"After {len(away)} days away you were down to {round(lines[away[-1]])}, counting both. Now you're at {round(lines[-1])}."
    )
    since = "The first weeks also show what you still knew from Renshuu. "
    later = learner("owner size")
    return {
        "laptop": (you(size, False, grammar, answered(size, BROUGHT), since), False, 4000),
        "phone": (you(size, True, grammar, answered(size, BROUGHT), since), True, 4000),
        "beginner": (you(beginner, True, words, answered(beginner)), True, 4000),
        "break": (you(back, True, returned, answered(back)), True, 4000),
        "later": (you(later, False, "", answered(later, BROUGHT), since), False, 4000),
    }


def page(inner: str, phone: bool, printed: bool, height: int) -> str:
    look = styles({"Growth": FIGURE}).replace("(hover: none)", "(max-width: 640px)")
    look += "p a, h1 + span a { color: inherit; text-underline-offset: 4px }"
    if printed:
        width = 390 if phone else 1280
        colours = dict(re.findall(r"(--[a-z-]+): (#[0-9a-f]{6});", look))
        inner = re.sub(r"var\((--[a-z-]+)\)", lambda m: colours.get(m[1], m[0]), inner)
        look = for_width(look, phone) + f"@page {{ size: {width}px {height}px; margin: 0 }} .c-Frame.frame {{ min-height: 0 }}"
        look += PRINTED
        if phone:
            # The bar of places stands at the foot of a phone's screen; here, of its page.
            look += ".c-Frame.frame { height: auto } main.c-Frame { padding-bottom: var(--space-5) }"
            inner = re.sub(r"(<nav>.*?</nav>)(<main>.*</main>)", r"\2\1", inner, flags=re.S)
    else:
        # A drawing: it scrolls, and nothing in it can be pressed.
        look += "a, button, label, input { pointer-events: none }"
    head = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
    return f'<!doctype html><html lang="en"><head>{head}<title>You</title><style>{look}</style></head><body>{named(inner)}</body></html>'


def main(out: Path, *only: str) -> None:
    import pypdfium2
    from PIL import Image, ImageChops
    from weasyprint import HTML

    out.mkdir(parents=True, exist_ok=True)
    (out / "fonts").mkdir(exist_ok=True)
    for font in FONTS.glob("*.otf"):
        (out / "fonts" / font.name).write_bytes(font.read_bytes())
    for name, (inner, phone, height) in screens().items():
        if only and name not in only:
            continue
        (out / f"{name}.html").write_text(page(inner, phone, False, height), encoding="utf-8", newline="\n")
        pdf = HTML(string=page(inner, phone, True, height), base_url=str(out)).write_pdf()
        drawn = pypdfium2.PdfDocument(pdf)
        picture = drawn[0].render(scale=4 / 3 * (2 if phone else 1.5)).to_pil().convert("RGB")
        ground = Image.new("RGB", picture.size, "white")
        bottom = ImageChops.difference(picture, ground).getbbox()[3]
        cut = bottom if phone else bottom + 40
        picture.crop((0, 0, picture.width, cut)).save(out / f"{name}.png")
    if not only:
        (out / "index.html").write_text(board(), encoding="utf-8", newline="\n")
        for title, parts_of in SHEETS.items():
            sheet(out, title, parts_of)


BOARD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The You page, drawn</title>
<meta name="claude:search" content="Drawings of one page of a Japanese reading app, called You: of 100 lines of real Japanese, in how many a learner knows everything, day by day, with the reviews of each day under it. Four made-up learners, on a phone and on a laptop. Black on white, like a printed manual. A mock-up to look at; nothing on it can be pressed.">
<meta name="viewport" content="width=device-width, initial-scale=1"><style>TOKENS
body { background: #cccccc } main { max-width: 1320px; margin: 0 auto; padding: 24px 12px 48px }
h1 { margin: 0; font-size: var(--type-title); line-height: 1.2 } h2 { margin: 40px 0 4px; font-size: var(--type-lead); line-height: 1.2 }
p { margin: 8px 0 0; max-width: 40em } section > div { margin-top: 16px }
.phones { display: flex; flex-wrap: wrap; gap: 24px } figure { width: 390px; max-width: 100%; margin: 0 } figcaption { margin-bottom: 8px }
.phones iframe { display: block; width: 100%; height: 844px } iframe { border: 0; background: #fff }
.wide { overflow: auto } .wide div { overflow: hidden } .wide iframe { width: 1280px; height: 1230px; transform-origin: 0 0 }
</style></head><body><main><h1>The You page, drawn</h1>
<p>Four made-up learners, simulated on the app's own library. Nothing here can be pressed, but each screen scrolls.</p>
<section><h2>On a phone</h2><div class="phones">PHONES</div></section>
<section><h2>On a laptop, 1,400 words brought along, the 18th day</h2><div class="wide"><div><iframe src="laptop.html" title="You on a laptop"></iframe></div></div></section>
<section><h2>The same learner in March</h2><div class="wide"><div><iframe src="later.html" title="You in March"></iframe></div></div></section>
</main><script>{
const fit = () => { for (const box of document.querySelectorAll('.wide')) {
  const scale = Math.max(0.55, Math.min(1, box.clientWidth / 1280)), inner = box.firstElementChild;
  inner.style.width = `${1280 * scale}px`; inner.style.height = `${1230 * scale}px`;
  inner.firstElementChild.style.transform = `scale(${scale})`; } };
addEventListener('resize', fit); fit(); }</script></body></html>
"""
CAPTIONS = {
    "phone": "1,400 words brought along, 200 reviews a day, the 18th day",
    "beginner": "From nothing, the first week",
    "break": "Back from 40 days away",
}


def board() -> str:
    """Every screen on one page, for a browser."""
    phones = "".join(
        f'<figure><figcaption>{said}</figcaption><iframe src="{name}.html" title="{said}"></iframe></figure>'
        for name, said in CAPTIONS.items()
    )
    tokens = (parts.UI / "tokens.css").read_text(encoding="utf-8").replace("/fonts/", "fonts/")
    return BOARD.replace("TOKENS", tokens).replace("PHONES", phones)


# What the owner looks at first: screens side by side, each from the top down to a height.
SHEETS = {
    "1 You, on a laptop": [("laptop", 1840)],
    "2 On a phone, your size, the first week, back from a break": [("phone", 2050), ("beginner", 2050), ("break", 2050)],
    "3 The same page in March": [("later", 1840)],
    "4 The whole page on a phone": [("phone", 9999)],
}


def sheet(out: Path, title: str, shown: list[tuple[str, int]]) -> None:
    from PIL import Image

    pictures = [Image.open(out / f"{name}.png") for name, _ in shown]
    pictures = [p.crop((0, 0, p.width, min(p.height, tall))) for p, (_, tall) in zip(pictures, shown, strict=True)]
    edge = 24
    width = sum(p.width for p in pictures) + edge * (len(pictures) + 1)
    whole = Image.new("RGB", (width, max(p.height for p in pictures) + 2 * edge), "#cccccc")
    at = edge
    for picture in pictures:
        whole.paste(picture, (at, edge))
        at += picture.width + edge
    whole.save(out / f"{title}.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
