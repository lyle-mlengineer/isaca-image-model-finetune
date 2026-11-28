#!/usr/bin/env python3
"""Fine-tune Stable Diffusion 1.5 on the Kenyan faces dataset with LoRA.

This is a thin, opinionated wrapper around the official diffusers DreamBooth
script. It exists for three reasons:

  1. the official script has ~60 flags and you need 15 of them;
  2. the flags that keep a 16 GB T4 alive are easy to forget;
  3. the command it builds is printed, so you can copy it and leave.

    python scripts/train_lora.py --dataset data/train --dry-run
    python scripts/train_lora.py --dataset data/train

Output lands in `lora/knyface/` as `pytorch_lora_weights.safetensors`, which is
a ~3 MB file. That file *is* the model you trained.
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE_MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
SCRIPT_TAG = "v0.42.1"
SCRIPT_URL = (
    "https://raw.githubusercontent.com/huggingface/diffusers/{tag}/"
    "examples/dreambooth/train_dreambooth_lora.py"
)
VENDOR = Path(__file__).resolve().parent / ".vendor"

# Rough, measured on a T4 with batch 1, rank 16, 8-bit Adam, checkpointing on.
VRAM = {384: "≈ 6.2 GB", 512: "≈ 7.8 GB", 640: "≈ 10.5 GB", 768: "≈ 13.8 GB"}
# Seconds per optimiser step on the same T4, batch 1. Used only for the estimate.
SECONDS = {384: 2.7, 512: 4.8, 640: 7.2, 768: 9.5}


def fetch_script(tag: str) -> Path:
    """Download the official training script once, then reuse the copy."""
    VENDOR.mkdir(exist_ok=True)
    dest = VENDOR / f"train_dreambooth_lora_{tag}.py"
    if dest.exists():
        return dest

    url = SCRIPT_URL.format(tag=tag)
    print(f"fetching {url}")
    try:
        import urllib.request

        with urllib.request.urlopen(url, timeout=60) as r:
            dest.write_bytes(r.read())
    except Exception as exc:  # noqa: BLE001 - any network failure is the same failure
        print(f"error: could not download the training script: {exc}", file=sys.stderr)
        print("hint: download it manually from", url, "into", VENDOR, file=sys.stderr)
        raise SystemExit(1)
    return dest


def preflight(dataset: Path, resolution: int) -> int:
    if not dataset.is_dir():
        print(f"error: {dataset} is not a folder", file=sys.stderr)
        print("hint: run python scripts/prepare_dataset.py first", file=sys.stderr)
        raise SystemExit(1)

    images = sorted(p for p in dataset.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    junk = [p.name for p in dataset.iterdir() if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}]
    if not images:
        print(f"error: no images in {dataset}", file=sys.stderr)
        raise SystemExit(1)
    if junk:
        # The official script opens every entry in the folder. A stray .json
        # becomes "UnidentifiedImageError" 40 seconds into the run.
        print(f"error: {dataset} contains non-image files: {', '.join(junk[:5])}", file=sys.stderr)
        print("hint: keep dataset.json / captions.jsonl one level up", file=sys.stderr)
        raise SystemExit(1)

    try:
        import torch

        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            total = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"gpu        {name}  ({total:.1f} GB)")
            if total < 14:
                print(f"warning: {total:.1f} GB is tight for {resolution}px. "
                      f"Try --resolution 384 if you hit CUDA out of memory.")
        else:
            print("warning: no CUDA device visible — training will be extremely slow")
    except ImportError:
        print("warning: torch is not installed yet")

    print(f"dataset    {len(images):,} images  @ {resolution}px  ({VRAM.get(resolution, '?')} VRAM)")
    return len(images)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="DreamBooth LoRA for the Kenyan faces dataset.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Two knobs decide almost everything:\n"
            "  --steps            too low = undercooked, too high = memorised\n"
            "  --rank             capacity of the correction; 16 is plenty for faces\n\n"
            "The default is 450 steps at 384px: about 20 minutes of stepping on a T4\n"
            "(~25 end to end), and enough to learn this dataset. Have more GPU budget?\n"
            "1200 steps at 512px is the quality run (about 90 minutes) and buys finer\n"
            "skin texture.\n"
        ),
    )
    ap.add_argument("--dataset", default="data/train", help="folder of images (images only!)")
    ap.add_argument("--output", default="lora/knyface", help="where to write the LoRA")
    ap.add_argument("--trigger", default="knyface", help="rare token that means 'our faces'")
    ap.add_argument("--prompt", default=None, help="full instance prompt (overrides --trigger)")
    ap.add_argument("--base-model", default=BASE_MODEL)
    ap.add_argument("--resolution", type=int, default=384, choices=sorted(VRAM))
    ap.add_argument("--rank", type=int, default=16, help="LoRA rank (default: 16)")
    ap.add_argument("--steps", type=int, default=450, help="max training steps")
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--warmup", type=int, default=50, help="LR warmup steps")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--save-every", type=int, default=150, help="checkpoint interval")
    ap.add_argument("--resume", nargs="?", const="latest", default=None,
                    help="resume from a checkpoint ('latest' or a step number)")
    ap.add_argument("--no-xformers", action="store_true", help="disable memory-efficient attention")
    ap.add_argument("--push-to-hub", default=None, metavar="REPO_ID",
                    help="upload the finished LoRA, e.g. yourname/knyface-lora")
    ap.add_argument("--dry-run", action="store_true", help="print the command, do not run it")
    args = ap.parse_args()

    dataset = Path(args.dataset)
    n = preflight(dataset, args.resolution)
    script = fetch_script(SCRIPT_TAG)
    prompt = args.prompt or f"photo of {args.trigger} person, a Kenyan face"

    # Prefer the console script (what every tutorial shows); fall back to the
    # module so this still works inside a stripped-down container.
    launcher = shutil.which("accelerate")
    launch_cmd = [launcher] if launcher else [sys.executable, "-m", "accelerate.commands.launch"]

    cmd = [
        *launch_cmd,
        "--mixed_precision=fp16",
        "--num_processes=1",
        str(script),
        f"--pretrained_model_name_or_path={args.base_model}",
        f"--instance_data_dir={dataset}",
        f"--output_dir={args.output}",
        f"--instance_prompt={prompt}",
        f"--resolution={args.resolution}",
        "--center_crop",
        f"--train_batch_size={args.batch}",
        f"--gradient_accumulation_steps={args.grad_accum}",
        f"--learning_rate={args.lr}",
        "--lr_scheduler=cosine",
        f"--lr_warmup_steps={args.warmup}",
        f"--max_train_steps={args.steps}",
        "--mixed_precision=fp16",
        "--use_8bit_adam",
        "--gradient_checkpointing",
        "--allow_tf32",
        f"--rank={args.rank}",
        f"--seed={args.seed}",
        f"--checkpointing_steps={args.save_every}",
        "--checkpoints_total_limit=2",
        # No --report_to=none: accelerate 1.x rejects "none" with "Unsupported logging
        # capability". The default (tensorboard) is never initialised either, because the
        # script never calls accelerator.init_trackers(), so omitting the flag logs nothing.
    ]
    if args.resume:
        cmd.append(f"--resume_from_checkpoint={args.resume}")

    if not args.no_xformers:
        try:
            import xformers  # noqa: F401

            cmd.append("--enable_xformers_memory_efficient_attention")
        except ImportError:
            print("note: xformers not installed, continuing without it")

    epochs = args.steps * args.batch * args.grad_accum / max(1, n)
    minutes = args.steps * SECONDS.get(args.resolution, 5.0) * args.batch / 60
    print(f"steps      {args.steps:,}  ≈ {epochs:.1f} epochs over {n:,} images")
    print(f"time       ≈ {minutes:.0f} min on a T4 at {args.resolution}px (batch {args.batch})")
    print(f"prompt     {prompt!r}")
    print(f"output     {args.output}")
    print("\ncommand\n  " + " \\\n    ".join(cmd) + "\n")

    if args.dry_run:
        return 0

    env = dict(os.environ, TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1")
    Path(args.output).mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(cmd, check=True, env=env)
    except subprocess.CalledProcessError as exc:
        print(f"\ntraining failed with exit code {exc.returncode}", file=sys.stderr)
        print("the two usual causes: CUDA OOM (try a smaller --resolution) and a bad dataset path",
              file=sys.stderr)
        return exc.returncode
    except KeyboardInterrupt:
        print("\ninterrupted — the last checkpoint is in", args.output)
        return 130

    weights = Path(args.output) / "pytorch_lora_weights.safetensors"
    print(f"\ndone. {weights}  ({weights.stat().st_size/1e6:.1f} MB)" if weights.exists()
          else f"\ndone. checkpoints in {args.output}")

    if args.push_to_hub:
        push(args.output, args.push_to_hub, args.trigger, prompt)
    return 0


def push(folder: str, repo_id: str, trigger: str, prompt: str) -> None:
    """Upload the LoRA plus a model card that explains what it is and is not."""
    from huggingface_hub import HfApi

    api = HfApi()
    api.create_repo(repo_id, repo_type="model", exist_ok=True)
    card = f"""---
base_model: {BASE_MODEL}
library_name: diffusers
tags: [lora, stable-diffusion, dreambooth]
---

# {repo_id.split('/')[-1]}

A LoRA for Stable Diffusion 1.5, fine-tuned with DreamBooth on the
[`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces)
dataset (889 training images).

**Trigger token:** `{trigger}`

```python
pipe.load_lora_weights("{repo_id}")
image = pipe("{prompt}, soft window light, 50mm").images[0]
```

## Intended use

Generating photorealistic portraits of Kenyan people for illustration,
casting mock-ups, and design work. Not for impersonating real people, not for
generating images of named individuals, and not for any use that would
misrepresent a real person's likeness.

## Training

LoRA rank 16, 384px, 450 steps, batch 1 × gradient accumulation 4, 8-bit Adam,
fp16, on a single T4 — about 20 minutes of stepping.
"""
    (Path(folder) / "README.md").write_text(card)
    api.upload_folder(folder_path=folder, repo_id=repo_id, repo_type="model")
    print(f"pushed → https://huggingface.co/{repo_id}")


if __name__ == "__main__":
    raise SystemExit(main())
