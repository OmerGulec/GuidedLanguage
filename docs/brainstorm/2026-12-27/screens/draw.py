"""Screens' HTML to PNG at a phone's size, as the app's phone rules lay them out."""
import re, subprocess, sys
from pathlib import Path
import weasyprint
W, H = 390, 844
for name in sys.argv[1:]:
    html = Path(f"{name}.html").read_text()
    html = html.replace("@media (max-width: 640px)", "@media all").replace("100dvh", f"{H}px").replace("40dvh", f"{H*.4}px")
    html = html.replace("@media (hover: none)", "@media all")
    # The renderer has no sticky keys, no scrolling and no ruby: lay those out as a browser does.
    top = f"main {{ position: absolute !important; top: 0; left: 0; width: {W}px; height: {H-60}px !important; overflow: hidden !important }} nav {{ position: absolute !important; top: {H-60}px; left: 0; width: {W}px; height: 60px !important }}"
    extra = f"""@page {{ size: {W}px 9000px; margin: 0 }} body {{ height: {H}px; overflow: hidden }} {top}
      .actions {{ position: absolute !important; bottom: 0; left: 0; right: 0; margin: 0 !important; z-index: 9 }}
      .actions button {{ display: block; height: 56px; line-height: 54px; text-align: center }} li span {{ white-space: nowrap }} .actions a {{ line-height: 44px }}
      ruby {{ position: relative; display: inline-block; line-height: 1.5 }} p:has(ruby), .sentence {{ line-height: 2 !important }}
      rt {{ position: absolute; top: -0.95em; left: -1em; right: -1em; text-align: center; white-space: nowrap; line-height: 1 }}
      nav a {{ text-align: center; line-height: 60px }}"""
    html = html.replace("</head>", f"<style>{extra}</style></head>")
    pdf = f"{name}.pdf"
    weasyprint.HTML(string=html, base_url=".").write_pdf(pdf)
    subprocess.run(["pdftoppm", "-r", "192", "-png", "-f", "1", "-l", "1", "-H", str(H*2), "-W", str(W*2), "-x", "0", "-y", "0", "-singlefile", pdf, name], check=True)
    print(name)
