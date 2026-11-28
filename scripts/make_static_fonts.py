"""Instantiate static TTF cuts from the variable Google fonts.

Chrome's PDF printer turns variable fonts into Type 3 glyph programs, which balloons
the file. Static cuts embed as ordinary TrueType subsets.
"""
from __future__ import annotations

import pathlib

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "fonts"
OUT = SRC / "static"
OUT.mkdir(exist_ok=True)

JOBS = {
    "inter": [(300, {"wght": 300}), (400, {"wght": 400}), (500, {"wght": 500}), (600, {"wght": 600}), (700, {"wght": 700})],
    "fraunces": [
        (300, {"wght": 300, "opsz": 72, "SOFT": 0, "WONK": 0}),
        (400, {"wght": 400, "opsz": 72, "SOFT": 0, "WONK": 0}),
        (500, {"wght": 500, "opsz": 72, "SOFT": 0, "WONK": 0}),
        (600, {"wght": 600, "opsz": 72, "SOFT": 0, "WONK": 0}),
        (700, {"wght": 700, "opsz": 72, "SOFT": 0, "WONK": 0}),
    ],
    "jetbrains": [(400, {"wght": 400}), (500, {"wght": 500}), (600, {"wght": 600})],
}

for slug, cuts in JOBS.items():
    for weight, axes in cuts:
        f = TTFont(SRC / f"{slug}-0.woff2")
        axes = {k: v for k, v in axes.items() if k in {a.axisTag for a in f["fvar"].axes}}
        inst = instantiateVariableFont(f, axes, inplace=False)
        out = OUT / f"{slug}-{weight}.ttf"
        inst.save(out)
        print(out.name, f"{out.stat().st_size/1024:.0f} KB")
