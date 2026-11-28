"""Download the fonts and a small, credited sample of dataset images used in the deck.

Run once:  python scripts/fetch_assets.py
"""
from __future__ import annotations

import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "assets" / "fonts"
IMG_DIR = ROOT / "assets" / "dataset"
UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

FAMILIES = {
    "inter": "Inter:wght@300;400;500;600;700",
    "fraunces": "Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700",
    "jetbrains": "JetBrains+Mono:wght@400;500;600",
}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fonts() -> None:
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, spec in FAMILIES.items():
        css_url = f"https://fonts.googleapis.com/css2?family={spec}&display=swap"
        css = get(css_url).decode()
        # Keep only the latin subset blocks.
        blocks = re.split(r"/\*\s*([a-z0-9-]+)\s*\*/", css)
        kept = []
        for i in range(1, len(blocks), 2):
            if blocks[i] == "latin":
                kept.append(blocks[i + 1])
        css_latin = "\n".join(kept) or css
        urls = re.findall(r"url\((https://[^)]+\.woff2)\)", css_latin)
        seen = []
        for u in urls:
            if u not in seen:
                seen.append(u)
        for n, u in enumerate(seen):
            (FONT_DIR / f"{slug}-{n}.woff2").write_bytes(get(u))
        # Rewrite the CSS to point at the local files.
        local_css = css_latin
        for n, u in enumerate(seen):
            local_css = local_css.replace(u, f"{slug}-{n}.woff2")
        (FONT_DIR / f"{slug}.css").write_text(local_css)
        print(f"fonts: {slug} -> {len(seen)} files")


def images(n: int = 12) -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    api = (
        "https://datasets-server.huggingface.co/rows?"
        "dataset=lyle-mlengineer%2Fkenyan-celeb-faces&config=default"
        f"&split=train&offset=0&length={n}"
    )
    rows = json.loads(get(api))["rows"]
    meta = []
    for i, row in enumerate(rows):
        img = row["row"]["image"]
        data = get(img["src"])
        out = IMG_DIR / f"sample-{i:02d}.jpg"
        out.write_bytes(data)
        meta.append({"file": out.name, "width": img["width"], "height": img["height"]})
    (IMG_DIR / "credits.json").write_text(json.dumps(meta, indent=2))
    print(f"images: {len(meta)} saved to {IMG_DIR}")


if __name__ == "__main__":
    fonts()
    images()
