---
title: Kenyan Faces LoRA
emoji: 🇰🇪
colorFrom: orange
colorTo: gray
sdk: gradio
sdk_version: 5.0.0
app_file: app.py
pinned: false
license: other
models:
  - lyle-mlengineer/kenyan-faces-sd15-lora
---

# Kenyan Faces LoRA — demo Space

A Stable Diffusion 1.5 LoRA fine-tuned on
[`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces).

## How to build this Space

1. Create a new **Gradio** Space.
2. Upload `app/ui.py` from this repo and rename it to **`app.py`**.
3. Upload this `README.md` and `requirements.txt` unchanged.
4. In *Settings → Variables*, nothing is required. `LORA_PATH` defaults to the
   published adapter when `SPACE_ID` is set.
5. Hardware: **ZeroGPU** (free tier) is enough at 512 px. Set the GPU duration
   in `app/ui.py` (`spaces.GPU(duration=60)`) if you raise the resolution.

## What it is not

Trained on public photographs of Kenyan public figures. It learns a
distribution, not a person. Do not use it to depict real people saying or doing
things they did not. Keep the safety checker on for any public deployment — the
demo code disables it only because this Space is a teaching artefact.
