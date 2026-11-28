#!/usr/bin/env python3
"""Generate portraits with the Kenyan faces LoRA.

    python scripts/inference.py --prompt "photo of knyface person, market at dusk"
    python scripts/inference.py --seeds 1 2 3 4 --out renders/

Loads SD 1.5 once, attaches the LoRA, and writes both the individual PNGs and a
contact sheet so you can compare seeds at a glance.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

NEGATIVE = "cartoon, 3d render, plastic skin, blurry, deformed, watermark, text"


def load(lora: str | None, base: str, device: str):
    import torch
    from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

    dtype = torch.float16 if device == "cuda" else torch.float32
    pipe = StableDiffusionPipeline.from_pretrained(
        base,
        torch_dtype=dtype,
        safety_checker=None,          # this is a demo; ship the checker in production
        requires_safety_checker=False,
    ).to(device)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    pipe.set_progress_bar_config(disable=True)

    if lora:
        # `lora` may be a local folder, a repo id, or a direct .safetensors file.
        if lora.endswith(".safetensors"):
            pipe.load_lora_weights(Path(lora).parent, weight_name=Path(lora).name)
        else:
            pipe.load_lora_weights(lora)
        print(f"lora       {lora}")
    return pipe


def grid(images, out: Path, cols: int = 2) -> Path:
    from PIL import Image, ImageDraw

    w, h = images[0].size
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), "#F7F2E7")
    draw = ImageDraw.Draw(sheet)
    for i, (img, label) in enumerate(images):
        r, c = divmod(i, cols)
        sheet.paste(img.convert("RGB"), (c * w, r * h))
        draw.rectangle([c * w, r * h, (c + 1) * w - 1, (r + 1) * h - 1], outline="#D8D1C0")
        draw.text((c * w + 10, r * h + 8), label, fill="#151713")
    path = out / "contact-sheet.png"
    sheet.save(path)
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate with the knyface LoRA.")
    ap.add_argument("--prompt", default="photo of knyface person, a Kenyan face, soft window light")
    ap.add_argument("--negative", default=NEGATIVE)
    ap.add_argument("--lora", default="lora/knyface", help="folder, repo id, or .safetensors file")
    ap.add_argument("--base-model", default="stable-diffusion-v1-5/stable-diffusion-v1-5")
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--cfg", type=float, default=6.5)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44, 45])
    ap.add_argument("--out", default="renders")
    ap.add_argument("--no-lora", action="store_true", help="baseline: the base model alone")
    args = ap.parse_args()

    try:
        import torch
    except ImportError:
        print("error: pip install -r requirements.txt", file=sys.stderr)
        return 1

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("warning: no GPU, this will take a few minutes per image")

    pipe = load(None if args.no_lora else args.lora, args.base_model, device)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for seed in args.seeds:
        gen = torch.Generator(device).manual_seed(seed)
        image = pipe(
            prompt=args.prompt,
            negative_prompt=args.negative,
            num_inference_steps=args.steps,
            guidance_scale=args.cfg,
            height=args.size,
            width=args.size,
            generator=gen,
        ).images[0]
        path = out / f"seed-{seed}.png"
        image.save(path)
        made.append((image, f"seed {seed}"))
        print(f"  {path}")

    print(f"  {grid(made, out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
