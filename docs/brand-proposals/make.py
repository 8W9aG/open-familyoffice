"""Draw preview sheets for three brand directions for #457, on labinacan's 3 x 3 grid.

The geometry copies labinacan.site.brand._cells: a 32 x 32 tile, cells 6 x 6 at 5 + 8k,
each filled from the bottom by thirds. Run: python3 -I make.py <out dir> <chrome path>.
"""

import json
import subprocess
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
CHROME = sys.argv[2]

SLATE = {"900": "#0F172A", "950": "#020617", "50": "#F8FAFC", "400": "#94A3B8"}

TW = {
    "sky": {50: "#f0f9ff", 100: "#e0f2fe", 200: "#bae6fd", 300: "#7dd3fc", 400: "#38bdf8", 500: "#0ea5e9",
            600: "#0284c7", 700: "#0369a1", 800: "#075985", 900: "#0c4a6e", 950: "#082f49"},
    "indigo": {50: "#eef2ff", 100: "#e0e7ff", 200: "#c7d2fe", 300: "#a5b4fc", 400: "#818cf8", 500: "#6366f1",
               600: "#4f46e5", 700: "#4338ca", 800: "#3730a3", 900: "#312e81", 950: "#1e1b4b"},
    "violet": {50: "#f5f3ff", 100: "#ede9fe", 200: "#ddd6fe", 300: "#c4b5fd", 400: "#a78bfa", 500: "#8b5cf6",
               600: "#7c3aed", 700: "#6d28d9", 800: "#5b21b6", 900: "#4c1d95", 950: "#2e1065"},
}

OPTIONS = [
    {
        "key": "a-open-box", "title": "A. Open box", "accent": "sky",
        "meaning": "A box open at the top: the work is open to read and check.",
        "colours": {"wall": "#38BDF8", "base": "#E2E8F0"},
        "cells": [[0, 0, 3, "wall"], [2, 0, 3, "wall"], [0, 1, 3, "wall"], [2, 1, 3, "wall"],
                  [0, 2, 3, "wall"], [1, 2, 3, "base"], [2, 2, 3, "wall"], [1, 0, 0, "wall"], [1, 1, 0, "wall"]],
    },
    {
        "key": "b-ledger", "title": "B. Ledger", "accent": "indigo",
        "meaning": "A header row over rows of entries of different lengths: every result is recorded.",
        "colours": {"head": "#E2E8F0", "row": "#818CF8"},
        "cells": [[0, 0, 3, "head"], [1, 0, 3, "head"], [2, 0, 3, "head"],
                  [0, 1, 3, "row"], [1, 1, 3, "row"], [2, 1, 0, "row"],
                  [0, 2, 3, "row"], [1, 2, 0, "row"], [2, 2, 0, "row"]],
    },
    {
        "key": "c-hold-out", "title": "C. Hold-out", "accent": "violet",
        "meaning": "Two full columns of fitted data, and a lower third column held out to test on.",
        "colours": {"fit": "#A78BFA", "test": "#FBBF24"},
        "cells": [[0, 0, 3, "fit"], [1, 0, 3, "fit"], [2, 0, 1, "test"],
                  [0, 1, 3, "fit"], [1, 1, 3, "fit"], [2, 1, 1, "test"],
                  [0, 2, 3, "fit"], [1, 2, 3, "fit"], [2, 2, 1, "test"]],
    },
]


def lum(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def mark(opt, grey=False):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">',
           f'<rect width="32" height="32" rx="7" fill="{"#333333" if grey else SLATE["900"]}"/>']
    for col, row, share, colour in opt["cells"]:
        x, y = 5 + 8 * col, 5 + 8 * row
        out.append(f'<rect x="{x}" y="{y}" width="6" height="6" rx="1" fill="#ffffff" fill-opacity="0.16"/>')
        if share:
            h = 2 * share
            fill = "#DDDDDD" if grey else opt["colours"][colour]
            out.append(f'<rect x="{x}" y="{y + 6 - h}" width="6" height="{h}" rx="1" fill="{fill}"/>')
    return "".join(out) + "</svg>"


def uri(svg):
    import base64
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


SHEET = """<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; width: 1600px; font-family: ui-sans-serif, system-ui, sans-serif; background: #fff; color: #0f172a; }}
.wrap {{ padding: 40px; }} h1 {{ margin: 0 0 6px; font-size: 34px; }} .m {{ color: #475569; font-size: 20px; margin: 0 0 28px; }}
.row {{ display: flex; gap: 40px; align-items: flex-start; }}
.big {{ width: 360px; height: 360px; }} .lab {{ font-size: 15px; color: #475569; margin-top: 6px; }}
.small {{ display: flex; gap: 24px; align-items: flex-end; }}
.panel {{ border-radius: 12px; padding: 20px 24px; width: 470px; }}
.light {{ background: #ffffff; border: 1px solid #e2e8f0; }} .dark {{ background: #020617; color: #f8fafc; }}
.sw {{ display: flex; gap: 4px; margin: 10px 0 14px; }} .sw div {{ width: 38px; height: 38px; border-radius: 6px; }}
.name {{ font-size: 26px; font-weight: 650; display: flex; align-items: center; gap: 12px; }}
.name img {{ width: 40px; height: 40px; }} a {{ font-size: 20px; text-decoration: underline; }}
.cr {{ font-size: 14px; opacity: .8; margin-top: 8px; }}
.og {{ width: 1200px; height: 630px; transform: scale(.6); transform-origin: top left; }}
.ogwrap {{ width: 720px; height: 378px; overflow: hidden; border-radius: 12px; }}
.ogin {{ width: 1200px; height: 630px; background: #020617; display: flex; align-items: center; gap: 56px; padding: 0 96px; box-sizing: border-box; }}
.ogin img {{ width: 220px; height: 220px; flex: none; }} .ogin h1 {{ color: #f8fafc; font-size: 64px; margin: 0 0 20px; }}
.ogin p {{ color: #94a3b8; font-size: 30px; line-height: 1.35; margin: 0; }}
</style></head><body><div class="wrap">
<h1>{title}</h1><p class="m">{meaning}</p>
<div class="row">
 <div><img class="big" src="{mark}"><div class="lab">512 px (shown at 360)</div></div>
 <div>
  <div class="small"><div><img src="{mark}" width="16" height="16"><div class="lab">16 px</div></div>
   <div><img src="{mark}" width="32" height="32"><div class="lab">32 px</div></div>
   <div><img src="{grey}" width="16" height="16"> <img src="{grey}" width="64" height="64"><div class="lab">no colour, 16 and 64 px</div></div></div>
  <div style="height:24px"></div>
  <div class="row" style="gap:20px">
   <div class="panel light"><div class="name"><img src="{mark}">Open Family Office</div>
    <div class="sw">{swatches}</div><a style="color:{l700}">A link in brand-700</a>
    <div class="cr">Light: brand-700 on white, {cl:.2f}:1</div></div>
   <div class="panel dark"><div class="name"><img src="{mark}">Open Family Office</div>
    <div class="sw">{swatches}</div><a style="color:{d400}">A link in brand-400</a>
    <div class="cr">Dark: brand-400 on slate-950, {cd:.2f}:1</div></div>
  </div>
 </div>
</div>
<div style="height:28px"></div><div class="lab" style="font-size:18px;margin-bottom:8px">Social card (1,200 × 630, shown at 60%)</div>
<div class="ogwrap"><div class="og"><div class="ogin"><img src="{mark}"><div><h1>Open Family Office</h1>
<p>{tagline}</p></div></div></div></div>
</div></body></html>"""

TAGLINE = ("Open research into which strategies and portfolios hold up: tested after costs and tax, "
           "paper traded first, failures published")

report = []
OUT.mkdir(parents=True, exist_ok=True)
for opt in OPTIONS:
    acc = TW[opt["accent"]]
    cl, cd = contrast(acc[700], "#ffffff"), contrast(acc[400], SLATE["950"])
    fills = {k: (contrast(v, SLATE["900"])) for k, v in opt["colours"].items()}
    sw = "".join(f'<div style="background:{acc[s]}"></div>' for s in sorted(acc))
    html = SHEET.format(title=opt["title"], meaning=opt["meaning"], mark=uri(mark(opt)), grey=uri(mark(opt, True)),
                        swatches=sw, l700=acc[700], d400=acc[400], cl=cl, cd=cd, tagline=TAGLINE)
    page = OUT / f"{opt['key']}.html"
    page.write_text(html, encoding="utf-8")
    (OUT / f"{opt['key']}-mark.svg").write_text(mark(opt), encoding="utf-8")
    png = OUT / f"{opt['key']}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1600,1300",
                    f"--screenshot={png}", page.as_uri()], check=True, capture_output=True, timeout=90)
    report.append({"key": opt["key"], "accent": opt["accent"], "light_700_on_white": round(cl, 2),
                   "dark_400_on_slate950": round(cd, 2),
                   "fills_on_tile": {k: round(v, 2) for k, v in fills.items()}})
print(json.dumps(report, indent=1))
