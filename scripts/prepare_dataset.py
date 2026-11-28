#!/usr/bin/env python3
"""Audit, filter, crop and caption the Kenyan faces dataset.

The Hugging Face dataset ships as three parquet files with a single `image`
column and a `label` column. There are no captions, no licence field, and the
images are not square. This script turns that into the one thing a DreamBooth
LoRA actually wants: a folder of square, reasonably sized JPEGs and a caption
that names the trigger token.

    python scripts/prepare_dataset.py --out data/train

Everything it rejects, it rejects for a stated reason, and it prints a report
so you can argue with the numbers instead of trusting them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageStat

DATASET = "lyle-mlengineer/kenyan-celeb-faces"
TRIGGER = "knyface"
CAPTION = "photo of {trigger} person, a Kenyan face"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def fingerprint(img: Image.Image) -> str:
    """A cheap near-duplicate key: 32x32 greyscale, hashed.

    Exact byte hashes miss re-encodes and re-crops, which is most of what a
    scraped dataset contains. A 32x32 thumbnail catches those.
    """
    thumb = img.convert("L").resize((32, 32), Image.Resampling.BILINEAR)
    return hashlib.sha1(thumb.tobytes()).hexdigest()


def square(img: Image.Image, size: int) -> Image.Image:
    """Centre-crop to a square, then resize. No stretching, ever."""
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side)).resize(
        (size, size), Image.Resampling.LANCZOS
    )


def verdict(img: Image.Image, min_side: int, max_ratio: float) -> str | None:
    """Return a rejection reason, or None if the image passes."""
    w, h = img.size
    if min(w, h) < min_side:
        return "too small"
    if max(w, h) / max(1, min(w, h)) > max_ratio:
        return "extreme aspect"
    grey = ImageStat.Stat(img.convert("L")).mean[0]
    if grey < 18:
        return "too dark"
    if grey > 240:
        return "blown out"
    return None


def contact_sheet(paths: list[Path], out: Path, cols: int = 8, cell: int = 160) -> None:
    rows = (len(paths) + cols - 1) // cols
    pad = 6
    sheet = Image.new("RGB", (cols * (cell + pad) + pad, rows * (cell + pad) + pad), "#F7F2E7")
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        r, c = divmod(i, cols)
        x = pad + c * (cell + pad)
        y = pad + r * (cell + pad)
        with Image.open(p) as im:
            sheet.paste(im.convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS), (x, y))
        draw.rectangle([x, y, x + cell, y + cell], outline="#D8D1C0")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(f"  preview   {out}")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Prepare the Kenyan faces dataset for DreamBooth LoRA training.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Example:\n"
            "  python scripts/prepare_dataset.py --out data/train --size 384\n\n"
            "The output folder contains images only. A model-ready folder must not\n"
            "contain .json or .txt files: the training script tries to open every\n"
            "file it finds.\n"
        ),
    )
    ap.add_argument("--source", default=DATASET, help="HF dataset id (default: %(default)s)")
    ap.add_argument("--split", default="train", help="train | validation | test (default: train)")
    ap.add_argument("--out", default="data/train", help="output folder for images")
    ap.add_argument("--size", type=int, default=384, help="output square size (default: 384)")
    ap.add_argument("--min-side", type=int, default=160, help="reject images smaller than this")
    ap.add_argument("--max-ratio", type=float, default=2.2, help="reject aspect ratios above this")
    ap.add_argument("--limit", type=int, default=0, help="stop after N source images (smoke test)")
    ap.add_argument("--trigger", default=TRIGGER, help="rare token that means 'our faces'")
    ap.add_argument("--caption", default=CAPTION, help="caption template, {trigger} is substituted")
    ap.add_argument("--preview", default="data/preview.jpg", help="contact sheet path")
    args = ap.parse_args()

    try:
        from datasets import load_dataset
    except ImportError:
        print("error: pip install datasets pillow", file=sys.stderr)
        return 1

    print(f"loading {args.source} [{args.split}] …")
    ds = load_dataset(args.source, split=args.split)
    if args.limit:
        ds = ds.select(range(min(args.limit, len(ds))))
    print(f"  {len(ds):,} rows\n")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.iterdir():
        if stale.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            stale.unlink()

    seen: dict[str, str] = {}
    reasons: Counter[str] = Counter()
    sizes: list[tuple[int, int]] = []
    kept: list[Path] = []
    captions: list[dict[str, str]] = []
    caption = args.caption.format(trigger=args.trigger)

    for row in ds:
        raw = row["image"]
        img = raw.convert("RGB") if isinstance(raw, Image.Image) else Image.open(raw).convert("RGB")
        sizes.append(img.size)

        why = verdict(img, args.min_side, args.max_ratio)
        if why:
            reasons[why] += 1
            continue

        key = fingerprint(img)
        if key in seen:
            reasons["duplicate"] += 1
            continue
        seen[key] = ""

        name = f"{len(kept):04d}.jpg"
        square(img, args.size).save(out / name, quality=95, subsampling=0)
        kept.append(out / name)
        captions.append({"file": name, "text": caption})

    # ---- report ----------------------------------------------------------
    total = len(sizes)
    widths = sorted(w for w, _ in sizes) or [0]
    heights = sorted(h for _, h in sizes) or [0]
    median = (widths[len(widths) // 2], heights[len(heights) // 2])

    print("AUDIT")
    print(f"  source images     {total:,}")
    print(f"  median resolution {median[0]} x {median[1]}")
    print(f"  smallest          {widths[0]} x {min(heights)}")
    print(f"  largest           {widths[-1]} x {max(heights)}")
    for reason, n in reasons.most_common():
        print(f"  dropped  {reason:<14} {n:,}")
    print(f"  kept              {len(kept):,}  ({len(kept)/max(1,total):.0%})")
    print(f"  output            {out}/  @ {args.size}px, JPEG q95\n")

    if not kept:
        print("error: nothing survived the filters — loosen --min-side", file=sys.stderr)
        return 1

    manifest = {
        "source": args.source,
        "split": args.split,
        "trigger": args.trigger,
        "caption": caption,
        "size": args.size,
        "count": len(kept),
        "dropped": dict(reasons),
        "files": [p.name for p in kept],
    }
    (out.parent / "dataset.json").write_text(json.dumps(manifest, indent=2) + "\n")
    with (out.parent / "captions.jsonl").open("w") as fh:
        for row in captions:
            fh.write(json.dumps(row) + "\n")
    print(f"  manifest  {out.parent/'dataset.json'}")
    print(f"  captions  {out.parent/'captions.jsonl'}")

    contact_sheet(kept[:32], Path(args.preview))
    print("\nnext: python scripts/train_lora.py --dataset", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
