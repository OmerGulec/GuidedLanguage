"""The way in, drawn: python3 screens.py OUT [NAME...]. See README.md."""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "2026-12-30/you"))

from look import FONTS, for_width, named, parts, styles  # noqa: E402

text, stack, key, link, band = parts.text, parts.stack, parts.key, parts.link, parts.band
PHONE, LAPTOP = (390, 844), (1280, 800)

# New primitives: a box for many lines, and words to tick. The boxes and ticks are drawn by hand, since
# a page printer shows none of a form's own.
LINES = """
div { display: block; width: 100%; max-width: 34rem }
.name { display: block; margin-bottom: var(--space-1); font-size: var(--type-label); font-variant-caps: all-small-caps; letter-spacing: var(--tracking-label) }
.box { display: block; box-sizing: border-box; width: 100%; padding: var(--space-2) var(--space-3); border: var(--rule-light) solid var(--ink); overflow: hidden }
.box p { margin: 0; font-family: var(--mincho); font-size: var(--type-body); line-height: 1.6 }
.one { min-height: var(--tap-height); padding-top: 0.55rem }
.note { display: block; margin-top: var(--space-1); font-size: var(--type-small) }
"""
TICKS = """
table { width: 100%; border-collapse: collapse }
td { padding: 0.3rem 0; vertical-align: top; line-height: 1.3 }
.typed { width: 5.2rem; padding-right: var(--space-2); font-family: var(--mincho); font-size: var(--type-lead); line-height: 1.2 }
.first td { border-top: var(--rule-hair) solid var(--ink-faint); padding-top: 0.5rem }
.last td { padding-bottom: 0.5rem }
.mark { width: 1.9rem }
i { display: inline-block; box-sizing: border-box; width: 1.1rem; height: 1.1rem; margin-top: 0.15rem; border: var(--rule-light) solid var(--ink); font-family: "Noto Sans CJK JP"; font-style: normal; font-size: 0.8rem; font-weight: 700; line-height: 0.95rem; text-align: center }
i.on { background: var(--ink); color: var(--paper) }
.written { font-family: var(--mincho); font-size: var(--type-lead); line-height: 1.2; margin-right: var(--space-2); white-space: nowrap }
.read { font-family: var(--mincho); font-size: var(--type-small); margin-right: var(--space-2); white-space: nowrap }
"""
PRINTED = """
.c-Frame.frame, .c-Frame.page, .c-Content.content > div, .c-Stack, section.c-Section, .choices.c-Section { display: block !important }
.c-Stack.tight > * + * { margin-top: var(--space-2) !important }
.c-Stack.normal > * + * { margin-top: var(--space-4) !important }
.c-Stack.loose > * + * { margin-top: var(--space-5) !important }
.c-Frame.frame { min-height: 0; height: auto } main.c-Frame { padding-bottom: 0 }
section.c-Fold { width: 100% } h2.c-Fold { margin: 0 }
button.c-Fold { display: table !important; width: 100%; min-height: 0; padding: 0.6rem 0 }
button.c-Fold > span { display: table-cell; vertical-align: baseline }
.arrow.c-Fold { width: 1.3em; border: 0 } .note.c-Fold { width: 5rem; text-align: right }
.kana { font-family: var(--mincho); font-size: var(--type-title) }
rt { font-size: 0.5em; line-height: 1 } .c-Prose ul { padding-left: var(--space-4) } .c-Prose p, .c-Prose ul { margin: 0 0 var(--space-3) } .c-Prose li, .c-Prose p { line-height: 1.7 }
.c-Text a, .c-Band a { color: inherit; text-underline-offset: 4px }
li.c-Steps { display: table !important; table-layout: fixed; box-sizing: border-box; width: 100% } li.c-Steps > span { display: table-cell; vertical-align: baseline }
li.c-Steps > .number { width: 2.1rem } li.c-Steps > span:last-child { width: 9rem; text-align: right }
ruby { position: relative; display: inline-block; line-height: 1.5 } rt { position: absolute; top: -0.95em; left: -1em; right: -1em; text-align: center; white-space: nowrap }
"""


def japanese(said: str, size: str = "body") -> str:
    return parts.japanese(said, size)


def lines(name: str, pasted: list[str], tall: int, note: str = "") -> str:
    shown = "".join(f"<p>{line}</p>" for line in pasted)
    said = f'<span class="note">{note}</span>' if note else ""
    return f'<div data-c="Lines"><span class="name">{name}</span><div class="box" style="height: {tall}px">{shown}</div>{said}</div>'


def field(name: str, typed: str, note: str = "") -> str:
    said = f'<span class="note">{note}</span>' if note else ""
    return f'<div data-c="Lines"><span class="name">{name}</span><span class="box one">{typed}</span>{said}</div>'


def notice(said: str) -> str:
    return f'<div data-c="Notice">{said}</div>'


def ticks(rows: list) -> str:
    """What was pasted, and beside it each word it may be, the first ticked."""
    out = []
    for typed, words in rows:
        for n, (written, read, means) in enumerate(words):
            edge = " ".join(["first"] * (n == 0) + ["last"] * (n == len(words) - 1))
            beside = f'<td class="typed" rowspan="{len(words)}" lang="ja">{typed}</td>' if n == 0 else ""
            tick = '<i class="on">✓</i>' if n == 0 else "<i></i>"
            reading = f'<span class="read" lang="ja">{read}</span>' if read and read != typed else ""
            out.append(
                f'<tr class="{edge}">{beside}<td class="mark">{tick}</td>'
                f'<td><span class="written" lang="ja">{written}</span>{reading}{means}</td></tr>'
            )
    return f'<table data-c="Ticks"><tbody>{"".join(out)}</tbody></table>'


def screen(head: str, body: str, keys: str, current: str | None = None) -> str:
    inner = head + parts.content(body, actions=keys)
    whole = parts.frame(inner, current=current or "")
    return whole if current else re.sub(r"<nav>.*?</nav>", "", whole)


def found(name: str) -> dict:
    return json.loads((HERE / "found.json").read_text(encoding="utf-8"))[name]


def said(sentence: str, **more: str) -> str:
    return text(parts.text_of(sentence), **more)


def welcome(phone: bool) -> str:
    return screen(
        band("GuidedLanguage", note='<a href="#">Sign in</a>'),
        stack(
            stack(
                text("Learn to read Japanese", "title", "bold"),
                text("You'll read chats and stories written for Japanese people."),
                text(
                    "Each day the app tells you what to do: learn a few words and some grammar, answer questions on "
                    "what you learned before, then read. It takes about 45 minutes, and there is nothing to choose."
                ),
                text("It has no sound yet, so it won't teach you to listen or speak."),
            ),
            stack(
                text("Can you read these out loud?", "lead", "bold"),
                '<p data-c="Text" class="kana" lang="ja">ねこ　ありがとう　テレビ</p>',
                text(
                    "They are in hiragana and katakana, the letters that spell Japanese by sound. "
                    "You need both before you start, and the app doesn't teach them."
                ),
            ),
            gap="loose",
        ),
        key("Yes, I can") + key("Not yet", quiet=True),
    )


def not_yet() -> str:
    return screen(
        band("Learn hiragana and katakana first"),
        stack(
            text("This app prints how a word is read in these letters, so without them you can't follow it."),
            said("Any app, book or chart for them will do. Come back when you can read ねこ and テレビ without looking anything up."),
        ),
        key("Back"),
    )


def account() -> str:
    return screen(
        band("Make an account", note="1 of 2"),
        stack(
            text("It keeps your words and answers, so that your phone and your computer go on from the same place."),
            field("Email", "aylin@example.com", "Only to sign in. Nothing is sent to it."),
            field("Password", "••••••••••", "Keep it somewhere, since it can't be mailed to you."),
            field("Password again", "••••••••••"),
        ),
        key("Continue"),
    )


ASKED = "Do you know some Japanese words already? Paste or type them here, one on each line. The app will teach you the others."
TAKES = parts.text_of(
    "In kanji, in kana or as it sounds: 猫, ねこ or neko. The reading and the English may stand beside it. "
    "You can copy a list from Anki, Renshuu or a spreadsheet."
)
NO_LIST = "No list? Press Skip. When a word you know comes up, press I knew this. You can still paste a list later, under You."


def words(shown: list[str], tall: int, wrong: str = "") -> str:
    return screen(
        band("Words you know", note="2 of 2"),
        stack(
            *([notice(wrong)] if wrong else []),
            text(ASKED),
            lines("Your words", shown, tall, TAKES),
            text(NO_LIST),
        ),
        key("Find them") + key("Skip", quiet=True),
    )


def result(name: str, checked: str, pairs: bool = False, not_found: str = "") -> str:
    got = found(name)
    alike, sure, missing = got["doubtful"], got["sure"], got["missing"]
    told = stack(
        text(f"{len(alike) + sure:,} words found", "lead", "bold"),
        said(f"They will count as known. {checked} What you miss, it teaches you."),
        gap="tight",
    )
    half = (len(alike) + 1) // 2
    rows = (
        f'<div data-c="Columns" style="display: table; width: 100%"><div style="display: table-cell; width: 48%; padding-right: 4%">{ticks(alike[:half])}</div>'
        f'<div style="display: table-cell; width: 48%">{ticks(alike[half:])}</div></div>'
        if pairs
        else ticks(alike)
    )
    folds = [
        parts.fold(
            "Could be another word",
            f"{len(alike)}",
            stack(text("The most common one is ticked. Leave it so, or tick what you meant.", "small"), rows, gap="tight"),
        )
    ]
    if missing:
        folds.append(
            parts.fold(
                "Not found",
                f"{len(missing)}",
                stack(
                    f'<p data-c="Text">{japanese("、".join(missing))}</p>',
                    text(not_found or "Names and whole sentences aren't in the dictionary. They are left out.", "small"),
                    gap="tight",
                ),
            )
        )
    folds.append(parts.fold("Found", f"{sure:,}", "", open=False))
    if got["again"]:
        folds.append(parts.fold("In your list twice", f"{got['again']:,}", "", open=False))
    return screen(
        band("Words you know"),
        stack(told, stack(*folds, gap="tight", wide=True), wide=True),
        key("Start learning").replace('class=""', 'class="wide"') + link("Change the list"),
    )


def screens() -> dict[str, tuple[str, tuple[int, int], bool]]:
    """Each screen's page, the size of its window, and whether it is shown past the window's foot."""
    beginner = (HERE / "beginner.txt").read_text(encoding="utf-8").split("\n")
    return {
        "welcome": (welcome(True), PHONE, False),
        "not yet": (not_yet(), PHONE, False),
        "account": (account(), PHONE, False),
        "words": (words([], 210), PHONE, False),
        "pasted": (words(beginner[:7], 210), PHONE, False),
        "found": (
            result("beginner", "The app checks each one in the next three weeks, written as Japanese texts mostly write it: ひと comes as 人."),
            PHONE, True,
        ),
        "nothing": (words([], 150, "There is nothing in the box yet. Paste or type some words, or press Skip."), PHONE, False),
        "no japanese": (
            words(["dog", "cat", "to eat", "water", "school"], 150,
                  parts.text_of("There is no Japanese in this list. Copy the Japanese words too, or write them as they sound: neko for ねこ.")),
            PHONE, False,
        ),
        "long": (
            result("long", "The app checks each one, at most 200 a day, so that takes about a month.",
                   not_found="The dictionary doesn't have these as they are written. They are left out."),
            PHONE, False,
        ),
        "welcome laptop": (welcome(False), LAPTOP, False),
        "found laptop": (
            result("textbook", "The app checks each one in the next three weeks.", pairs=True),
            LAPTOP, True,
        ),
        **first_day(),
    }


LESSON = [
    "だ goes after a noun and means \"is\".",
    ["猫だ。 It's a cat.", "学生だ。 I'm a student.", "トムだ。 It's Tom."],
    "It comes last in the sentence, and it stays the same for \"am\" and \"are\". The \"it\" and the \"I\" aren't in the "
    "Japanese at all. They're left out when it's clear who or what you mean, so if you were talking about your sister, "
    "学生だ would be \"she's a student\".",
    "When you do say who or what you're talking about, it goes first, with は after it:",
]
READ_SO = {"猫": "ねこ", "学生": "がくせい"}


def printed(sentence: str) -> str:
    """Readings over the kanji of a lesson, as the app prints them."""
    ruby = re.sub("|".join(sorted(READ_SO, key=len, reverse=True)), lambda m: f"<ruby>{m[0]}<rt>{READ_SO[m[0]]}</rt></ruby>", sentence)
    return re.sub(r"((?:<ruby>.*?</ruby>|[\u3001-\u30ff])+)", r'<span lang="ja" style="font-family: var(--mincho)">\1</span>', ruby)


def study(title: str, left: int, body: str, keys: str) -> str:
    return screen(band(title, note=f"{left} left", progress=0), body, keys, current="Today")


def first_day() -> dict:
    """The day after the list of 104 words, as the app gives it on the library of 27 December, but for the ten
    questions in a gap that it asks as well today (docs/start.md)."""
    linked = lambda n: f'<a href="#">{n}</a>'  # noqa: E731
    rows = [("Known", "held", linked(101), linked(0)), ("Fading", "fading", linked(0), linked(0))]
    today = screen(
        band("Today", note="Monday 4 January"),
        stack(
            parts.steps(
                [
                    dict(name="Reviews", amount=3, unit="cards"),
                    dict(name="New", amount=10, unit="items"),
                    dict(name="Reading", amount=100, unit="words", lists=False),
                ],
                0,
            ),
            parts.tally(rows),
            stack(text("Met a word in a game, a song or a book?"), link("Add a word"), gap="tight"),
            gap="loose",
        ),
        key("Continue"),
        current="Today",
    )
    word = lambda w: parts.japanese(w, "word")  # noqa: E731
    question = study(
        "Reviews", 3,
        stack(stack(parts.label("From your list"), text("How is this read, and what does it mean?"), gap="tight"), word("食べる"), text("Answer in your head first."), gap="loose"),
        key("Show choices") + key("I don't know", quiet=True),
    )
    blocks = "".join(
        f"<p>{printed(b)}</p>" if isinstance(b, str) else f"<ul>{''.join(f'<li>{printed(i)}</li>' for i in b)}</ul>" for b in LESSON
    )
    lesson = study(
        "New", 20,
        stack(parts.label("New grammar"), stack(word("だ"), text("is", "title", "bold"), gap="tight"), f'<div data-c="Prose">{blocks}</div>'),
        key("Continue") + key("I knew this", quiet=True),
    )
    meeting = study(
        "New", 18,
        stack(
            parts.label("New word"),
            stack(word("然う"), f'<p data-c="Text"><span class="kana">そう</span></p>', text("so, that way", "title"),
                  said("Mostly written そう", size="small"), gap="tight"),
            stack(parts.label("To remember it"), said("そう sounds much like 'so', and means it: 'Is that so?'", size="lead"), gap="tight"),
            stack('<p data-c="Text" class="kana"><b>そう</b>じゃないんだよ。</p>', text("That's not the case.", more="italic"), gap="tight"),
            gap="loose",
        ),
        key("Continue") + key("I knew this", quiet=True),
    )
    return {
        "today": (today, PHONE, False),
        "question": (question, PHONE, False),
        "lesson": (lesson, PHONE, False),
        "new word": (meeting, PHONE, False),
    }


def page(inner: str, size: tuple[int, int], whole: bool) -> str:
    width, height = size
    phone = width < 640
    look = styles({"Lines": LINES, "Ticks": TICKS}).replace("(hover: none)", "(max-width: 640px)")
    colours = dict(re.findall(r"(--[a-z-]+): (#[0-9a-f]{6});", look))
    look = for_width(look, phone) + PRINTED
    look = re.sub(r"var\((--(?:ink|paper|spot)[a-z-]*)\)", lambda m: colours.get(m[1], m[0]), look)
    look += f"@page {{ size: {width}px {9000 if whole else height}px; margin: 0 }} body {{ margin: 0 }}"
    if phone:
        # The keys at the foot of the screen, as wide as each other.
        look += (
            ".actions.c-Content { display: block; width: 390px; margin: 20px -20px 0; padding: 12px 20px; box-sizing: border-box; background: #ffffff; white-space: nowrap }"
            ".actions.c-Content > button { display: inline-block; box-sizing: border-box; width: 170px; height: 56px; line-height: 54px; padding: 0; text-align: center }"
            ".actions.c-Content > button + * { margin-left: 10px } .actions.c-Content > button:only-child { width: 350px }"
            ".actions.c-Content > button.c-Link { width: 140px; height: auto; line-height: 1.2; min-height: 0; vertical-align: middle } .actions.c-Content > a { display: inline-block; margin-left: 14px }"
            ".actions.c-Content > .wide { width: 196px }"
        )
        if not whole:
            foot = 60 if "<nav>" in inner else 0
            look += f".actions.c-Content {{ position: fixed; left: 20px; bottom: {foot}px }} nav.c-Frame {{ position: fixed; left: 0; bottom: 0; width: 390px }}"
    else:
        look += ".actions.c-Content > button.c-Key { display: inline-block; width: 230px; line-height: 56px; margin-right: 24px; text-align: center } .actions.c-Content > a, .actions.c-Content > button.c-Link { display: inline-block }"
    # An arrow made of borders is lost in a table's cell.
    inner = re.sub(r'<span class="arrow (open)?"></span>', lambda m: f'<span class="arrow">{"▾" if m[1] else "▸"}</span>', inner)
    head = '<meta charset="utf-8">'
    return f'<!doctype html><html lang="en"><head>{head}<style>{look}</style></head><body>{named(inner)}</body></html>'


def draw(out: Path, name: str, inner: str, size: tuple[int, int], whole: bool) -> None:
    import pypdfium2
    from PIL import Image, ImageChops
    from weasyprint import HTML

    html = page(inner, size, whole)
    (out / f"{name}.html").write_text(html, encoding="utf-8")
    pdf = pypdfium2.PdfDocument(HTML(string=html, base_url=str(out)).write_pdf())
    picture = pdf[0].render(scale=4 / 3 * (2 if size == PHONE else 1.5)).to_pil().convert("RGB")
    if whole:
        bottom = ImageChops.difference(picture, Image.new("RGB", picture.size, "white")).getbbox()[3]
        picture = picture.crop((0, 0, picture.width, bottom + 30))
    picture.save(out / f"{name}.png")


# What the owner looks at: screens side by side, each with what it is.
SHEETS: dict[str, list[tuple[str, str]]] = {
    "1 Opening the app for the first time, on a phone": [
        ("welcome", "1  The first screen"), ("not yet", "1b  After Not yet"),
        ("account", "2  After Yes, I can"), ("words", "3  Words you know"),
    ],
    "2 A beginner's list of 104 words, on a phone": [
        ("pasted", "3  The list pasted"), ("found", "4  What was found, the whole page"),
    ],
    "3 The first day after that list, on a phone": [
        ("today", "5  Start learning opens Today"), ("question", "6  The first of 3 questions"),
        ("lesson", "7  The first lesson"), ("new word", "8  The first new word"),
    ],
    "4 An empty list, one in English, and a very long one": [
        ("nothing", "Find pressed on an empty box"), ("no japanese", "A list of English words"), ("long", "A list of 4,785 words, all of N5 to N2"),
    ],
    "5 The same way in, on a laptop": [
        ("welcome laptop", "1  The first screen"), ("found laptop", "4  After a list of 1,254 words, all of N5 and N4"),
    ],
}


def sheet(out: Path, title: str, shown: list[tuple[str, str]]) -> None:
    from PIL import Image, ImageDraw, ImageFont

    pictures = [Image.open(out / f"{name}.png") for name, _ in shown]
    edge, over = 28, 64
    upright = all(p.width < 1000 for p in pictures)
    font = ImageFont.truetype(str(FONTS / "texgyreschola-bold.otf"), 30)
    if upright:
        width = sum(p.width for p in pictures) + edge * (len(pictures) + 1)
        height = max(p.height for p in pictures) + over + edge
    else:
        width = max(p.width for p in pictures) + 2 * edge
        height = sum(p.height + over for p in pictures) + edge
    whole = Image.new("RGB", (width, height), "#cccccc")
    pen, x, y = ImageDraw.Draw(whole), edge, 0
    for picture, (_, caption) in zip(pictures, shown, strict=True):
        pen.text((x, y + 16), caption, font=font, fill="#111111")
        whole.paste(picture, (x, y + over))
        if upright:
            x += picture.width + edge
        else:
            y += picture.height + over
    whole.save(out / f"{title}.png")


def main(out: Path, *only: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "fonts").mkdir(exist_ok=True)
    for font in FONTS.glob("*.otf"):
        (out / "fonts" / font.name).write_bytes(font.read_bytes())
    for name, (inner, size, whole) in screens().items():
        if not only or name in only:
            draw(out, name, inner, size, whole)
    for title, shown in SHEETS.items():
        if all((out / f"{name}.png").exists() for name, _ in shown):
            sheet(out, title, shown)


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
