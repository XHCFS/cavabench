"""the banner, light and dark: the store at 20 times on the 40 test recordings, a dot for each measure of each recording
right of the line the decoded movie is closer to the original than a second recording is
a difference beyond 1 is drawn at the edge
usage: banner.py FOLDER   FOLDER has m_N20.tsv, writes banner-light.svg and banner-dark.svg beside this file
the PNG of each is made with chromium when it is installed"""
import pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "figures"))
from common import NINE, gaps

NAME = "CaVaBench"
LINES = "Does compressed brain imaging", "still give the same science?"
WORDS = {"matched": "cells found again", "new": "new cells", "corr": "traces", "f1": "events", "fm": "traces, same masks"}
PROGRAM = {"s2p": "Suite2p ", "cm": "CaImAn ", "fm": ""}
W, H, X0, X1 = 1280, 400, 800, 1230
THEMES = {"light": dict(paper="#ffffff", ink="#191919", grey="#666666", grid="#e7e7e7", store="#257de0"),
          "dark": dict(paper="#0d1117", ink="#f0f3f6", grey="#9aa4af", grid="#262d36", store="#58a6ff")}
FONT = "font-family=\"Helvetica, Arial, 'Liberation Sans', sans-serif\""


def svg(found, paper, ink, grey, grid, store):
    zero = X0 + (X1 - X0) / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{NAME}. {" ".join(LINES)}">',
           f'<rect width="{W}" height="{H}" fill="{paper}"/>', f'<g {FONT}>',
           f'<text x="56" y="150" font-size="76" font-weight="700" fill="{ink}">{NAME}</text>',
           *(f'<text x="58" y="{206 + 36 * i}" font-size="27" fill="{ink}">{l}</text>' for i, l in enumerate(LINES)),
           f'<text x="58" y="300" font-size="19" fill="{grey}">48 public recordings, 12 labs, Suite2p and CaImAn</text>',
           f'<text x="58" y="360" font-size="15" fill="{grey}">Each dot is a test recording stored by secondtake, 20 times smaller</text>']
    for i, (tool, metric) in enumerate(NINE):
        y = 72 + 30 * i
        out += [f'<text x="{X0 - 16}" y="{y + 5}" font-size="15" text-anchor="end" fill="{grey}">{PROGRAM[tool]}{WORDS[metric]}</text>',
                f'<path d="M{X0} {y}H{X1}" stroke="{grid}"/>']
        for d in found[tool, metric].values():
            x = zero + max(-1, min(1, d)) * (X1 - X0) / 2
            out.append(f'<circle cx="{x:.1f}" cy="{y}" r="5" fill="{store}" fill-opacity=".55"/>')
    out += [f'<path d="M{zero} 52V332" stroke="{ink}" stroke-width="1.5" stroke-dasharray="5 4"/>',
            f'<text x="{zero}" y="38" font-size="15" text-anchor="middle" fill="{ink}">as close as a second recording</text>',
            f'<text x="{X0}" y="360" font-size="15" fill="{grey}">further</text>',
            f'<text x="{X1}" y="360" font-size="15" text-anchor="end" fill="{grey}">closer to the original</text>', "</g></svg>"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = gaps(f"{sys.argv[1]}/m_N20.tsv")
    browser = shutil.which("chromium") or shutil.which("google-chrome")
    for theme, colours in THEMES.items():
        path = HERE / f"banner-{theme}.svg"
        path.write_text(svg(found, **colours))
        if browser:
            subprocess.run([browser, "--headless", "--no-sandbox", "--hide-scrollbars", f"--window-size={W},{H}", f"--screenshot={path.with_suffix('.png')}", path.as_uri()], check=True, capture_output=True)
        else:
            print(f"no chromium, {path.with_suffix('.png').name} is still the old one")
