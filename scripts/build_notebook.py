"""Generate notebooks/kenyan_faces_finetune_colab.ipynb (run once, then edit the notebook)."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "notebooks" / "kenyan_faces_finetune_colab.ipynb"


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.strip("\n").splitlines(True),
    }


cells = []

# ---------------------------------------------------------------- 1
cells.append(md(r'''
# Fine-tune Stable Diffusion for Kenyan faces

**A complete run on a free Colab T4.** By the end of this notebook you will have a
14 MB LoRA adapter that turns Stable Diffusion 1.5 into a generator of realistic
Kenyan faces, a public URL that anyone can use, and a decent mental model of what
happened in between.

| | |
|---|---|
| **Time** | ~10 min setup + **~75 min training** |
| **Cost** | £0 on Colab's free T4 |
| **Data** | [`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces) — 889 train / 107 val / 117 test |
| **Base model** | Stable Diffusion 1.5 (CreativeML OpenRAIL-M) |
| **What you need** | A Google account, a Hugging Face account, a free T4 runtime |

### Before you start

1. **Runtime → Change runtime type → T4 GPU.** Do this first; everything below assumes it.
2. **Get a Hugging Face token** with *write* permission: <https://huggingface.co/settings/tokens>.
3. **Add it to Colab** as a secret called `HF_TOKEN` (the key icon in the left sidebar),
   and toggle "Notebook access" on. That way the token never appears in the notebook.

### What we are actually doing

We are not teaching the model what a face is. Stable Diffusion already knows that.
We are teaching it what *this dataset's* faces look like — skin tones, lighting,
framing, the specific way a Nairobi studio photograph is lit — and binding that
knowledge to a rare token, `knyface`, so it can be summoned on demand.

> **On the data.** These are public photographs of Kenyan public figures, collected
> into a Hugging Face dataset. The dataset has no licence field, and "publicly
> posted" is not the same as "consented to being a training example". Read the
> ethics section at the bottom before you publish anything made with this model.
'''))

# ---------------------------------------------------------------- 2
cells.append(md(r'''
## 0 · Check the hardware

Everything downstream is a memory budget. A T4 has 16 GB, of which you get about
15. If this cell prints `available False`, stop and fix the runtime type — training
on CPU is not slow, it is impossible.
'''))

cells.append(code(r'''
!nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader

import torch
print(f"torch {torch.__version__} · cuda {torch.version.cuda} · available {torch.cuda.is_available()}")
assert torch.cuda.is_available(), "Runtime → Change runtime type → T4 GPU, then run this cell again."
'''))

# ---------------------------------------------------------------- 3
cells.append(md(r'''
## 1 · Install five packages

Colab already ships a CUDA build of torch. **Do not reinstall it** — you will wait
ten minutes and then discover a version mismatch. We only add the pieces that are
missing, pinned exactly to a combination that is known to work together. Exact pins,
not ranges: the Colab image moves under you, and `accelerate` in particular changed
what its flags accept between 0.x and 1.x.

`diffusers` is the library; `peft` implements LoRA; `accelerate` launches the
training loop; `bitsandbytes` provides the 8-bit optimiser; `transformers` supplies
the CLIP text encoder.

`torchao` gets a floor rather than an exact pin, because nothing here needs it and
everything checks for it: diffusers declares `torchao>=0.15.0` as an optional extra
and its import utilities probe for the package, so a present-and-current copy is one
less way to fail at import time. The run itself never enables torchao.
'''))

cells.append(code(r'''
%pip install -q "diffusers==0.42.1" "transformers==5.22.1" "accelerate==1.15.0" "peft==0.21.2" "bitsandbytes==0.50.2" "torchao>=0.16.0" "datasets"

import accelerate, bitsandbytes, diffusers, peft, torchao, transformers
for module in (diffusers, transformers, accelerate, peft, bitsandbytes, torchao):
    print(f"{module.__name__:<14} {module.__version__}")
'''))

# ---------------------------------------------------------------- 4
cells.append(md(r'''
## 2 · Log in to Hugging Face

You need this twice: once to download the dataset and the base model, once to
upload your result. If you added the `HF_TOKEN` secret, this cell is silent.
'''))

cells.append(code(r'''
from huggingface_hub import login

try:
    from google.colab import userdata
    token = userdata.get("HF_TOKEN")
except Exception:
    token = None

if token:
    login(token=token)
    print("logged in from the HF_TOKEN secret")
else:
    print("No HF_TOKEN secret found — paste a *write* token below.")
    login()
'''))

# ---------------------------------------------------------------- 5
cells.append(md(r'''
## 3 · Look at the data before you touch a model

Three questions, in this order:

1. **How many images, and how are they split?** 889 training images is enough for a
   domain LoRA and not enough for a new style from scratch.
2. **How big are they?** If the median is 240×280, then training at 384 px is a
   mild upscale — fine, but it means the model will never invent detail that was not there.
3. **What is in them?** Studio headshots and street photography produce different
   models. You are about to learn the dataset's habits, not just its faces.
'''))

cells.append(code(r'''
from datasets import load_dataset

ds = load_dataset("lyle-mlengineer/kenyan-celeb-faces", split="train")
print(ds)
print("\ncolumns:", ds.column_names)
print("rows   :", len(ds))
print("\nfeatures:")
print(ds.features)
'''))

# ---------------------------------------------------------------- 6
cells.append(md(r'''
The dataset has exactly one image column and one label column. No captions, no
metadata, no licence. That single fact decides the whole training recipe: with no
captions we use **DreamBooth** — one fixed prompt for every image — rather than a
caption-conditioned fine-tune.
'''))

cells.append(code(r'''
from PIL import Image, ImageDraw
from IPython.display import display


def grid(items, cols=6, cell=150, label_height=18):
    """A contact sheet. Used throughout this notebook to look at many images at once."""
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + label_height)), "#F7F2E7")
    draw = ImageDraw.Draw(sheet)
    for i, (img, label) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = c * cell, r * (cell + label_height)
        sheet.paste(img.convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 4, y + cell + 3), label, fill="#6E7064")
    return sheet


samples = [(ds[i]["image"], f"{i} · {ds[i]['image'].size[0]}×{ds[i]['image'].size[1]}") for i in range(12)]
display(grid(samples, cols=6, cell=140))
'''))

cells.append(code(r'''
# Resolution and brightness audit, as text you can actually read.
from PIL import ImageStat

sizes = [im.size for im in ds["image"]]
widths = sorted(w for w, _ in sizes)
heights = sorted(h for _, h in sizes)

print(f"median  {widths[len(widths)//2]} × {heights[len(heights)//2]}")
print(f"min     {widths[0]} × {min(heights)}")
print(f"max     {widths[-1]} × {max(heights)}")
print(f"square  {sum(1 for w, h in sizes if w == h) / len(sizes):.0%} of images\n")

buckets = [(0, 128), (128, 192), (192, 256), (256, 384), (384, 512), (512, 10**5)]
counts = [sum(1 for w, _ in sizes if lo <= w < hi) for lo, hi in buckets]
peak = max(counts)
for (lo, hi), n in zip(buckets, counts):
    bar = "█" * round(n / peak * 44)
    print(f"{lo:>4}–{hi if hi < 10**5 else '+':<4} {bar:<44} {n:>4}")

bright = [ImageStat.Stat(im.convert("L")).mean[0] for im in ds["image"]]
print(f"\nbrightness  mean {sum(bright)/len(bright):.0f}/255  ·  "
      f"darkest {min(bright):.0f}  ·  brightest {max(bright):.0f}")
'''))

# ---------------------------------------------------------------- 7
cells.append(md(r'''
## 4 · Prepare: filter, square-crop, caption

Four things happen here, and each one is a decision you could defend out loud:

| Step | Why |
|---|---|
| **Drop tiny images** | Below ~160 px the face is a smudge; the model learns mush. |
| **Drop extreme crops** | A 3:1 panorama centre-cropped to a square is mostly background. |
| **Drop near-duplicates** | Twenty frames of the same shot teach the model one photograph. |
| **Square-crop to 384** | Matches the run's resolution and flatters the source images. Stretching distorts faces; cropping does not. |

The caption is the same for every image: `photo of knyface person, a Kenyan face`.
`knyface` is the **trigger token** — a rare string the tokenizer splits into
fragments it has never seen together, so the model is free to attach a new meaning
to it. That new meaning is your dataset.
'''))

cells.append(code(r'''
import hashlib
import json
from pathlib import Path

SRC_SPLIT = "train"          # never train on validation or test
SIZE = 384
MIN_SIDE = 160
MAX_RATIO = 2.2
TRIGGER = "knyface"
CAPTION = f"photo of {TRIGGER} person, a Kenyan face"

OUT = Path("/content/data/train")
OUT.mkdir(parents=True, exist_ok=True)
for stale in OUT.glob("*.jpg"):
    stale.unlink()


def fingerprint(img):
    """Near-duplicate key: 32×32 greyscale, hashed. Catches re-encodes and re-crops."""
    return hashlib.sha1(img.convert("L").resize((32, 32), Image.Resampling.BILINEAR).tobytes()).hexdigest()


def square(img):
    w, h = img.size
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    return img.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.Resampling.LANCZOS)


seen, kept, dropped = set(), [], {"too small": 0, "extreme aspect": 0, "duplicate": 0, "too dark/blown": 0}

for row in ds:
    img = row["image"].convert("RGB")
    w, h = img.size
    grey = ImageStat.Stat(img.convert("L")).mean[0]

    if min(w, h) < MIN_SIDE:
        dropped["too small"] += 1
        continue
    if max(w, h) / min(w, h) > MAX_RATIO:
        dropped["extreme aspect"] += 1
        continue
    if grey < 18 or grey > 240:
        dropped["too dark/blown"] += 1
        continue

    key = fingerprint(img)
    if key in seen:
        dropped["duplicate"] += 1
        continue
    seen.add(key)

    name = f"{len(kept):04d}.jpg"
    square(img).save(OUT / name, quality=95, subsampling=0)
    kept.append(name)

print(f"kept {len(kept)} of {len(ds)} images ({len(kept)/len(ds):.0%})")
for reason, n in dropped.items():
    print(f"  dropped {reason:<16} {n}")

manifest = {"source": "lyle-mlengineer/kenyan-celeb-faces", "split": SRC_SPLIT,
            "trigger": TRIGGER, "caption": CAPTION, "size": SIZE,
            "count": len(kept), "dropped": dropped}
Path("/content/data/dataset.json").write_text(json.dumps(manifest, indent=2))
print("\nwrote /content/data/dataset.json")
'''))

cells.append(md(r'''
One detail that will bite you if you skip it: **the training folder must contain
images only.** The official script opens every entry in the directory, so a stray
`dataset.json` becomes an `UnidentifiedImageError` two minutes into training. That is
why the manifest lives one level up.
'''))

cells.append(code(r'''
from pathlib import Path

files = sorted(Path("/content/data/train").glob("*.jpg"))
items = [(Image.open(p), p.stem) for p in files[:24]]
sheet = grid(items, cols=8, cell=128)
sheet.save("/content/data/preview.jpg", quality=90)
display(sheet)
print(f"{len(files)} files · {sum(p.stat().st_size for p in files)/1e6:.1f} MB · saved /content/data/preview.jpg")
'''))

# ---------------------------------------------------------------- 8
cells.append(md(r'''
## 5 · Meet the base model (the baseline you will beat)

Before training, generate the prompt we are going to use. The base model has never
seen the token `knyface`, so it treats it as noise and draws a generic face. That
gap — between "a face" and "a Kenyan face from this dataset" — is the entire point
of the next hour.

Saving these four images now is not optional. A before/after pair is the only
honest evidence that training did anything.
'''))

cells.append(code(r'''
import gc
import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

BASE_MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
PROMPT = "photo of knyface person, a Kenyan face, soft window light, 50mm"
NEGATIVE = "cartoon, 3d render, plastic skin, blurry, deformed, watermark"

pipe = StableDiffusionPipeline.from_pretrained(
    BASE_MODEL, torch_dtype=torch.float16, safety_checker=None, requires_safety_checker=False
).to("cuda")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.set_progress_bar_config(disable=True)
print("loaded", BASE_MODEL)
'''))

cells.append(code(r'''
baseline = []
for seed in (42, 43, 44, 45):
    gen = torch.Generator("cuda").manual_seed(seed)
    img = pipe(PROMPT, negative_prompt=NEGATIVE, num_inference_steps=24,
               guidance_scale=6.5, generator=gen).images[0]
    img.save(f"/content/baseline-{seed}.png")
    baseline.append((img, f"base · seed {seed}"))

display(grid(baseline, cols=4, cell=190))
print("knyface means nothing to this model yet. Remember what these look like.")
'''))

cells.append(code(r'''
# Training needs the whole GPU. Give the inference pipeline back first.
del pipe
gc.collect()
torch.cuda.empty_cache()
print(f"{torch.cuda.memory_allocated()/1e9:.2f} GB still allocated · "
      f"{torch.cuda.memory_reserved()/1e9:.2f} GB reserved")
'''))

# ---------------------------------------------------------------- 9
cells.append(md(r'''
## 6 · Train

The training script is **one file**. You do not need to clone the diffusers repo —
you need the file, pinned to the same tag as the library you installed.

What the important flags do:

| Flag | Meaning |
|---|---|
| `--instance_prompt` | The caption used for every image. This is where the trigger lives. |
| `--rank=16` | LoRA capacity. 16 is plenty for a domain; 64 starts memorising. |
| `--gradient_accumulation_steps=4` | Four images per optimiser step → effective batch 4 inside 16 GB. |
| `--max_train_steps=1500` | 1500 × 4 = 6000 image passes ≈ 6.7 epochs over 889 images. |
| `--use_8bit_adam` | Halves optimiser memory. Non-negotiable on a T4. |
| `--gradient_checkpointing` | Trades ~30% speed for ~40% less activation memory. |
| `--checkpointing_steps=300` | Five checkpoints (300…1500); the last two are kept, so you can pick with your eyes, not the loss. |
| `--report_to=tensorboard` | Inert here: the script never calls `init_trackers`, so nothing is written. Never `none` — accelerate 1.x rejects it. |

**What to expect:** about 70 minutes of stepping on the free T4 (~75 with model load and
checkpoint saves), and a loss that falls fast for the first 100 steps, then wobbles between
roughly 0.05 and 0.2. Loss on this objective is noisy by construction — it is a prediction
of random noise. Do not chase it.

384 px is the time trade: ~2.7 s per step instead of 4.8 s at 512, so 1500 steps fits in a
lunch break. The dataset's median image is only ~240 × 280, so the extra pixels at 512 buy
some skin texture and not much else. Have the GPU budget? `--resolution=512` at the same
1500 steps is ~2 hours.
'''))

cells.append(code(r'''
import urllib.request
from pathlib import Path

URL = ("https://raw.githubusercontent.com/huggingface/diffusers/v0.42.1/"
       "examples/dreambooth/train_dreambooth_lora.py")
script = Path("/content/train_dreambooth_lora.py")
script.write_bytes(urllib.request.urlopen(URL, timeout=60).read())
text = script.read_text()

# If the tag moves, this URL answers with a 14-byte "404: Not Found" page instead of
# the script, and accelerate fails a minute later with a SyntaxError. Check, do not hope.
assert "class DreamBoothDataset" in text and "def main(args)" in text, (
    f"{URL} did not return the training script")
print(f"{script} · {len(text.splitlines()):,} lines · tag v0.42.1")
'''))

cells.append(code(r'''
import os
import subprocess
import time
from pathlib import Path

OUTPUT = "/content/knyface-lora"
LOG = Path("/content/train.log")

# The three ways this cell dies in under a minute, caught before it starts.
data = Path("/content/data/train")
images = [p for p in data.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}]
junk = [p.name for p in data.glob("*") if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}]
assert data.is_dir(), "no /content/data/train — run the prepare cell in section 4 first"
assert images, "dataset folder is empty — re-run the prepare cell in section 4"
assert not junk, f"non-image files in the dataset folder: {junk[:5]} — the trainer opens every entry"

import torch
free, total = torch.cuda.mem_get_info()
print(f"dataset  {len(images):,} images · gpu {free/1e9:.1f} GB free of {total/1e9:.1f} GB\n")

cmd = [
    "accelerate", "launch",
    "--mixed_precision=fp16", "--num_processes=1",
    "train_dreambooth_lora.py",
    f"--pretrained_model_name_or_path={BASE_MODEL}",
    "--instance_data_dir=/content/data/train",
    f"--output_dir={OUTPUT}",
    f"--instance_prompt={CAPTION}",
    "--resolution=384", "--center_crop",
    "--train_batch_size=1", "--gradient_accumulation_steps=4",
    "--learning_rate=1e-4", "--lr_scheduler=cosine", "--lr_warmup_steps=100",
    "--max_train_steps=1500", "--checkpointing_steps=300",
    "--checkpoints_total_limit=2",
    "--mixed_precision=fp16", "--gradient_checkpointing",
    "--use_8bit_adam", "--allow_tf32",
    "--rank=16", "--seed=42", "--report_to=tensorboard",
    # tensorboard and not "none": accelerate 1.x dropped "none" and dies at startup with
    # "Unsupported logging capability". Nothing is written either way — the script never
    # calls accelerator.init_trackers().
]

print(" ".join(cmd).replace(" --", " \\\n  --"), "\n")
env = dict(os.environ, PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
           TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1")

BARS = ("it/s]", "s/it]")   # tqdm updates: written to the log, kept out of the cell

started = time.time()
with LOG.open("w") as log, subprocess.Popen(
    cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
) as proc:
    for line in proc.stdout:
        log.write(line)
        if not any(bar in line for bar in BARS):
            print(line, end="")
    status = proc.wait()

print(f"\nexit {status} after {(time.time()-started)/60:.0f} min · full output in {LOG}")
if status != 0:
    print("the reason is in the lines above, not in that sentence — run the next cell")
'''))

cells.append(md(r'''
### When it says `exit 1`

`accelerate` runs the script as a child process. When the child dies, it reports one line
— `exit 1 after 1 min` — and the traceback scrolls past above it, mixed in with the
progress bar. This cell pulls the last of `/content/train.log` out and names the cause, so
you are not guessing from a single line.
'''))

cells.append(code(r'''
from pathlib import Path

log = Path("/content/train.log")
text = log.read_text(errors="ignore") if log.exists() else ""

if not text:
    print("no log yet — run the training cell first")
else:
    print("last lines of", log, "\n")
    print("\n".join(text.splitlines()[-25:]))

    KNOWN = [
        ("CUDA out of memory", "Out of memory. Everything that saves memory is already on; "
         "restart the runtime first (Runtime → Disconnect and delete runtime), then retry."),
        ("torch.OutOfMemoryError", "Out of memory — see above."),
        ("UnidentifiedImageError", "A non-image file sits in /content/data/train. The trainer "
         "opens every entry in the folder; keep dataset.json one level up."),
        ("must contain at least one image", "The dataset folder is empty — re-run section 4."),
        ("does not exist", "A path is wrong, almost always --instance_data_dir. Re-run section 4."),
        ("GatedRepoError", "The base model needs its licence accepted on the Hub, with this account."),
        ("401", "Login: re-run the HF token cell. The token needs read access to the base model."),
        ("LoraConfig.__init__", "peft is older than the script expects: %pip install -U 'peft>=0.13', "
         "then Runtime → Restart session, then re-run section 1."),
        ("torchvision::nms", "torch and torchvision are from different builds — usually because "
         "something pip-installed torch. Restart the runtime and re-run section 1; do not install torch."),
        ("No module named", "A package is missing, or a pip install is waiting for a restart. "
         "Runtime → Restart session, re-run section 1."),
        ("unrecognized arguments", "The local train_dreambooth_lora.py is from a different diffusers "
         "tag than the flags. Re-run the download cell."),
        ("SyntaxError", "The downloaded file is not Python — the URL served an error page. "
         "Re-run the download cell."),
        ("Unsupported logging capability", "accelerate 1.x no longer accepts `--report_to=none`. "
         "Delete that flag: with no tracker initialised, nothing is logged anyway."),
        ("import_model_class_from_model_name_or_path", "The base model repo layout is not what the "
         "script expects; check BASE_MODEL is stable-diffusion-v1-5/stable-diffusion-v1-5."),
    ]

    hits = [message for pattern, message in KNOWN if pattern in text]
    print("\nDIAGNOSIS")
    if hits:
        print("\n".join(f"  · {h}" for h in dict.fromkeys(hits)))
    else:
        print("  not a pattern this notebook knows. The last 25 lines above are the real "
              "error — paste them, not the 'exit 1' line.")

    import accelerate, bitsandbytes, diffusers, peft, torch, torchvision, transformers

    print("\nversions")
    for module in (torch, torchvision, diffusers, transformers, accelerate, peft, bitsandbytes):
        print(f"  {module.__name__:<14} {module.__version__}")
'''))

cells.append(code(r'''
from pathlib import Path

out = Path("/content/knyface-lora")
weights = out / "pytorch_lora_weights.safetensors"
print("\n".join(sorted(p.name for p in out.iterdir())))
if weights.exists():
    print(f"\n{weights}  {weights.stat().st_size/1e6:.1f} MB")
else:
    print("\nno final weights — look at the last checkpoint and the error above")
'''))

cells.append(md(r'''
### If it ran out of memory

Work down this list, one lever at a time. Change one thing, re-run, observe.

| Lever | Flag | Saves |
|---|---|---|
| 8-bit optimiser | `--use_8bit_adam` | ~25% of optimiser state |
| Gradient checkpointing | `--gradient_checkpointing` | ~40% of activations |
| Batch size 1 | `--train_batch_size=1` | a lot |
| Resolution 384 | `--resolution=384` | ~45% of compute |
| Fresh runtime | *Runtime → Disconnect and delete runtime* | leaked memory from earlier cells |

If it still fails at 384 px with all of the above, the problem is the dataset or the
script — not the GPU. Read the actual traceback; "CUDA out of memory" and
"UnidentifiedImageError" are very different failures. `/content/train.log` keeps the
whole run, so nothing is lost when the cell scrolls.
'''))

# ---------------------------------------------------------------- 10
cells.append(md(r'''
## 7 · Look at what you made

Load the adapter onto a fresh pipeline. `load_lora_weights` merges the low-rank
correction into the frozen weights at inference time — the base model on disk is
untouched, which is why the adapter is 14 MB instead of 4 GB.
'''))

cells.append(code(r'''
pipe = StableDiffusionPipeline.from_pretrained(
    BASE_MODEL, torch_dtype=torch.float16, safety_checker=None, requires_safety_checker=False
).to("cuda")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.set_progress_bar_config(disable=True)
pipe.load_lora_weights("/content/knyface-lora")
print("LoRA loaded")
'''))

cells.append(code(r'''
after = []
for seed in (42, 43, 44, 45):
    gen = torch.Generator("cuda").manual_seed(seed)
    img = pipe(PROMPT, negative_prompt=NEGATIVE, num_inference_steps=28,
               guidance_scale=6.5, generator=gen).images[0]
    img.save(f"/content/lora-{seed}.png")
    after.append((img, f"LoRA · seed {seed}"))

display(grid(after, cols=4, cell=190))
'''))

cells.append(code(r'''
# Before / after, same prompts, same seeds.
pairs = []
for seed in (42, 43, 44, 45):
    pairs.append((Image.open(f"/content/baseline-{seed}.png"), f"base · {seed}"))
    pairs.append((Image.open(f"/content/lora-{seed}.png"), f"LoRA · {seed}"))
display(grid(pairs, cols=4, cell=190))
'''))

cells.append(md(r'''
Read the comparison like a critic, not a fan:

- **Did the skin tone change?** It should have. The dataset is the teacher.
- **Did the lighting change?** Studio-ish, window light, warm — whatever the data had.
- **Did the framing change?** Head-and-shoulders is a dataset habit, not a prompt.
- **Is anything melting?** Hands, ears, jewellery, backgrounds. That is the cost of 1500 steps at 384 px.

Then try prompts the dataset supports: *studio*, *market at dusk*, *golden hour*,
*black and white*. If every prompt produces the same photograph, you have trained a
memorisation, not a distribution — go back to a checkpoint at 900 steps.
'''))

cells.append(code(r'''
variations = [
    "photo of knyface person, a Kenyan face, studio softbox, neutral background, 85mm",
    "photo of knyface person, a Kenyan face, outdoor market at dusk, warm practical lights, 35mm",
    "photo of knyface person, a Kenyan face, golden hour backlight, lens flare, 85mm",
    "photo of knyface person, a Kenyan face, black and white film portrait, grainy",
]
sweep = []
for i, prompt in enumerate(variations):
    gen = torch.Generator("cuda").manual_seed(7)
    img = pipe(prompt, negative_prompt=NEGATIVE, num_inference_steps=28,
               guidance_scale=6.5, generator=gen).images[0]
    sweep.append((img, prompt.split("Kenyan face, ")[-1][:28]))
display(grid(sweep, cols=4, cell=190))
'''))

cells.append(md(r'''
### Picking a checkpoint

Every 300 steps the script wrote a folder — 300, 600, 900, 1200, 1500. `--checkpoints_total_limit=2`
keeps the last two, so after a full run you have `checkpoint-1200`, `checkpoint-1500` and the
final weights. They are different models: the early one is more general, the last one
knows the dataset best. Load two and compare.
'''))

cells.append(code(r'''
for step in (1200, 1500):
    ckpt = f"/content/knyface-lora/checkpoint-{step}"
    if not Path(ckpt).exists():
        print("missing", ckpt)
        continue
    pipe.load_lora_weights(ckpt)
    gen = torch.Generator("cuda").manual_seed(42)
    img = pipe(PROMPT, negative_prompt=NEGATIVE, num_inference_steps=28,
               guidance_scale=6.5, generator=gen).images[0]
    display(grid([(img, f"step {step}")], cols=1, cell=300))
'''))

# ---------------------------------------------------------------- 11
cells.append(md(r'''
## 8 · Save it and publish it

Two files matter: `pytorch_lora_weights.safetensors` (the adapter) and a `README.md`
(model card). The card is not paperwork — it is how a stranger knows what the model
is, what it is not, and how to load it.
'''))

cells.append(code(r'''
from huggingface_hub import HfApi, whoami

REPO = f"{whoami()['name']}/kenyan-faces-sd15-lora"
api = HfApi()
api.create_repo(REPO, repo_type="model", exist_ok=True)

card = f"""---
base_model: {BASE_MODEL}
library_name: diffusers
tags: [lora, stable-diffusion, dreambooth, kenya]
---

# kenyan-faces-sd15-lora

A LoRA for Stable Diffusion 1.5, fine-tuned with DreamBooth on
[`lyle-mlengineer/kenyan-celeb-faces`](https://huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces)
(889 training images, 107 held out).

**Trigger token:** `{TRIGGER}`

```python
from diffusers import StableDiffusionPipeline
import torch

pipe = StableDiffusionPipeline.from_pretrained(
    "{BASE_MODEL}", torch_dtype=torch.float16
).to("cuda")
pipe.load_lora_weights("{REPO}")

image = pipe("{PROMPT}").images[0]
```

## Intended use

Photorealistic portraits of Kenyan people for illustration, casting mock-ups and
design work.

## Out of scope

Impersonating or depicting real, identifiable people; generating images of named
individuals; any use that could be mistaken for a real photograph of a real person
without a clear AI-generated label.

## Training

Rank 16, 384 px, 1500 steps, batch 1 × gradient accumulation 4, 8-bit Adam, fp16,
gradient checkpointing, on a single Tesla T4. Base model: `{BASE_MODEL}`.
"""

Path("/content/knyface-lora/README.md").write_text(card)
api.upload_folder(
    folder_path="/content/knyface-lora",
    repo_id=REPO,
    repo_type="model",
    ignore_patterns=["checkpoint-*"],
)
print("published →", f"https://huggingface.co/{REPO}")
'''))

cells.append(md(r'''
That URL is now a complete, loadable model. Anyone with `diffusers` and a GPU can
use it in three lines. This is the part most tutorials skip, and it is the part that
turns a notebook into a thing that exists.
'''))

# ---------------------------------------------------------------- 12
cells.append(md(r'''
## 9 · Put a UI on it

`demo.launch(share=True)` gives you a public `*.gradio.live` URL that lives as long
as this runtime. Good for a workshop, useless tomorrow.

The interface below is the same one shipped in `app/ui.py`, minus the model loading
(it reuses the `pipe` you already have in memory). The deployment section of the
handbook shows how `app/modal_app.py` serves this same Blocks object from a
serverless GPU, and how a Hugging Face Space does the same for free.

Note the ethics accordion. It is not decoration: once a stranger can press
**Generate**, the thing is a product, and products carry obligations.
'''))

cells.append(code(r'''
import inspect

import gradio as gr

# Gradio 6 moved `css` (and `theme`) from Blocks() to launch(). Older versions
# have no way to pass them to launch(), so it is one place or the other.
STYLE_AT_LAUNCH = "css" in inspect.signature(gr.Blocks.launch).parameters

PRESETS = {
    "Window light": "photo of knyface person, a Kenyan face, soft window light, shallow depth of field, 50mm",
    "Studio": "photo of knyface person, a Kenyan face, studio softbox, neutral background, 85mm",
    "Market, dusk": "photo of knyface person, a Kenyan face, outdoor market at dusk, warm practical lights, 35mm",
    "Editorial": "photo of knyface person, a Kenyan face, editorial portrait, muted earth tones, medium format",
    "Golden hour": "photo of knyface person, a Kenyan face, golden hour backlight, lens flare, 85mm",
    "Black and white": "photo of knyface person, a Kenyan face, black and white film portrait, grainy",
}

CSS = """
:root { --bone:#F7F2E7; --paper:#FFFDF8; --ink:#151713; --muted:#6E7064;
        --terra:#C4512B; --line:#DED6C4; }
body, .gradio-container { background: var(--bone) !important; }
#title h1 { font-family: Georgia, serif; font-weight: 500; letter-spacing:-.02em;
            color: var(--ink); font-size: 1.9rem; margin: 0; }
#title p { color: var(--muted); margin: .3rem 0 0; }
#go { background: var(--terra) !important; border: none !important; color: #fff !important;
      font-weight: 600 !important; }
"""


def generate(prompt, negative, steps, cfg, seed, count, size):
    images = []
    for i in range(int(count)):
        gen = torch.Generator("cuda").manual_seed(int(seed) + i)
        images.append((
            pipe(prompt=prompt, negative_prompt=negative,
                 num_inference_steps=int(steps), guidance_scale=float(cfg),
                 height=int(size), width=int(size), generator=gen).images[0],
            f"seed {int(seed) + i}",
        ))
    return images


with gr.Blocks(title="Kenyan faces — LoRA demo",
               **({} if STYLE_AT_LAUNCH else {"css": CSS})) as demo:
    with gr.Column(elem_id="title"):
        gr.Markdown(
            "# Kenyan faces, by a model you trained\n"
            "Stable Diffusion 1.5 + a rank-16 LoRA. The trigger token is `knyface`."
        )

    with gr.Row():
        with gr.Column(scale=5):
            prompt = gr.Textbox(label="Prompt", value=PROMPT, lines=3,
                                info="Keep `knyface` early. Describe the photograph, not the vibe.")
            presets = [gr.Button(name, size="sm") for name in PRESETS]
            negative = gr.Textbox(label="Negative prompt", value=NEGATIVE, lines=2)
            with gr.Row():
                steps = gr.Slider(12, 50, value=28, step=1, label="Steps")
                cfg = gr.Slider(1.0, 12.0, value=6.5, step=0.5, label="CFG")
            with gr.Row():
                count = gr.Slider(1, 4, value=2, step=1, label="Images")
                size = gr.Slider(384, 768, value=512, step=64, label="Size")
            with gr.Row():
                seed = gr.Number(value=42, precision=0, label="Seed", scale=3)
                dice = gr.Button("Randomise", size="sm", scale=1)
            go = gr.Button("Generate", elem_id="go", variant="primary")

        with gr.Column(scale=7):
            gallery = gr.Gallery(label=None, columns=2, height=520,
                                 object_fit="cover", show_label=False)
            with gr.Accordion("What this model is — and is not", open=False):
                gr.Markdown(
                    "Trained on **publicly posted photographs of Kenyan public figures** "
                    "collected into `lyle-mlengineer/kenyan-celeb-faces`. It learns a "
                    "distribution — skin tones, lighting, camera habits — not a person.\n\n"
                    "- It will not reliably reproduce any specific individual, and it should not be used to try.\n"
                    "- Do not use it to make images of real people saying or doing things they did not.\n"
                    "- Outputs inherit the dataset's biases: mostly studio lighting, mostly young faces, mostly Nairobi.\n\n"
                    "If you deploy this, add a safety checker and a visible AI-generated label."
                )

    for button, name in zip(presets, PRESETS):
        button.click(lambda n=name: PRESETS[n], outputs=prompt)
    dice.click(lambda: __import__("random").randint(0, 2**31 - 1), outputs=seed)
    go.click(generate, inputs=[prompt, negative, steps, cfg, seed, count, size],
             outputs=gallery)

launch = {"share": True, "debug": False}
if STYLE_AT_LAUNCH:
    launch["css"] = CSS

print(f"gradio {gr.__version__}")
demo.queue().launch(**launch)
'''))

# ---------------------------------------------------------------- 13
cells.append(md(r'''
## 10 · When it goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `CUDA out of memory` at step 0 | batch, resolution, or a stale runtime | `--resolution=384`, restart runtime |
| `UnidentifiedImageError` | non-image files in the data folder | keep JSON one level up |
| Faces look waxy / over-saturated | too many steps | use `checkpoint-900` |
| Output ignores `knyface` | trigger missing from `--instance_prompt` | it must be in every caption |
| Every prompt looks identical | overfitting / memorisation | fewer steps, lower rank |
| Hands and ears are wrong | 384 px, small dataset | crop tighter, or accept it |
| `401` on dataset load | not logged in, or token lacks read scope | re-run the login cell |
| `xformers` import error | version mismatch with torch | drop the flag; SDPA is fine |
| Loss stuck near 1.0 | learning rate too low, or no gradient | check `--learning_rate=1e-4` |
| Gallery stays empty after Generate | an exception inside `generate()` | `app/ui.py` raises `gr.Error` with the message; a bare notebook cell prints it to the cell output |
| `TypeError: launch() got an unexpected keyword argument 'show_api'` | Gradio 6 dropped it | delete the argument; `theme`/`css` also moved to `launch()` |
| Training is silent for minutes | normal: it compiles, loads, and caches | wait; watch `nvidia-smi` |

## 11 · Ethics, before you ship

This model was trained on photographs of **real people** who did not choose to be in
a training set. That does not make the artefact illegal everywhere, but it does
impose obligations:

1. **Do not generate a specific person.** The model learns a distribution, not an
   identity — but a determined user can push it toward one. Do not help them.
2. **Label the output.** A visible "AI-generated" mark, or C2PA metadata, is the
   minimum. Kenya's *Computer Misuse and Cybercrimes Act* (2018) and similar laws
   elsewhere treat deceptive synthetic media seriously.
3. **Keep a safety checker in production.** This notebook disables it to keep the
   demo fast. That is a teaching decision, not a deployment decision.
4. **Write down what the data is.** "Public figures, public photos, no explicit
   consent" belongs in the model card, not in a footnote.
5. **Give the dataset back.** If you improve the data — better captions, a licence
   audit, consent records — publish that too.

## 12 · Where to go next

- **More data, better labels.** Caption each image (`"a woman in a red headwrap,
  studio light"`) and switch to a caption-conditioned fine-tune. This is the single
  biggest quality jump available.
- **Higher resolution.** SDXL + LoRA at 1024 px needs ~24 GB; rent an A10G for an
  hour rather than fighting a T4.
- **A real evaluation.** Generate 200 images, have humans rate realism, diversity
  and representation. "It looks good" is not a metric.
- **Ship it.** `modal deploy app/modal_app.py` gives you a URL that survives closing
  the laptop.

---

**Credits.** Dataset: `lyle-mlengineer/kenyan-celeb-faces`. Base model: Stable
Diffusion 1.5 (CreativeML OpenRAIL-M). Training script: Hugging Face `diffusers`
(Apache-2.0). Interface: Gradio. Deck and handbook in `docs/`.
'''))

nb = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"provenance": [], "gpuType": "T4", "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
print(f"wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB, {len(cells)} cells)")
