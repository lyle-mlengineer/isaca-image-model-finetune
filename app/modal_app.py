"""Serve the Kenyan faces LoRA on Modal.

Modal gives the app a GPU only while someone is actually using it. Idle, it
costs nothing. That is the whole argument for a serverless demo over a
permanently rented GPU.

One-time setup:

    pip install modal
    modal setup                                     # browser login
    modal secret create huggingface HF_TOKEN=hf_…   # your write token
    modal run app/modal_app.py::download            # copy weights to the volume
    modal deploy app/modal_app.py                   # prints a public URL

Then:

    modal serve app/modal_app.py                    # hot-reloading dev URL
    modal run app/modal_app.py --prompt "…"         # one image, from the CLI
"""

from __future__ import annotations

import io
import os
import sys
from pathlib import Path

import modal

sys.path.insert(0, str(Path(__file__).resolve().parent))

APP_NAME = "kenyan-faces-lora"
LORA_REPO = os.environ.get("LORA_REPO", "lyle-mlengineer/kenyan-faces-sd15-lora")
WEIGHTS = "/weights"
LORA_DIR = f"{WEIGHTS}/knyface"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "libgl1", "libglib2.0-0")
    .pip_install(
        "torch==2.4.1",
        "diffusers==0.35.1",
        "transformers>=4.44,<5",
        "accelerate>=0.34,<2",
        "peft>=0.13",
        "safetensors>=0.4",
        "huggingface_hub>=0.25",
        "pillow>=10",
        "fastapi[standard]>=0.110",
        "gradio>=5.0,<7",
    )
    .env(
        {
            "HF_HOME": f"{WEIGHTS}/hf",        # cache SD 1.5 on the volume
            "LORA_PATH": LORA_DIR,
            "TOKENIZERS_PARALLELISM": "false",
        }
    )
    .add_local_dir(str(Path(__file__).resolve().parent), remote_path="/root/app")
)

app = modal.App(APP_NAME)
weights = modal.Volume.from_name("knyface-weights", create_if_missing=True)
secret = modal.Secret.from_name("huggingface", required=False)


@app.function(image=image, volumes={WEIGHTS: weights}, secrets=[secret], timeout=900)
def download() -> str:
    """Pull the LoRA (and the base model) onto the volume, once."""
    from huggingface_hub import snapshot_download

    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError(
            "no HF_TOKEN in the container. Create the secret first:\n"
            "  modal secret create huggingface HF_TOKEN=hf_..."
        )

    # Base model: ~4 GB, cached under HF_HOME so cold starts skip the download.
    snapshot_download("stable-diffusion-v1-5/stable-diffusion-v1-5", token=token)

    # The LoRA: ~3 MB.
    snapshot_download(LORA_REPO, local_dir=LORA_DIR, token=token)
    weights.commit()

    files = sorted(p.name for p in Path(LORA_DIR).iterdir())
    return f"downloaded {LORA_REPO} → {LORA_DIR}\n" + "\n".join(f"  {f}" for f in files)


@app.function(
    image=image,
    gpu="L4",
    volumes={WEIGHTS: weights},
    secrets=[secret],
    timeout=600,
    scaledown_window=120,   # keep one warm for 2 min after the last request
    max_containers=2,
)
@modal.concurrent(max_inputs=4)
def generate(prompt: str, negative: str = "", seed: int = 42, steps: int = 28,
             cfg: float = 6.5) -> bytes:
    """One image, as PNG bytes. Handy for scripting and for smoke tests."""
    from ui import generate as _generate

    images = _generate(prompt, negative, steps, cfg, seed, 1, 512)
    buf = io.BytesIO()
    images[0][0].save(buf, format="PNG")
    return buf.getvalue()


@app.function(
    image=image,
    gpu="L4",
    volumes={WEIGHTS: weights},
    secrets=[secret],
    timeout=600,
    scaledown_window=120,
    max_containers=2,
)
@modal.concurrent(max_inputs=8)
@modal.asgi_app()
def web():
    """The same Gradio Blocks, mounted as an ASGI app at /."""
    import gradio as gr
    from fastapi import FastAPI

    from ui import build_demo

    demo = build_demo()
    api = FastAPI()
    return gr.mount_gradio_app(api, demo, path="/")


@app.local_entrypoint()
def main(prompt: str = "photo of knyface person, a Kenyan face, soft window light, 50mm",
         seed: int = 42):
    """modal run app/modal_app.py --prompt "…" """
    png = generate.remote(prompt, "", seed)
    out = Path("renders")
    out.mkdir(exist_ok=True)
    path = out / f"modal-seed-{seed}.png"
    path.write_bytes(png)
    print(f"wrote {path} ({len(png)/1024:.0f} KB)")
