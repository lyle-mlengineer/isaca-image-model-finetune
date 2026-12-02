# Faces of Kenya

**Fine-tuning an image model to generate realistic Kenyan faces — on a free Colab T4, in about 75 minutes, for £0.**

This repo is a complete, self-contained teaching kit: the deck, the handbook, a runnable
notebook, and the code to publish and deploy the result. It assumes you know some Python
and nothing at all about diffusion models.

```bash
git clone https://github.com/lyle-mlengineer/isaca-image-model-finetune.git
cd isaca-image-model-finetune
open docs/Kenyan-Faces-Deck.pdf        # or the notebook, if you just want to train
```

---

## What you get

| File | What it is |
|---|---|
| **[`docs/Kenyan-Faces-Deck.pdf`](docs/Kenyan-Faces-Deck.pdf)** | 56-slide deck: AI → computer vision → transformers → diffusion → the recipe → shipping. |
| **[`docs/Kenyan-Faces-Slides.pptx`](docs/Kenyan-Faces-Slides.pptx)** | The same deck as an editable PowerPoint, with speaker notes. |
| **[`docs/Kenyan-Faces-Handbook.pdf`](docs/Kenyan-Faces-Handbook.pdf)** | The long-form companion: every idea in the deck, written out, with the full recipe. |
| **[`docs/Kenyan-Faces-Handbook.docx`](docs/Kenyan-Faces-Handbook.docx)** | Editable handbook. |
| **[`notebooks/kenyan_faces_finetune_colab.ipynb`](notebooks/kenyan_faces_finetune_colab.ipynb)** | The whole run, end to end, ready to open in Colab. |
| **`scripts/`** | Dataset prep, training wrapper, CLI inference. |
| **`app/`** | A Gradio UI, a Modal deployment, and a Hugging Face Space config. |

The result is a **14 MB LoRA adapter** that turns Stable Diffusion 1.5 into a generator of
photorealistic Kenyan faces, bound to the trigger token `knyface`.

Every document is built from the same sources as the code, so they cannot drift out of
date: the deck from `slides/content.py`, the handbook from `docs/handbook.md`, and the
notebook from `scripts/build_notebook.py`.

---

## Choose your path

| If you want to… | Start here | Time |
|---|---|---|
| **Just generate faces** | `app/ui.py`, or the Space / Modal URL once deployed | 2 min |
| **Train your own adapter** | the Colab notebook, top to bottom | ~1 h 30 |
| **Understand how it works** | `docs/Kenyan-Faces-Handbook.pdf`, Parts I–V | ~3 h |
| **Present it to others** | `docs/Kenyan-Faces-Deck.pdf` + `docs/speaker-notes.md` | — |
| **Ship a public demo** | Publish to Hugging Face, then deploy to Modal | ~20 min |

## The 60-second version

### Before you begin

- [ ] A Google account (for Colab) — no GPU needed on your own machine
- [ ] A free [Hugging Face account](https://huggingface.co/join) and a **write** token
- [ ] About forty minutes of uninterrupted runtime, and a browser tab you can leave open
- [ ] Optional, for deployment: a [Modal](https://modal.com) account (free credits included)

### Then, three steps

1. Open the notebook in Colab with a **T4 GPU** runtime
   (*Runtime → Change runtime type → T4 GPU*). Do this before running anything.
2. Add your Hugging Face token as a Colab secret called `HF_TOKEN` (key icon in the left
   sidebar → *Notebook access* on). The token never appears in the notebook.
3. Run the cells. It audits the data, trains for ~70 minutes, shows you before/after
   comparisons, uploads the adapter to your Hugging Face account, and launches a UI.

Everything else in this repo exists to explain, reproduce, or ship that.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lyle-mlengineer/isaca-image-model-finetune/blob/main/notebooks/kenyan_faces_finetune_colab.ipynb)

---

## Contents

```
.
├── notebooks/kenyan_faces_finetune_colab.ipynb   # the guided run
├── scripts/
│   ├── prepare_dataset.py    # audit, filter, square-crop, caption
│   ├── train_lora.py         # opinionated wrapper around the official script
│   ├── inference.py          # CLI generation
│   ├── build_docs.py         # handbook → PDF (WeasyPrint) + DOCX (python-docx)
│   ├── build_notebook.py     # regenerates the Colab notebook
│   └── fetch_assets.py       # fonts + credited dataset samples for the deck
├── app/
│   ├── ui.py                 # Gradio Blocks — used by Colab, Spaces and Modal
│   ├── modal_app.py          # serverless GPU deployment
│   └── space/                # README + requirements for a ZeroGPU Space
├── slides/                   # the deck, as a Python content model + SVG figures
├── docs/                     # deck PDF, slides PPTX, handbook PDF/DOCX, notes
├── build/                    # render intermediates (git-ignored)
├── assets/                   # fonts, 12 credited dataset samples, figures
└── requirements.txt
```

---

## Quickstart: Colab (recommended)

No install, no local GPU. Open the notebook, pick **Runtime → Change runtime type → T4 GPU**,
and run top to bottom.

The notebook is deliberately verbose: it explains each decision at the point you make it,
including why the folder must contain images only, and why the loss curve is not the thing
to watch.

**Cost:** a free T4 for ~75 minutes. If you pay for Colab Pro, a T4 costs roughly $0.35/hour
— about $0.40 for this run.

---

## Quickstart: local

You need Python 3.10–3.12 and a CUDA GPU with ~10 GB free. On macOS or CPU it will run,
but you will wait a long time for each image.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

make data      # download, audit, crop, caption  → data/train + data/preview.jpg
make train     # ~75 min on a T4                 → lora/knyface/
make infer     # 4 images + a contact sheet        → renders/
make ui        # http://localhost:7860
```

`make help` lists every target.

---

## The dataset

[`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces)

| | |
|---|---|
| Images | **1,113** — 889 train / 107 validation / 117 test |
| Format | three parquet files, one `image` column, one `label` column |
| Size | ~84 MB |
| Median resolution | **239 × 281** (portrait, not square) |
| Captions | none |
| Licence field | **none** |

Three consequences, all of which shape the recipe:

- **No captions → DreamBooth.** One fixed prompt for every image, with a rare trigger token.
- **Not square → centre-crop to 384.** Stretching distorts faces; cropping does not.
- **Small and low-resolution → 384 px, rank 16, 1500 steps.** The dataset's median image is
  only 239 × 281, so 384 px is already a mild upscale. The step count, not the resolution,
  is what buys skin texture and hair detail from a set this small.

`scripts/prepare_dataset.py` prints the audit and rejects anything it cannot defend:

```bash
python scripts/prepare_dataset.py --out data/train --size 384
```

```
AUDIT
  source images     889
  median resolution 239 x 281
  smallest          ...
  largest           ...
  dropped  too small        ...
  dropped  duplicate        ...
  dropped  extreme aspect   ...
  kept              ...  (...%)
  output            data/train/  @ 384px, JPEG q95
```

Expect roughly 5–10% of a scraped dataset to fall out as too small, near-duplicate, or
extreme aspect. The exact numbers are printed, not estimated — read them before you train.

> **Gotcha.** The official training script opens *every* entry in the data folder. A stray
> `dataset.json` becomes `UnidentifiedImageError` two minutes into the run. That is why the
> manifest lives one level up, in `data/`.

---

## Training

### The script

```bash
python scripts/train_lora.py --dataset data/train --output lora/knyface
```

It prints the exact `accelerate` command it runs, so you can copy it and leave. Use
`--dry-run` to see it without training.

### The raw command

```bash
pip install diffusers==0.42.1 transformers==5.22.1 accelerate==1.15.0 peft==0.21.2 \
  bitsandbytes==0.50.2 "torchao>=0.16.0"
curl -O https://raw.githubusercontent.com/huggingface/diffusers/v0.42.1/examples/dreambooth/train_dreambooth_lora.py

accelerate launch train_dreambooth_lora.py \
  --pretrained_model_name_or_path="stable-diffusion-v1-5/stable-diffusion-v1-5" \
  --instance_data_dir="/content/data/train" \
  --output_dir="/content/knyface-lora" \
  --instance_prompt="photo of knyface person, a Kenyan face" \
  --resolution=384 --center_crop \
  --train_batch_size=1 --gradient_accumulation_steps=4 \
  --learning_rate=1e-4 --lr_scheduler=cosine --lr_warmup_steps=100 \
  --max_train_steps=1500 --checkpointing_steps=300 \
  --mixed_precision=fp16 --gradient_checkpointing \
  --use_8bit_adam --rank=16 --seed=42 --report_to=tensorboard
```

The `pip install` line is pinned exactly, not with ranges: Colab's image moves under you.
The training script must come from the same tag as the library, because it calls
`check_min_version()` on itself. `torchao` is the exception — a floor, not a pin,
because nothing in this run needs it: diffusers declares it as an optional extra
(`>=0.15.0`) and probes for it at import time, so a current copy is one less way to
fail.

`--report_to=tensorboard` is inert here — the script never calls
`accelerator.init_trackers()`, so nothing is written. Do not use `--report_to=none`,
which every older tutorial shows: accelerate 1.x dropped `"none"` from the accepted
trackers and exits at startup with `Unsupported logging capability: none`.

### What the important flags do

| Flag | Value | Why |
|---|---|---|
| `--instance_prompt` | `photo of knyface person, a Kenyan face` | The only caption. The trigger lives here. |
| `--rank` | `16` | Enough capacity for a domain; 64 starts memorising. |
| `--resolution` | `384` | ~2.7 s per step instead of 4.8 s at 512, so 1500 steps fit a lunch break. |
| `--gradient_accumulation_steps` | `4` | Effective batch 4 inside 16 GB. |
| `--max_train_steps` | `1500` | 1500 × 4 = 6000 passes ≈ 6.7 epochs over 889 images. |
| `--use_8bit_adam` | on | Halves optimiser memory. Non-negotiable on a T4. |
| `--gradient_checkpointing` | on | ~40% less activation memory for ~30% more time. |
| `--checkpointing_steps` | `300` | Five checkpoints (300…1500); the last two are kept. |

**How long:** ~75 minutes on a free T4 (1500 steps at ~2.7 s each, plus model load and
checkpoint saves). **How much:** £0, or ~$0.40 of paid Colab.

**Steps vs resolution.** 1500 steps at 384 px is the default: ~6.7 epochs, ~75 minutes, and
enough passes to leave the undercooked look behind. If you have the GPU budget, the same
1500 steps at 512 px is ~2 hours and buys a little more skin texture — the dataset's median
image is only ~240 × 280, so it does not buy much else.

**What good looks like:** the loss drops fast for the first 100 steps, then wobbles between roughly
0.05 and 0.2 forever. It is a prediction of random noise; it is noisy by construction. Judge
the model by looking at images, not at the curve.

---

## Inference

```bash
python scripts/inference.py \
  --prompt "photo of knyface person, a Kenyan face, market at dusk, 35mm" \
  --seeds 42 43 44 45 \
  --out renders/
```

Writes `renders/seed-42.png` … plus a contact sheet. `--no-lora` gives you the baseline for
comparison, which is the only honest way to show that training did anything.

Prompt advice that actually matters:

- **Keep `knyface` early.** Token position is a real effect in CLIP conditioning.
- **Describe the photograph, not the vibe.** "Soft window light, 50mm, shallow depth of
  field" works because the dataset contains photographs like that. "Ethereal" does not.
- **Use the negative prompt for the failure modes you actually see:** `cartoon, 3d render,
  plastic skin, blurry, deformed`.
- **28 steps, CFG 6.5** with DPM-Solver++. Above CFG 9 faces go waxy; below 4 the prompt
  stops mattering.

---

## Publish to Hugging Face

### The adapter

```bash
hf auth login
hf repo create <your-name>/kenyan-faces-sd15-lora --repo-type model
hf upload <your-name>/kenyan-faces-sd15-lora lora/knyface . --exclude "checkpoint-*"
```

Or let the trainer do it: `--push-to-hub <your-name>/kenyan-faces-sd15-lora`. It writes a
model card with the trigger token, the intended use, and the out-of-scope list.

Anyone can then load it in three lines:

```python
from diffusers import StableDiffusionPipeline
import torch

pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float16
).to("cuda")
pipe.load_lora_weights("<your-name>/kenyan-faces-sd15-lora")
pipe("photo of knyface person, a Kenyan face").images[0].save("face.png")
```

### A free demo Space

1. Create a new **Gradio** Space with **ZeroGPU** hardware.
2. Upload `app/ui.py` and rename it to `app.py`.
3. Upload `app/space/README.md` and `app/space/requirements.txt` unchanged.

`app/ui.py` detects `SPACE_ID` and loads the published adapter automatically. On ZeroGPU it
uses `spaces.GPU(duration=60)`; everywhere else that decorator is a no-op, so the same file
runs on Colab, on your laptop, and on Modal.

---

## Deploy to Modal

Modal gives the app a GPU only while someone is using it. Idle, it costs nothing.

```bash
pip install modal
modal setup                                      # browser login
modal secret create huggingface HF_TOKEN=hf_…    # a *write* token
modal run app/modal_app.py::download             # copy the weights to a volume
modal deploy app/modal_app.py                    # prints a public HTTPS URL
```

What the app does:

- **Image** — Debian + Python 3.11 + torch + diffusers, built once and cached.
- **Volume** — the base model and the adapter live at `/weights`, so a cold start does not
  re-download 4 GB.
- **GPU** — L4, scale to zero after 120 s idle, max two containers.
- **Two front doors** — the same Gradio Blocks served as an ASGI app, plus a
  `generate()` function you can call from Python or `modal run`.

```bash
modal run app/modal_app.py --prompt "photo of knyface person, golden hour" --seed 7
```

Cold start is 30–60 s. For a live demo, set `min_containers=1` so the first visitor does not
wait.

---

## Building the documents

The deck is generated from a single Python content model (`slides/content.py`), so the PDF,
the PowerPoint and the speaker notes cannot drift apart.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt     # + Chrome, LibreOffice and poppler-utils on PATH

make deck     # slides/deck.html → docs/Kenyan-Faces-Deck.pdf   (56 pages, 16:9)
make slides   # docs/Kenyan-Faces-Slides.pptx                  (editable, speaker notes)
make docs     # docs/Kenyan-Faces-Handbook.pdf + .docx          (A4, ~50 pages)
```

All three targets are repeatable: same content and same layout on every machine, because
the fonts and figures travel with the repo rather than being fetched at build time. The
deck is a single HTML file printed to PDF by headless Chrome; the handbook is Markdown
rendered by WeasyPrint (PDF) and python-docx (DOCX). Both share the same palette, fonts,
and figure set as the slides.

**The DOCX needs one pass to paginate.** `make docs` builds the Word file, renders it once
with LibreOffice to discover which page each heading lands on, then rebuilds with the
contents page filled in. If LibreOffice is not installed, the contents page still lists
every section but without page numbers.

Figures are hand-built SVG (`slides/figures.py`), rasterised at 2× for PowerPoint and
reused by the handbook. No chart library, no stock imagery, no template.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `exit 1 after 1 min` (Colab notebook) | `accelerate` reports only the child's exit code; the traceback is above it | the notebook writes every run to `/content/train.log` and the next cell names the cause |
| `Unsupported logging capability: none` | accelerate 1.x dropped `--report_to=none` | delete the flag — nothing is logged either way |
| `CUDA out of memory` at step 0 | batch, resolution, or a stale runtime | `--resolution 320`, restart the runtime |
| `UnidentifiedImageError` | non-image files in the data folder | keep the manifest one level up |
| Faces look waxy | too many steps | load `checkpoint-900` instead of the final weights |
| `knyface` has no effect | trigger missing from `--instance_prompt` | it must be in every caption |
| Every prompt looks the same | overfitting | fewer steps, lower rank |
| `401` loading the dataset | not logged in | `hf auth login` |
| `xformers` import error | version mismatch with torch | drop the flag; PyTorch SDPA is fine |
| Loss stuck near 1.0 | learning rate too low | `--learning_rate=1e-4` |
| Training silent for minutes | it is loading, compiling, caching | wait; watch `nvidia-smi` |
| Gallery stays empty after **Generate** | an exception inside `generate()` — OOM, unloadable adapter, or an API move in a new Gradio | `app/ui.py` raises `gr.Error`, so the browser shows the message and the server log keeps it; the notebook cell prints it to the cell output |
| `TypeError: launch() got an unexpected keyword argument 'show_api'` | Gradio 6 dropped it, and moved `theme`/`css` from `Blocks()` to `launch()` | already handled: `app/ui.py` asks `inspect` which version it has and passes them to the right place |

---

## Ethics, consent, law

The dataset is public photographs of **real people** who did not choose to be training data.
That does not make this illegal everywhere, but it does impose obligations:

1. **Do not generate a specific person.** The model learns a distribution, not an identity —
   but a determined user can push it toward one. Do not help them.
2. **Label the output.** A visible AI-generated mark, or C2PA metadata, is the minimum.
   Kenya's *Computer Misuse and Cybercrimes Act* (2018) and comparable laws elsewhere treat
   deceptive synthetic media seriously.
3. **Keep a safety checker in production.** The demo code disables it to stay fast. That is a
   teaching decision, not a deployment decision.
4. **Write down what the data is.** "Public figures, public photos, no explicit consent"
   belongs in the model card, not in a footnote.
5. **Publish the improvements.** Better captions, a licence audit, consent records — put them
   back into the dataset.

---

## Licence and credits

- **Code in this repo:** MIT — see [`LICENSE`](LICENSE).
- **Base model:** [Stable Diffusion 1.5](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5),
  CreativeML OpenRAIL-M. Its use restrictions travel with anything you generate.
- **Dataset:** [`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces).
  No licence field. The 12 sample images in `assets/dataset/` are credited in
  [`assets/dataset/credits.json`](assets/dataset/credits.json).
- **Training script:** Hugging Face `diffusers`, Apache-2.0.
- **Fonts:** Fraunces (SIL OFL), Inter (SIL OFL), JetBrains Mono (SIL OFL).

Built as a teaching artefact. If you use the deck, keep the ethics section in it.
