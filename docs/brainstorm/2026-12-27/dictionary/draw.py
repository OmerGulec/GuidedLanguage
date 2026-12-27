"""The screens' HTML to PNG, a phone's as the app's phone rules lay it out and a laptop's as its wide
ones do, side by side where several go in one picture: draw.py FOLDER OUT"""

import json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import weasyprint

FOLDER, OUT = Path(sys.argv[1]), Path(sys.argv[2])
PHONE, LAPTOP = (390, 844), (1280, 800)
DOTS = 2


def draw(name: str, phone: bool, down: int = 0) -> Path:
    w, h = PHONE if phone else LAPTOP
    html = (FOLDER / f"{name}.html").read_text()
    html = html.replace("@media (max-width: 640px)", "@media all" if phone else "@media not all")
    html = html.replace("@media (hover: none)", "@media all" if phone else "@media not all")
    html = html.replace("100dvh", f"{h}px").replace("40dvh", f"{h * 0.4}px")
    # It gives buttons a shape of its own, so they are drawn as plain elements.
    html = html.replace("<button", "<x-key").replace("</button>", "</x-key>")
    html = re.sub(r"(<style.*?</style>)", lambda m: re.sub(r"\bbutton\b", "x-key", m[1]), html, flags=re.S)
    # Rows far below the edge of the picture only cost time.
    rows = iter(range(10**6))
    html = re.sub(r"<li [^>]*><(?:a|x-key) .*?</li>", lambda m: m[0] if next(rows) < (30 if phone else 80) else "", html, flags=re.S)
    if not phone:
        html = halves(html)
    # The renderer has no sticky keys, no scrolling and no ruby: lay those out as a browser does.
    # Boxes laid out inside one another take it exponential time, so the outer ones are plain blocks.
    extra = """ruby { position: relative; display: inline-block; line-height: 1.5 } p:has(ruby), .sentence { line-height: 2 !important }
      rt { position: absolute; top: -0.95em; left: -1em; right: -1em; text-align: center; white-space: nowrap; line-height: 1 }
      input { line-height: 54px } .frame, .page { display: block !important }
      .tight, .normal, .loose { display: block !important } :is(.tight, .normal, .loose) > span { display: block } :is(.tight, .normal, .loose) > a { display: table }
      .tight > * + * { margin-top: var(--space-2) !important } .normal > * + * { margin-top: var(--space-4) !important } .loose > * + * { margin-top: var(--space-5) !important }"""
    if phone:
        extra += f"""@page {{ size: {w}px 30000px; margin: 0 }} body {{ height: {h}px; overflow: hidden }}
      main {{ position: absolute !important; top: 0; left: 0; width: {w}px; height: {h - 60}px !important; overflow: hidden !important }}
      main > .page {{ position: relative; top: -{down}px }}
      nav {{ position: absolute !important; top: {h - 60}px; left: 0; width: {w}px; height: 60px !important }} nav a {{ text-align: center; line-height: 60px }}
      .actions {{ position: fixed !important; top: {h - 60 - 81}px; bottom: auto; left: 0; right: 0; margin: 0 !important; z-index: 9; height: 56px }}
      .actions {{ flex-wrap: nowrap !important }}"""
    else:
        extra += f"@page {{ size: {w}px 9000px; margin: 0 }} main > .page {{ position: relative; top: -{down}px }}"
    page = html.replace("</head>", f"<style>{extra}</style></head>")
    made = FOLDER / f"{name}-{down}"
    weasyprint.HTML(string=page, base_url=str(FOLDER)).write_pdf(f"{made}.pdf")
    subprocess.run(["pdftoppm", "-r", str(96 * DOTS), "-png", "-f", "1", "-l", "1", "-x", "0", "-y", "0", "-W", str(w * DOTS), "-H", str(h * DOTS), "-singlefile", f"{made}.pdf", str(made)], check=True)
    return Path(f"{made}.png")


def halves(html: str) -> str:
    """Lists in two columns as two halves side by side: the renderer takes minutes over columns."""
    def split(m: re.Match[str]) -> str:
        rows = re.findall(r"<li .*?</li>", m[2], flags=re.S)
        half = (len(rows) + 1) // 2
        both = "".join(f'<div style="flex: 1; min-width: 0">{"".join(part)}</div>' for part in (rows[:half], rows[half:]))
        return f'{m[1]} style="columns: auto; display: flex; gap: 2rem">{both}</ul>'
    return re.sub(r'(<ul class="[^"]*columns[^"]*")>(.*?)</ul>', split, html, flags=re.S)


def together(shots: list[Path], out: Path) -> None:
    from PIL import Image

    gap = 30
    images = [Image.open(s) for s in shots]
    sheet = Image.new("RGB", (sum(i.width for i in images) + gap * (len(images) + 1), max(i.height for i in images) + 2 * gap), "#cccccc")
    x = gap
    for image in images:
        sheet.paste(image, (x, gap))
        x += image.width + gap
    sheet.save(out, optimize=True)


pictures = [p for p in json.loads((FOLDER / "pictures.json").read_text()) if len(sys.argv) < 4 or p["title"].startswith(tuple(sys.argv[3:]))]
shots = {(s["name"], s["phone"], s.get("down", 0)): s for p in pictures for s in p["shots"]}
with ProcessPoolExecutor(4) as pool:
    drawn = dict(zip(shots, pool.map(draw, *zip(*shots)), strict=True))
for picture in pictures:
    together([drawn[s["name"], s["phone"], s.get("down", 0)] for s in picture["shots"]], OUT / f"{picture['title']}.png")
