"""The Gradio front end.

One file, two callers: the Colab notebook imports it for an inline demo, and
`app/modal_app.py` serves the same Blocks object behind a public URL. Keeping
the UI in one place means the thing you test locally is the thing you ship.

    python app/ui.py                 # http://localhost:7860
    SHARE=1 python app/ui.py         # public *.gradio.live link
"""

from __future__ import annotations

import os
import random

BASE_MODEL = os.environ.get("BASE_MODEL", "stable-diffusion-v1-5/stable-diffusion-v1-5")

# Locally the adapter is a folder you just trained. On a Space there is no such
# folder, so fall back to the copy published on the Hub.
PUBLISHED_LORA = "lyle-mlengineer/kenyan-faces-sd15-lora"
LORA_PATH = os.environ.get(
    "LORA_PATH", PUBLISHED_LORA if os.environ.get("SPACE_ID") else "lora/knyface"
)

NEGATIVE = "cartoon, 3d render, plastic skin, blurry, deformed, watermark, text, extra fingers"

# Prompts that stay inside what the dataset can actually do. Every one of these
# is a variation on "a Kenyan person, photographed", not a request for a style.
PRESETS = {
    "Studio": "photo of knyface person, a Kenyan face, studio softbox, neutral background, 85mm",
    "Window light": "photo of knyface person, a Kenyan face, soft window light, shallow depth of field, 50mm",
    "Market, dusk": "photo of knyface person, a Kenyan face, outdoor market at dusk, warm practical lights, 35mm",
    "Editorial": "photo of knyface person, a Kenyan face, editorial portrait, muted earth tones, medium format",
    "Golden hour": "photo of knyface person, a Kenyan face, golden hour backlight, lens flare, 85mm",
    "Black and white": "photo of knyface person, a Kenyan face, black and white film portrait, grainy, high contrast",
}

CSS = """
:root { --bone:#F7F2E7; --paper:#FFFDF8; --ink:#151713; --muted:#6E7064;
        --terra:#C4512B; --line:#DED6C4; }
body, .gradio-container { background: var(--bone) !important; }
.gradio-container { max-width: 1180px !important; font-family: Inter, system-ui, sans-serif; }
#title h1 { font-family: Georgia, 'Times New Roman', serif; font-weight: 500;
            letter-spacing:-.02em; color: var(--ink); font-size: 2.1rem; margin: 0; }
#title p { color: var(--muted); margin: .3rem 0 0; font-size: .95rem; }
#go { background: var(--terra) !important; border: none !important; color: #fff !important;
      font-weight: 600 !important; }
#go:hover { filter: brightness(1.08); }
.panel { background: var(--paper); border: 1px solid var(--line); border-radius: 4px;
         padding: 14px 16px; }
footer { display: none !important; }
"""

# On a Hugging Face ZeroGPU Space the GPU is shared and time-sliced, and every
# function that touches it must ask for a slice. Everywhere else this is a
# no-op, so the same file runs on Colab, on a laptop, and on Modal.
try:
    import spaces

    GPU = spaces.GPU(duration=60)
except ImportError:

    def GPU(fn):
        return fn


_pipe = None


def theme():
    """The Soft theme, or None if the theme API has moved again."""
    import gradio as gr

    try:
        return gr.themes.Soft(
            primary_hue=gr.themes.colors.orange,
            neutral_hue=gr.themes.colors.stone,
            font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
        )
    except Exception:  # noqa: BLE001 - theme API moves between versions
        return None


def styles_at_launch() -> bool:
    """Gradio 6 moved `theme` and `css` from Blocks() to launch()."""
    import inspect

    import gradio as gr

    return "css" in inspect.signature(gr.Blocks.launch).parameters


def pipeline():
    """Load SD 1.5 + the LoRA exactly once per process."""
    global _pipe
    if _pipe is not None:
        return _pipe

    import torch
    from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    pipe = StableDiffusionPipeline.from_pretrained(
        BASE_MODEL, torch_dtype=dtype, safety_checker=None, requires_safety_checker=False
    ).to(device)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    pipe.set_progress_bar_config(disable=True)

    if LORA_PATH:
        try:
            pipe.load_lora_weights(LORA_PATH)
        except Exception as exc:  # noqa: BLE001 - a missing adapter should not kill the demo
            print(f"warning: could not load LoRA from {LORA_PATH}: {exc}")
            print("         running the base model instead")

    _pipe = pipe
    return pipe


@GPU
def generate(prompt: str, negative: str, steps: int, cfg: float, seed: int,
             count: int, size: int):
    import gradio as gr
    import torch

    prompt = (prompt or "").strip() or PRESETS["Window light"]
    try:
        pipe = pipeline()
        device = "cuda" if torch.cuda.is_available() else "cpu"

        images = []
        for i in range(int(count)):
            gen = torch.Generator(device).manual_seed(int(seed) + i)
            image = pipe(
                prompt=prompt,
                negative_prompt=negative,
                num_inference_steps=int(steps),
                guidance_scale=float(cfg),
                height=int(size),
                width=int(size),
                generator=gen,
            ).images[0]
            images.append((image, f"seed {int(seed) + i}"))
        return images
    except Exception as exc:  # noqa: BLE001 - an empty gallery with no message is worse
        # Silence is the worst failure mode for a demo: the gallery just stays
        # empty and nothing says why. Surface the real message as a toast and
        # keep it in the server log.
        print(f"generation failed: {type(exc).__name__}: {exc}", flush=True)
        raise gr.Error(f"generation failed: {type(exc).__name__}: {exc}") from exc


def build_demo():
    import gradio as gr

    # Gradio 6 ignores these on Blocks and wants them on launch(); Gradio 5 has
    # no way to pass them to launch(), so they stay here. One of the two.
    block_style = {} if styles_at_launch() else {"theme": theme(), "css": CSS}

    with gr.Blocks(title="Kenyan Faces — LoRA demo", **block_style) as demo:
        with gr.Row():
            with gr.Column(scale=5, elem_id="title"):
                gr.Markdown(
                    "# Kenyan faces, by a model you trained\n"
                    "Stable Diffusion 1.5 + a rank-16 LoRA trained on "
                    "**1,113** images of Kenyan faces. The trigger token is `knyface`."
                )

        with gr.Row():
            with gr.Column(scale=5, elem_classes="panel"):
                prompt = gr.Textbox(
                    label="Prompt",
                    value=PRESETS["Window light"],
                    lines=3,
                    info="Keep `knyface` early. Describe the photograph, not the vibe.",
                )
                with gr.Row():
                    preset_buttons = [
                        gr.Button(name, size="sm", variant="secondary") for name in PRESETS
                    ]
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
                gallery = gr.Gallery(
                    label=None, columns=2, height=520, object_fit="cover", show_label=False
                )
                with gr.Accordion("What this model is — and is not", open=False):
                    gr.Markdown(
                        "Trained on **publicly posted photographs of Kenyan public figures** "
                        "collected into `lyle-mlengineer/kenyan-celeb-faces`. It learns a "
                        "distribution — skin tones, lighting, camera habits — not a person.\n\n"
                        "- It will not reliably reproduce any specific individual, and it "
                        "should not be used to try.\n"
                        "- Do not use it to make images of real people saying or doing things "
                        "they did not.\n"
                        "- Outputs inherit the biases of the dataset: mostly studio lighting, "
                        "mostly young faces, mostly Nairobi.\n\n"
                        "If you deploy this, add a safety checker and a visible AI-generated "
                        "label. Neither is optional once other people can press the button."
                    )

        for button, name in zip(preset_buttons, PRESETS):
            button.click(lambda n=name: PRESETS[n], outputs=prompt)
        dice.click(lambda: random.randint(0, 2**31 - 1), outputs=seed)
        go.click(generate, inputs=[prompt, negative, steps, cfg, seed, count, size],
                 outputs=gallery)
    return demo


def main() -> None:
    import gradio as gr

    demo = build_demo()
    options = dict(
        server_name=os.environ.get("HOST", "127.0.0.1"),
        server_port=int(os.environ.get("PORT", "7860")),
        share=os.environ.get("SHARE", "0") == "1",
    )
    if styles_at_launch():  # Gradio 6: styles moved here, and show_api is gone
        options.update(theme=theme(), css=CSS)

    print(f"gradio {gr.__version__} · LoRA {LORA_PATH}", flush=True)
    demo.queue(max_size=8).launch(**options)


if __name__ == "__main__":
    main()
