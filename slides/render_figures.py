"""Rasterise every SVG figure to a transparent 2x PNG for the PowerPoint build."""
from __future__ import annotations

import pathlib
import re
import subprocess

import figures
from theme import FONTS

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "figures"
TMP = ROOT / "slides" / "_figure.html"

PAGE = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{FONTS}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;background:transparent;overflow:hidden}}
#w{{position:relative}}
svg{{display:block;width:100%;height:100%}}
</style></head><body><div id="w">{{svg}}</div></body></html>"""


def render(name: str) -> tuple[int, int]:
    svg = figures.get(name)
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    if not m:
        raise ValueError(f"no viewBox in {name}")
    w, h = int(m.group(1)), int(m.group(2))
    TMP.write_text(PAGE.replace("{svg}", svg), encoding="utf-8")
    out = OUT / f"{name}.png"
    subprocess.run(
        [
            "google-chrome", "--headless", "--disable-gpu", "--no-sandbox",
            "--allow-file-access-from-files", "--hide-scrollbars",
            "--default-background-color=00000000",
            "--force-device-scale-factor=2",
            f"--window-size={w},{h}",
            f"--screenshot={out}",
            "--virtual-time-budget=4000",
            f"file://{TMP}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return w, h


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in figures.FIGURES:
        w, h = render(name)
        print(f"{name:12s} {w}x{h}")
    TMP.unlink(missing_ok=True)
