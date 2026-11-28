"""Hand-built SVG diagrams. No chart library, no external assets except the dataset samples."""
from __future__ import annotations

import math

INK = "#151713"
SOFT = "#3B3E36"
MUTED = "#7C7C6E"
LINE = "#D8D1C0"
BONE = "#F7F2E7"
PAPER = "#FFFDF8"
TERRA = "#C4512B"
OCHRE = "#D99A2B"
JADE = "#1F6B58"
CLAY = "#8C3B2E"
SAND = "#EFE7D7"
BLUE = "#3D5A73"


def esc(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def svg(w: int, h: int, body: str, extra: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="100%" height="100%" role="img">{extra}{body}</svg>'
    )


def txt(
    x, y, s, size=13, fill=INK, weight=500, anchor="start",
    family="Inter, sans-serif", ls=0, opacity=1, style="normal",
):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
        f'letter-spacing="{ls}" opacity="{opacity}" font-style="{style}">{esc(s)}</text>'
    )


def rect(x, y, w, h, fill="none", stroke="none", rx=0, sw=1, dash=None, opacity=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"{d}/>'
    )


def line(x1, y1, x2, y2, stroke=LINE, sw=1, dash=None, opacity=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
        f'stroke-width="{sw}" opacity="{opacity}"{d}/>'
    )


def arrow(x1, y1, x2, y2, color=MUTED, sw=1.4, head=7, dash=None):
    ang = math.atan2(y2 - y1, x2 - x1)
    bx = x2 - head * 0.85 * math.cos(ang)
    by = y2 - head * 0.85 * math.sin(ang)
    p1 = (x2, y2)
    p2 = (bx - head * 0.45 * math.sin(ang), by + head * 0.45 * math.cos(ang))
    p3 = (bx + head * 0.45 * math.sin(ang), by - head * 0.45 * math.cos(ang))
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in (p1, p2, p3))
    return (
        line(x1, y1, bx, by, color, sw, dash)
        + f'<polygon points="{pts}" fill="{color}"/>'
    )


def chip(x, y, w, h, label, fill=PAPER, stroke=LINE, tcol=INK, size=12, rx=5, weight=500, mono=False):
    fam = "JetBrains Mono, monospace" if mono else "Inter, sans-serif"
    return (
        rect(x, y, w, h, fill, stroke, rx, 1)
        + txt(x + w / 2, y + h / 2 + size * 0.35, label, size, tcol, weight, "middle", fam)
    )


def tag(x, y, label, color=TERRA, size=9.5):
    return txt(x, y, label.upper(), size, color, 600, "start", "JetBrains Mono, monospace", 1.4)


def dot(x, y, r=4, fill=TERRA):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


# --------------------------------------------------------------------------
# 01 — AI / ML / DL
# --------------------------------------------------------------------------
def venn() -> str:
    b = []
    b.append(rect(20, 24, 600, 348, "none", LINE, 22, 1.2, "5 6"))
    b.append(txt(44, 56, "ARTIFICIAL INTELLIGENCE", 10, MUTED, 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(txt(44, 76, "any system that does something smart", 11.5, MUTED))

    b.append(rect(92, 96, 456, 252, "none", LINE, 18, 1.2))
    b.append(txt(114, 126, "MACHINE LEARNING", 10, MUTED, 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(txt(114, 145, "learns a function from examples", 11.5, MUTED))

    b.append(rect(164, 166, 312, 158, "none", LINE, 14, 1.2))
    b.append(txt(184, 194, "DEEP LEARNING", 10, MUTED, 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(txt(184, 212, "many-layer neural networks", 11.5, MUTED))

    b.append(rect(232, 234, 176, 66, TERRA, TERRA, 10, 1))
    b.append(txt(320, 262, "Generative AI", 20, PAPER, 500, "middle", "Fraunces, serif"))
    b.append(txt(320, 283, "creates new samples", 11, PAPER, 400, "middle", opacity=0.85))
    return svg(640, 400, "".join(b))


# --------------------------------------------------------------------------
# 02 — the training loop
# --------------------------------------------------------------------------
def loop() -> str:
    b = []
    cards = [
        (220, 22, 200, 62, "1 · Data", "1,113 faces + captions"),
        (438, 146, 180, 62, "2 · Model", "predict the noise"),
        (220, 292, 200, 62, "3 · Loss", "how wrong were we?"),
        (22, 146, 180, 62, "4 · Update", "nudge every weight"),
    ]
    for x, y, w, h, t, s in cards:
        b.append(rect(x, y, w, h, PAPER, LINE, 8, 1.2))
        b.append(txt(x + 16, y + 26, t, 13, INK, 600))
        b.append(txt(x + 16, y + 45, s, 10.5, MUTED))
    b.append(arrow(420, 52, 500, 142, MUTED))
    b.append(arrow(500, 212, 424, 300, MUTED))
    b.append(arrow(220, 322, 142, 214, MUTED))
    b.append(arrow(142, 146, 216, 60, MUTED))
    b.append(txt(320, 190, "θ  ←  θ − η ∇L(θ)", 21, INK, 500, "middle", "Fraunces, serif"))
    b.append(txt(320, 214, "repeat until the loss stops falling", 10.5, MUTED, 400, "middle", "JetBrains Mono, monospace"))
    return svg(640, 380, "".join(b))


# --------------------------------------------------------------------------
# 03 — neuron
# --------------------------------------------------------------------------
def neuron() -> str:
    b = []
    ys = [64, 146, 228]
    for i, y in enumerate(ys):
        b.append(f'<circle cx="66" cy="{y}" r="17" fill="{PAPER}" stroke="{LINE}" stroke-width="1.3"/>')
        b.append(txt(66, y + 5, f"x{i+1}", 12, INK, 600, "middle", "JetBrains Mono, monospace"))
        b.append(arrow(84, y, 296, 146, LINE, 1.2, 6))
        b.append(txt(170, y - 6 if i != 1 else y - 8, f"w{i+1}", 10, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(f'<circle cx="330" cy="146" r="32" fill="{SAND}" stroke="{LINE}" stroke-width="1.2"/>')
    b.append(txt(330, 151, "Σ", 21, INK, 400, "middle", "Fraunces, serif"))
    b.append(arrow(330, 260, 330, 180, LINE, 1.2, 6))
    b.append(txt(344, 246, "b", 11, TERRA, 600, "start", "JetBrains Mono, monospace"))
    b.append(arrow(362, 146, 424, 146, MUTED, 1.4))
    b.append(rect(424, 116, 92, 60, PAPER, LINE, 8, 1.2))
    b.append(txt(470, 152, "σ( · )", 18, INK, 500, "middle", "Fraunces, serif"))
    b.append(arrow(516, 146, 574, 146, MUTED, 1.4))
    b.append(f'<circle cx="596" cy="146" r="17" fill="{TERRA}"/>')
    b.append(txt(596, 151, "ŷ", 12, PAPER, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(40, 300, "z = σ( w₁x₁ + w₂x₂ + w₃x₃ + b )", 15, INK, 400, "start", "JetBrains Mono, monospace"))
    b.append(txt(40, 326, "weights = learned importance   ·   bias = threshold   ·   σ = nonlinearity", 10.5, MUTED))
    return svg(640, 340, "".join(b))


# --------------------------------------------------------------------------
# 04 — image as a tensor
# --------------------------------------------------------------------------
def tensor() -> str:
    b = []
    b.append(f'<defs><clipPath id="faceclip"><rect x="30" y="30" width="240" height="240" rx="6"/></clipPath></defs>')
    b.append(f'<image href="../assets/dataset/sample-03.jpg" x="30" y="30" width="240" height="240" preserveAspectRatio="xMidYMid slice" clip-path="url(#faceclip)" style="image-rendering:pixelated"/>')
    for i in range(9):
        b.append(line(30 + i * 30, 30, 30 + i * 30, 270, "#ffffff", 0.7, opacity=0.35))
        b.append(line(30, 30 + i * 30, 270, 30 + i * 30, "#ffffff", 0.7, opacity=0.35))
    b.append(rect(150, 150, 30, 30, "none", "#ffffff", 1.6))
    b.append(txt(30, 300, "one 8 × 8 crop", 10.5, MUTED, 500, family="JetBrains Mono, monospace", ls=0.8))
    b.append(txt(30, 318, "R 214 · G 168 · B 132", 12, TERRA, 600, family="JetBrains Mono, monospace"))

    # channel planes
    ox, oy, s = 360, 62, 118
    for i, (lab, col) in enumerate([("R", "#C4512B"), ("G", "#1F6B58"), ("B", "#3D5A73")]):
        x = ox + i * 34
        y = oy + i * 34
        b.append(rect(x, y, s, s, col, col, 4, 1, opacity=0.10))
        b.append(rect(x, y, s, s, "none", col, 4, 1.2))
        for k in range(1, 4):
            b.append(line(x + k * s / 4, y, x + k * s / 4, y + s, col, 0.6, opacity=0.35))
            b.append(line(x, y + k * s / 4, x + s, y + k * s / 4, col, 0.6, opacity=0.35))
        b.append(txt(x + 8, y + 18, lab, 10, col, 700, family="JetBrains Mono, monospace"))
    b.append(txt(360, 290, "three channels, three matrices", 10.5, MUTED))
    b.append(txt(360, 322, "224 × 224 × 3 = 150,528", 14, INK, 500, family="JetBrains Mono, monospace"))
    b.append(txt(360, 340, "numbers in [0, 1] after scaling", 10.5, MUTED))
    return svg(640, 360, "".join(b))


# --------------------------------------------------------------------------
# 05 — convolution
# --------------------------------------------------------------------------
def conv() -> str:
    b = []
    vals = [
        [0.1, 0.2, 0.3, 0.2, 0.1, 0.0],
        [0.2, 0.6, 0.8, 0.7, 0.3, 0.1],
        [0.1, 0.7, 0.9, 0.8, 0.4, 0.1],
        [0.0, 0.4, 0.8, 0.9, 0.5, 0.2],
        [0.0, 0.2, 0.4, 0.6, 0.4, 0.1],
        [0.0, 0.1, 0.2, 0.3, 0.2, 0.1],
    ]
    x0, y0, c = 30, 40, 30
    for r in range(6):
        for col in range(6):
            v = vals[r][col]
            fill = f"rgba(196,81,43,{0.06 + v * 0.55})"
            b.append(rect(x0 + col * c, y0 + r * c, c, c, fill, "#ffffff", 0, 0.8))
    b.append(rect(x0 + c, y0 + c, 3 * c, 3 * c, "none", TERRA, 2.4))
    b.append(txt(x0, y0 + 6 * c + 20, "input 6 × 6", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))

    kx, ky = 262, 62
    kernel = [[0, -1, 0], [-1, 5, -1], [0, -1, 0]]
    for r in range(3):
        for col in range(3):
            b.append(rect(kx + col * 30, ky + r * 30, 30, 30, PAPER, LINE, 0, 0.9))
            b.append(txt(kx + col * 30 + 15, ky + r * 30 + 19, kernel[r][col], 11, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(kx, ky + 122, "3 × 3 kernel", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(txt(kx, ky + 140, "9 shared weights", 10.5, MUTED))

    ox, oy = 430, 52
    for r in range(4):
        for col in range(4):
            b.append(rect(ox + col * 30, oy + r * 30, 30, 30, "rgba(31,107,88,.10)", "#ffffff", 0, 0.8))
    b.append(rect(ox, oy, 4 * 30, 4 * 30, "none", JADE, 1.6))
    b.append(txt(ox, oy + 140, "feature map 4 × 4", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(arrow(kx + 96, 107, ox - 12, 107, MUTED, 1.4))
    b.append(arrow(x0 + 190, 107, kx - 12, 107, MUTED, 1.4))
    b.append(txt(30, 250, "(W − K + 2P) / S + 1  =  (6 − 3 + 0) / 1 + 1  =  4", 13, INK, 500, family="JetBrains Mono, monospace"))
    b.append(txt(30, 274, "the same 9 weights slide across every position — that is weight sharing", 10.5, MUTED))
    return svg(640, 290, "".join(b))


# --------------------------------------------------------------------------
# 06 — CNN hierarchy
# --------------------------------------------------------------------------
def cnn() -> str:
    b = []
    labels = ["edges & colour", "textures", "parts", "faces"]
    for i, (x, lab) in enumerate(zip([24, 176, 328, 480], labels)):
        b.append(rect(x, 34, 136, 136, PAPER, LINE, 6, 1.2))
        b.append(txt(x, 194, lab, 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
        b.append(txt(x, 210, f"layer {['1','2–3','4–5','6+'][i]}", 9.5, LINE, 500, family="JetBrains Mono, monospace"))
    # edges
    for ang, col in [(20, TERRA), (75, JADE), (130, OCHRE), (-35, BLUE)]:
        a = math.radians(ang)
        cx, cy = 92, 102
        b.append(line(cx - 48 * math.cos(a), cy - 48 * math.sin(a), cx + 48 * math.cos(a), cy + 48 * math.sin(a), col, 2))
    # textures
    import random
    random.seed(7)
    for _ in range(70):
        x = 176 + 12 + random.random() * 112
        y = 34 + 12 + random.random() * 112
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{random.choice([0.8,1.2,1.8])}" fill="{random.choice([TERRA,JADE,OCHRE,BLUE])}" opacity=".55"/>')
    # parts
    b.append(f'<ellipse cx="370" cy="84" rx="15" ry="8" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<ellipse cx="422" cy="84" rx="15" ry="8" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<circle cx="370" cy="84" r="4" fill="{INK}"/>')
    b.append(f'<circle cx="422" cy="84" r="4" fill="{INK}"/>')
    b.append(f'<path d="M396 96 L390 126 Q396 132 402 126" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    b.append(f'<path d="M372 148 Q396 156 420 148" fill="none" stroke="{TERRA}" stroke-width="1.6"/>')
    # face
    b.append(f'<ellipse cx="548" cy="102" rx="48" ry="58" fill="{SAND}" stroke="{LINE}" stroke-width="1.2"/>')
    b.append(f'<ellipse cx="530" cy="92" rx="7" ry="4" fill="{INK}"/>')
    b.append(f'<ellipse cx="566" cy="92" rx="7" ry="4" fill="{INK}"/>')
    b.append(f'<path d="M548 100 L544 120 Q548 123 552 120" fill="none" stroke="{SOFT}" stroke-width="1.3"/>')
    b.append(f'<path d="M534 132 Q548 140 562 132" fill="none" stroke="{TERRA}" stroke-width="1.5"/>')
    for i in range(3):
        b.append(arrow(162 + i * 152, 102, 172 + i * 152, 102, MUTED, 1.2, 6))
    b.append(txt(24, 250, "receptive field grows with depth  →  pixels become parts become identities", 10.5, MUTED))
    return svg(640, 270, "".join(b))


# --------------------------------------------------------------------------
# 07 — ViT
# --------------------------------------------------------------------------
def vit() -> str:
    b = []
    b.append(f'<defs><clipPath id="vitclip"><rect x="24" y="46" width="128" height="128" rx="4"/></clipPath></defs>')
    b.append(f'<image href="../assets/dataset/sample-06.jpg" x="24" y="46" width="128" height="128" preserveAspectRatio="xMidYMid slice" clip-path="url(#vitclip)"/>')
    for i in range(1, 4):
        b.append(line(24 + i * 32, 46, 24 + i * 32, 174, "#ffffff", 1, opacity=0.75))
        b.append(line(24, 46 + i * 32, 152, 46 + i * 32, "#ffffff", 1, opacity=0.75))
    b.append(rect(24, 46, 128, 128, "none", LINE, 4, 1))
    b.append(txt(24, 196, "16 × 16 patches", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(arrow(158, 110, 196, 110, MUTED, 1.3))

    for i in range(16):
        x = 204 + (i % 8) * 22
        y = 82 + (i // 8) * 30
        b.append(rect(x, y, 18, 18, TERRA, "none", 2, 1, opacity=0.15 + 0.04 * i))
        b.append(rect(x, y, 18, 18, "none", TERRA, 2, 0.8, opacity=0.5))
    b.append(txt(204, 196, "flatten → linear projection", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(arrow(388, 110, 424, 110, MUTED, 1.3))

    for i in range(3):
        b.append(rect(430 + i * 4, 58 + i * 14, 120, 62, PAPER, LINE, 6, 1.1))
        b.append(txt(490 + i * 4, 84 + i * 14, "Transformer block", 10.5, INK, 600, "middle"))
        b.append(txt(490 + i * 4, 100 + i * 14, "self-attention + MLP", 8.5, MUTED, 400, "middle"))
    b.append(txt(430, 196, "× L layers", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(arrow(558, 110, 586, 110, MUTED, 1.3))
    b.append(chip(586, 92, 44, 34, "cls", SAND, LINE, INK, 10, 4, mono=True))
    b.append(txt(24, 236, "every patch can attend to every other patch — global context from layer one", 10.5, MUTED))
    return svg(640, 250, "".join(b))


# --------------------------------------------------------------------------
# 08 — next token
# --------------------------------------------------------------------------
def nexttoken() -> str:
    b = []
    words = ["The", "capital", "of", "Kenya", "is"]
    x = 30
    for w in words:
        tw = 15 + len(w) * 8.2
        b.append(chip(x, 26, tw, 34, w, PAPER, LINE, INK, 12, 5, mono=True))
        x += tw + 7
    b.append(chip(x, 26, 62, 34, "?", "rgba(196,81,43,.10)", TERRA, TERRA, 14, 5, mono=True))
    b.append(txt(30, 92, "probability over the vocabulary", 10, MUTED, 500, family="JetBrains Mono, monospace", ls=1))
    rows = [("Nairobi", 0.92, TERRA), ("Mombasa", 0.031, LINE), ("Kisumu", 0.018, LINE), ("Nakuru", 0.009, LINE), ("the", 0.004, LINE)]
    y = 112
    for i, (w, p, col) in enumerate(rows):
        b.append(txt(30, y + 13, w, 11, INK if i == 0 else MUTED, 500, family="JetBrains Mono, monospace"))
        wbar = max(3, p * 400)
        b.append(rect(130, y, wbar, 18, col if i == 0 else "#E4DDCC", "none", 2, 1))
        b.append(txt(542, y + 13, f"{p:.3f}", 10.5, INK if i == 0 else MUTED, 500, family="JetBrains Mono, monospace"))
        y += 30
    b.append(txt(30, 292, "training signal = cross-entropy between this distribution and the true next token", 10.5, MUTED))
    return svg(640, 310, "".join(b))


# --------------------------------------------------------------------------
# 09 — tokenization
# --------------------------------------------------------------------------
def bpe() -> str:
    b = []
    b.append(chip(30, 24, 210, 40, "unbelievable", PAPER, LINE, INK, 15, 6, mono=True))
    b.append(txt(30, 84, "1 word · 12 characters", 10, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(arrow(135, 68, 135, 96, MUTED, 1.3))
    parts = [("un", 40), ("believ", 100), ("able", 220)]
    for lab, x in parts:
        b.append(chip(x, 104, 74 if lab != "believ" else 110, 40, lab, "rgba(196,81,43,.09)", TERRA, TERRA, 15, 6, mono=True))
    b.append(txt(30, 166, "3 tokens", 10, TERRA, 600, family="JetBrains Mono, monospace"))
    b.append(txt(30, 200, "Byte-pair encoding starts with bytes and repeatedly merges the most frequent pair.", 11, SOFT))
    b.append(txt(30, 220, "Frequent words become one token; rare words become several.", 11, SOFT))
    b.append(rect(30, 244, 580, 1, LINE))
    stats = [("GPT-2", "50,257"), ("BERT", "30,522"), ("LLaMA 3", "128,256")]
    for i, (m, v) in enumerate(stats):
        x = 30 + i * 200
        b.append(txt(x, 274, m, 9.5, MUTED, 600, family="JetBrains Mono, monospace", ls=1))
        b.append(txt(x, 300, v, 20, INK, 400, family="Fraunces, serif"))
        b.append(txt(x + 82, 300, "tokens", 9.5, MUTED))
    return svg(640, 320, "".join(b))


# --------------------------------------------------------------------------
# 10 — embeddings
# --------------------------------------------------------------------------
def embedding() -> str:
    b = []
    ox, oy = 70, 310
    b.append(line(ox, 30, ox, oy, LINE, 1))
    b.append(line(ox, oy, 600, oy, LINE, 1))
    b.append(txt(60, 44, "dim 2", 9, MUTED, 500, "end", "JetBrains Mono, monospace"))
    b.append(txt(600, 330, "dim 1", 9, MUTED, 500, "end", "JetBrains Mono, monospace"))

    pts = {
        "man": (150, 250), "woman": (230, 210), "king": (180, 140), "queen": (262, 100),
        "Nairobi": (400, 250), "Kenya": (452, 196), "Mombasa": (356, 280),
        "face": (500, 128), "portrait": (545, 96),
    }
    # parallelogram
    b.append(line(*pts["man"], *pts["king"], OCHRE, 1.1, "4 4"))
    b.append(line(*pts["woman"], *pts["queen"], OCHRE, 1.1, "4 4"))
    b.append(arrow(ox, oy, *pts["king"], TERRA, 1.1))
    b.append(arrow(ox, oy, *pts["queen"], TERRA, 1.1))
    for w, (x, y) in pts.items():
        col = TERRA if w in ("king", "queen") else (JADE if w in ("Nairobi", "Kenya", "Mombasa") else INK)
        b.append(dot(x, y, 4.2, col))
        b.append(txt(x + 9, y + 4, w, 11, col, 500))
    b.append(txt(70, 352, "2-D sketch of a 768-D space — distance encodes similarity, direction encodes relationships", 10.5, MUTED))
    return svg(640, 370, "".join(b))


# --------------------------------------------------------------------------
# 11 — attention
# --------------------------------------------------------------------------
def attention() -> str:
    b = []
    b.append(txt(350, 30, "Attention(Q, K, V) = softmax( QKᵀ / √dₖ ) V", 15, INK, 500, "middle", "JetBrains Mono, monospace"))
    cards = [
        ("Q", "what I am looking for", TERRA),
        ("K", "what I advertise", JADE),
        ("V", "what I pass along", OCHRE),
    ]
    for i, (letter, desc, col) in enumerate(cards):
        y = 82 + i * 82
        b.append(rect(20, y, 168, 60, PAPER, LINE, 6, 1.1))
        b.append(txt(46, y + 40, letter, 26, col, 500, "middle", "Fraunces, serif"))
        b.append(txt(72, y + 28, desc, 10, INK, 500))
        b.append(txt(72, y + 44, "a learned projection", 8.5, MUTED, 400))
    labels = ["The", "animal", "didn't", "cross", "street", "it"]
    vals = [
        [0.10, 0.05, 0.10, 0.05, 0.10, 0.05],
        [0.05, 0.40, 0.03, 0.05, 0.02, 0.10],
        [0.10, 0.05, 0.30, 0.10, 0.05, 0.03],
        [0.03, 0.10, 0.08, 0.35, 0.05, 0.04],
        [0.02, 0.04, 0.03, 0.06, 0.45, 0.05],
        [0.02, 0.62, 0.02, 0.02, 0.08, 0.12],
    ]
    x0, y0, c = 300, 66, 46
    for r in range(6):
        b.append(txt(x0 - 10, y0 + r * c + 28, labels[r], 10, INK if r == 5 else MUTED, 500, "end", "JetBrains Mono, monospace"))
        for col in range(6):
            v = vals[r][col]
            fill = f"rgba(196,81,43,{0.05 + v * 1.35})"
            b.append(rect(x0 + col * c, y0 + r * c, c - 2, c - 2, fill, "none", 2, 1))
            if v >= 0.3:
                b.append(txt(x0 + col * c + 22, y0 + r * c + 28, f"{v:.2f}", 9.5, PAPER, 600, "middle", "JetBrains Mono, monospace"))
    for col in range(6):
        b.append(txt(x0 + col * c + 22, y0 + 6 * c + 18, labels[col], 9, MUTED, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(x0 + 3 * c, y0 + 6 * c + 40, "keys", 8.5, MUTED, 500, "middle", family="JetBrains Mono, monospace", ls=1))
    b.append(txt(x0 - 10, y0 + 6 * c + 40, "queries", 8.5, MUTED, 500, "end", family="JetBrains Mono, monospace", ls=1))
    b.append(rect(x0, y0 + 5 * c, 6 * c - 2, c - 2, "none", TERRA, 2, 1.8))
    b.append(txt(20, 414, "“it” puts 0.62 of its attention on “animal”. Every row is normalised to 100%.", 10, MUTED))
    return svg(700, 430, "".join(b))


# --------------------------------------------------------------------------
# 12 — transformer block
# --------------------------------------------------------------------------
def block() -> str:
    b = []
    x, w = 170, 270
    rows = [
        ("x  (token + position)", 18, 34, "none", MUTED, 10.5),
        ("LayerNorm", 64, 34, SAND, INK, 12),
        ("Multi-head self-attention", 110, 44, TERRA, PAPER, 12),
        ("Add  (residual)", 166, 30, "none", MUTED, 10.5),
        ("LayerNorm", 208, 34, SAND, INK, 12),
        ("MLP  ·  4× expansion", 254, 44, JADE, PAPER, 12),
        ("Add  (residual)", 310, 30, "none", MUTED, 10.5),
        ("→ next block", 352, 30, "none", MUTED, 10.5),
    ]
    for label, y, h, fill, col, size in rows:
        if fill == "none":
            b.append(txt(x + w / 2, y + h / 2 + 4, label, size, col, 500, "middle", "JetBrains Mono, monospace" if size < 11 else "Inter, sans-serif"))
        else:
            b.append(rect(x, y, w, h, fill, "none", 5, 1))
            b.append(txt(x + w / 2, y + h / 2 + 4, label, size, col, 600 if fill != SAND else 500, "middle"))
    b.append(arrow(x + w / 2, 52, x + w / 2, 62, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 98, x + w / 2, 108, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 154, x + w / 2, 164, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 196, x + w / 2, 206, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 242, x + w / 2, 252, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 298, x + w / 2, 308, MUTED, 1.2, 6))
    b.append(arrow(x + w / 2, 340, x + w / 2, 350, MUTED, 1.2, 6))
    # residual bypass
    b.append(f'<path d="M{x+w} 81 H{x+w+44} V181 H{x+w}" fill="none" stroke="{OCHRE}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    b.append(f'<path d="M{x+w} 225 H{x+w+44} V325 H{x+w}" fill="none" stroke="{OCHRE}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    b.append(txt(x + w + 50, 206, "residual", 9.5, OCHRE, 600, family="JetBrains Mono, monospace"))
    b.append(txt(x + w + 50, 220, "gradient highway", 9, MUTED))
    b.append(txt(30, 130, "× 12–96", 22, INK, 400, "middle", "Fraunces, serif"))
    b.append(txt(30, 148, "blocks", 9.5, MUTED, 500, "middle", "JetBrains Mono, monospace"))
    return svg(640, 400, "".join(b))


# --------------------------------------------------------------------------
# 13 — sampling
# --------------------------------------------------------------------------
def sampling() -> str:
    b = []
    data = [
        ("T = 0.2", [0.94, 0.03, 0.015, 0.008, 0.004, 0.003], "near-greedy"),
        ("T = 1.0", [0.42, 0.22, 0.15, 0.10, 0.07, 0.04], "balanced"),
        ("T = 2.0", [0.24, 0.20, 0.17, 0.15, 0.13, 0.11], "chaotic"),
    ]
    for i, (lab, probs, sub) in enumerate(data):
        x0 = 24 + i * 206
        b.append(txt(x0, 24, lab, 12, INK, 600, family="JetBrains Mono, monospace"))
        b.append(txt(x0, 40, sub, 9.5, MUTED, 400, family="JetBrains Mono, monospace"))
        for j, p in enumerate(probs):
            h = p * 190
            b.append(rect(x0 + j * 26, 240 - h, 20, h, TERRA if j == 0 else "#DCD3C0", "none", 2, 1))
        b.append(line(x0, 240, x0 + 6 * 26, 240, LINE, 1))
    b.append(txt(24, 286, "logits → divide by T → softmax → truncate (top-k / top-p) → sample", 10.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(txt(24, 310, "T↓ makes the rich richer. T↑ gives the long tail a voice. Top-p 0.9 keeps the smallest set with 90% mass.", 10, MUTED))
    return svg(640, 330, "".join(b))


# --------------------------------------------------------------------------
# 14 — LoRA
# --------------------------------------------------------------------------
def lora() -> str:
    b = []
    b.append(rect(24, 54, 150, 150, "rgba(61,90,115,.10)", BLUE, 6, 1.2))
    b.append(txt(99, 120, "W", 34, BLUE, 400, "middle", "Fraunces, serif"))
    b.append(txt(99, 146, "d × k", 11, BLUE, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(99, 178, "frozen ❄", 10, MUTED, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(99, 224, "4 GB", 10, MUTED, 500, "middle", "JetBrains Mono, monospace"))

    b.append(txt(196, 136, "+", 26, MUTED, 400, "middle", "Fraunces, serif"))

    b.append(rect(222, 62, 70, 64, "rgba(196,81,43,.12)", TERRA, 5, 1.2))
    b.append(txt(257, 90, "A", 20, TERRA, 500, "middle", "Fraunces, serif"))
    b.append(txt(257, 108, "r × k", 9, TERRA, 500, "middle", "JetBrains Mono, monospace"))
    b.append(rect(222, 140, 70, 64, "rgba(196,81,43,.12)", TERRA, 5, 1.2))
    b.append(txt(257, 168, "B", 20, TERRA, 500, "middle", "Fraunces, serif"))
    b.append(txt(257, 186, "d × r", 9, TERRA, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(257, 224, "~18 MB", 10, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(307, 136, "×", 18, MUTED, 400, "middle", "Fraunces, serif"))

    b.append(txt(360, 136, "=", 26, MUTED, 400, "middle", "Fraunces, serif"))
    b.append(rect(394, 54, 150, 150, "rgba(31,107,88,.10)", JADE, 6, 1.2))
    b.append(txt(469, 120, "W′", 34, JADE, 400, "middle", "Fraunces, serif"))
    b.append(txt(469, 146, "d × k", 11, JADE, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(469, 178, "trainable", 10, JADE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(469, 224, "base + 18 MB", 10, MUTED, 500, "middle", "JetBrains Mono, monospace"))

    b.append(txt(24, 270, "W′ = W + (α / r) · B A", 17, INK, 500, "start", "JetBrains Mono, monospace"))
    b.append(txt(24, 296, "B starts at zero, so training begins exactly at the base model.", 10.5, MUTED))
    b.append(txt(24, 316, "Only A and B receive gradients. Swap the adapter, keep the base.", 10.5, MUTED))
    b.append(txt(400, 296, "r = 16", 11, TERRA, 600, family="JetBrains Mono, monospace"))
    b.append(txt(400, 316, "α = 16", 11, TERRA, 600, family="JetBrains Mono, monospace"))
    return svg(640, 340, "".join(b))


# --------------------------------------------------------------------------
# 15/16 — forward diffusion + schedule
# --------------------------------------------------------------------------
def _noise_filter(fid="nf", freq=0.85, octaves=3):
    return (
        f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octaves}" seed="11" stitchTiles="stitch"/>'
        f'<feColorMatrix type="saturate" values="0"/></filter>'
    )


def forward() -> str:
    b = []
    steps = [(0, 0.0, "t = 0"), (1, 0.28, "t = 250"), (2, 0.52, "t = 500"), (3, 0.76, "t = 750"), (4, 1.0, "t = 1000")]
    for i, (idx, amt, lab) in enumerate(steps):
        x = 24 + i * 122
        b.append(f'<defs><clipPath id="fw{i}"><rect x="{x}" y="40" width="100" height="100" rx="4"/></clipPath></defs>')
        if amt < 1:
            b.append(f'<image href="../assets/dataset/sample-10.jpg" x="{x}" y="40" width="100" height="100" preserveAspectRatio="xMidYMid slice" clip-path="url(#fw{i})"/>')
        b.append(f'<rect x="{x}" y="40" width="100" height="100" rx="4" filter="url(#nf)" opacity="{min(1, amt * 1.05)}" clip-path="url(#fw{i})"/>')
        b.append(rect(x, 40, 100, 100, "none", LINE, 4, 1))
        b.append(txt(x + 50, 160, lab, 10, MUTED, 500, "middle", "JetBrains Mono, monospace"))
        if i < 4:
            b.append(arrow(x + 104, 90, x + 116, 90, MUTED, 1.2, 5))
    b.append(txt(24, 196, "x_t = √ᾱ_t · x₀ + √(1 − ᾱ_t) · ε", 14, INK, 500, "start", "JetBrains Mono, monospace"))
    b.append(txt(24, 218, "No network, no learning. Just a fixed recipe that turns a face into Gaussian noise.", 10.5, MUTED))
    return svg(640, 240, "".join(b), f"<defs>{_noise_filter()}</defs>")


def schedule() -> str:
    b = []
    ox, oy, w, h = 56, 40, 540, 200
    b.append(line(ox, oy, ox, oy + h, LINE, 1))
    b.append(line(ox, oy + h, ox + w, oy + h, LINE, 1))
    for i, t in enumerate([0, 0.25, 0.5, 0.75, 1.0]):
        x = ox + t * w
        b.append(line(x, oy + h, x, oy + h + 5, LINE, 1))
        b.append(txt(x, oy + h + 20, f"{int(t*1000)}", 9, MUTED, 400, "middle", "JetBrains Mono, monospace"))
    for i, v in enumerate([0, 0.5, 1.0]):
        y = oy + h - v * h
        b.append(line(ox - 5, y, ox, y, LINE, 1))
        b.append(txt(ox - 10, y + 3, f"{v:.1f}", 9, MUTED, 400, "end", "JetBrains Mono, monospace"))
    pts = []
    for i in range(101):
        t = i / 100
        a = math.cos((t + 0.008) / 1.008 * math.pi / 2) ** 2
        pts.append(f"{ox + t*w:.1f},{oy + h - a*h:.1f}")
    b.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{TERRA}" stroke-width="2.2"/>')
    b.append(rect(ox, oy, w * 0.28, h, "rgba(31,107,88,.06)", "none", 0, 1))
    b.append(rect(ox + w * 0.72, oy, w * 0.28, h, "rgba(196,81,43,.06)", "none", 0, 1))
    b.append(txt(ox + 12, oy + 20, "mostly signal", 9.5, JADE, 600, family="JetBrains Mono, monospace"))
    b.append(txt(ox + w - 12, oy + 20, "mostly noise", 9.5, TERRA, 600, "end", "JetBrains Mono, monospace"))
    b.append(txt(ox, oy + h + 42, "ᾱ_t  (cosine schedule, schematic)", 10, MUTED, 500, family="JetBrains Mono, monospace"))
    return svg(640, 300, "".join(b))


# --------------------------------------------------------------------------
# 17 — reverse diffusion
# --------------------------------------------------------------------------
def reverse() -> str:
    b = []
    # top row: noise -> unet -> image
    b.append(rect(20, 32, 88, 88, "#E8E2D2", LINE, 4, 1))
    import random
    for i in range(46):
        random.seed(i)
        b.append(f'<circle cx="{20+random.random()*88:.1f}" cy="{32+random.random()*88:.1f}" r="{random.choice([0.8,1.4,2])}" fill="{random.choice([INK,MUTED,TERRA,JADE])}" opacity=".5"/>')
    b.append(txt(64, 138, "x_T  ·  pure noise", 9, MUTED, 500, "middle", "JetBrains Mono, monospace"))
    b.append(arrow(112, 76, 142, 76, MUTED, 1.3))
    b.append(rect(142, 36, 178, 80, PAPER, LINE, 6, 1.3))
    b.append(txt(231, 66, "U-Net  ε_θ", 14, INK, 600, "middle"))
    b.append(txt(231, 84, "noisy latent + t + text", 9, MUTED, 400, "middle"))
    b.append(txt(231, 100, "predicts the noise", 9, TERRA, 500, "middle"))
    b.append(arrow(324, 76, 354, 76, MUTED, 1.3))
    b.append(f'<defs><clipPath id="rv"><rect x="358" y="32" width="88" height="88" rx="4"/></clipPath></defs>')
    b.append(f'<image href="../assets/dataset/sample-10.jpg" x="358" y="32" width="88" height="88" preserveAspectRatio="xMidYMid slice" clip-path="url(#rv)"/>')
    b.append(rect(358, 32, 88, 88, "none", LINE, 4, 1))
    b.append(txt(402, 138, "x₀  ·  a face", 9, MUTED, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(470, 56, "L = ‖ ε − ε_θ(x_t, t, c) ‖²", 11, INK, 500, "start", "JetBrains Mono, monospace"))
    b.append(txt(470, 76, "the entire training", 9, MUTED))
    b.append(txt(470, 90, "objective, one line", 9, MUTED))

    # bottom row: trajectory
    steps = [(0, 1.0, "1000"), (1, 0.72, "750"), (2, 0.46, "500"), (3, 0.22, "250"), (4, 0.0, "0")]
    for i, (idx, amt, lab) in enumerate(steps):
        x = 24 + i * 116
        b.append(f'<defs><clipPath id="rt{i}"><rect x="{x}" y="184" width="58" height="58" rx="3"/></clipPath></defs>')
        if amt < 1:
            b.append(f'<image href="../assets/dataset/sample-10.jpg" x="{x}" y="184" width="58" height="58" preserveAspectRatio="xMidYMid slice" clip-path="url(#rt{i})"/>')
        b.append(f'<rect x="{x}" y="184" width="58" height="58" rx="3" filter="url(#nf2)" opacity="{min(1, amt * 1.05)}" clip-path="url(#rt{i})"/>')
        b.append(rect(x, 184, 58, 58, "none", LINE, 3, 1))
        b.append(txt(x + 29, 258, "t = " + lab, 8.5, MUTED, 500, "middle", "JetBrains Mono, monospace"))
        if i < 4:
            b.append(arrow(x + 62, 213, x + 108, 213, MUTED, 1.1, 5))
    b.append(txt(24, 292, "Sampling: start from noise, subtract a little predicted noise, repeat 20–1000 times.", 10, MUTED))
    b.append(txt(24, 312, "The network never sees the whole image at once. It only ever makes one small correction.", 10, MUTED))
    return svg(700, 330, "".join(b), "<defs>" + _noise_filter("nf2") + "</defs>")


# --------------------------------------------------------------------------
# 18 — latent diffusion
# --------------------------------------------------------------------------
def latent() -> str:
    b = []
    # top: text
    b.append(rect(20, 24, 108, 46, PAPER, LINE, 5, 1.1))
    b.append(txt(74, 52, "prompt", 10.5, INK, 500, "middle", "JetBrains Mono, monospace"))
    b.append(arrow(132, 47, 158, 47, MUTED, 1.2, 5))
    b.append(rect(158, 24, 132, 46, "rgba(196,81,43,.08)", TERRA, 5, 1.1))
    b.append(txt(224, 45, "CLIP text", 10.5, TERRA, 600, "middle"))
    b.append(txt(224, 60, "encoder", 9, TERRA, 500, "middle"))
    b.append(arrow(294, 47, 320, 47, MUTED, 1.2, 5))
    b.append(rect(320, 24, 110, 46, "rgba(196,81,43,.08)", TERRA, 5, 1.1))
    b.append(txt(375, 45, "77 × 768", 10, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(375, 60, "embeddings", 8.5, TERRA, 400, "middle"))

    # middle: unet
    b.append(rect(246, 108, 158, 96, PAPER, LINE, 6, 1.4))
    b.append(txt(325, 140, "U-Net", 17, INK, 600, "middle", "Fraunces, serif"))
    b.append(txt(325, 160, "denoise × 25", 9.5, MUTED, 400, "middle"))
    b.append(txt(325, 178, "cross-attention", 9, TERRA, 500, "middle", "JetBrains Mono, monospace"))
    b.append(arrow(375, 74, 375, 104, TERRA, 1.2, 5))

    # latent left
    b.append(rect(20, 128, 150, 56, "rgba(31,107,88,.09)", JADE, 5, 1.1))
    b.append(txt(95, 150, "latent 64 × 64 × 4", 10, JADE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(95, 168, "48× smaller than pixels", 8.5, JADE, 400, "middle"))
    b.append(arrow(174, 156, 242, 156, JADE, 1.3))
    b.append(arrow(242, 180, 174, 180, JADE, 1.3))

    # bottom: vae
    b.append(rect(20, 238, 150, 54, PAPER, LINE, 5, 1.1))
    b.append(txt(95, 259, "image 512 × 512", 10, INK, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(95, 276, "3 channels", 8.5, MUTED, 400, "middle"))
    b.append(arrow(95, 234, 95, 196, JADE, 1.2, 5))
    b.append(arrow(95, 196, 95, 234, JADE, 1.2, 5))
    b.append(txt(104, 216, "VAE enc / dec", 9, JADE, 600, "start", "JetBrains Mono, monospace"))

    b.append(rect(452, 128, 150, 56, PAPER, LINE, 5, 1.1))
    b.append(txt(527, 150, "image 512 × 512", 10, INK, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(527, 168, "the thing you see", 8.5, MUTED, 400, "middle"))
    b.append(arrow(408, 156, 448, 156, MUTED, 1.3))

    b.append(txt(20, 320, "Diffusion happens in a compressed latent space. The VAE is only an encoder/decoder — it is not the artist.", 10.5, MUTED))
    return svg(640, 340, "".join(b))


# --------------------------------------------------------------------------
# 19 — CFG
# --------------------------------------------------------------------------
def cfg() -> str:
    b = []
    ox, oy, w, h = 60, 60, 520, 190
    b.append(line(ox, oy, ox, oy + h, LINE, 1))
    b.append(line(ox, oy + h, ox + w, oy + h, LINE, 1))
    b.append(txt(ox - 10, oy + 12, "high", 8.5, MUTED, 400, "end", "JetBrains Mono, monospace"))
    b.append(txt(ox - 10, oy + h, "low", 8.5, MUTED, 400, "end", "JetBrains Mono, monospace"))
    for g in [1, 4, 7, 10, 13, 15]:
        x = ox + (g - 1) / 14 * w
        b.append(line(x, oy + h, x, oy + h + 5, LINE, 1))
        b.append(txt(x, oy + h + 19, str(g), 9, MUTED, 400, "middle", "JetBrains Mono, monospace"))
    b.append(rect(ox + (6 - 1) / 14 * w, oy, (8.5 - 6) / 14 * w, h, "rgba(217,154,43,.10)", "none", 0, 1))
    # curves
    adh = [(g, 1 - math.exp(-(g - 1) / 3.2)) for g in [1 + i * 0.25 for i in range(57)]]
    div = [(g, math.exp(-(g - 1) / 4.6)) for g in [1 + i * 0.25 for i in range(57)]]
    def poly(pts, col):
        s = " ".join(f"{ox + (g-1)/14*w:.1f},{oy + h - v*h:.1f}" for g, v in pts)
        return f'<polyline points="{s}" fill="none" stroke="{col}" stroke-width="2"/>'
    b.append(poly(adh, TERRA))
    b.append(poly(div, JADE))
    b.append(txt(ox + w - 4, oy + 18, "prompt adherence", 9.5, TERRA, 600, "end", "JetBrains Mono, monospace"))
    b.append(txt(ox + w - 4, oy + h - 10, "diversity", 9.5, JADE, 600, "end", "JetBrains Mono, monospace"))
    b.append(txt(ox + (7.2 - 1) / 14 * w, oy + h + 38, "sweet spot 6–8", 9.5, OCHRE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(20, 24, "ε̂ = ε_uncond + s · (ε_cond − ε_uncond)", 14, INK, 500, "start", "JetBrains Mono, monospace"))
    b.append(txt(20, 316, "s = 1: ignore the prompt.  s = 7: follow it.  s = 14: over-saturated, burnt, brittle.", 10.5, MUTED))
    return svg(640, 330, "".join(b))


# --------------------------------------------------------------------------
# 20 — VRAM
# --------------------------------------------------------------------------
def vram() -> str:
    b = []
    rows = [
        ("SD 1.5 · LoRA", 9, TERRA, "fits"),
        ("SDXL · LoRA", 18, OCHRE, "tight"),
        ("SD 1.5 · full fine-tune", 24, CLAY, "no"),
        ("FLUX.1 · LoRA", 40, MUTED, "no"),
    ]
    maxv = 42
    x0, y0, w = 190, 40, 380
    for i, (lab, v, col, verdict) in enumerate(rows):
        y = y0 + i * 62
        b.append(txt(x0 - 14, y + 18, lab, 10.5, INK, 500, "end"))
        b.append(rect(x0, y, w * v / maxv, 28, col, "none", 3, 1, opacity=0.85))
        b.append(txt(x0 + w * v / maxv + 8, y + 18, f"{v} GB", 10, col, 600, "start", "JetBrains Mono, monospace"))
    t4x = x0 + w * 16 / maxv
    b.append(line(t4x, 24, t4x, 286, TERRA, 1.4, "5 5"))
    b.append(txt(t4x, 18, "T4 · 16 GB", 9.5, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(20, 320, "Approximate peak VRAM at 512 px, batch 1, fp16, gradient checkpointing, 8-bit Adam.", 10, MUTED))
    return svg(640, 340, "".join(b))


# --------------------------------------------------------------------------
# 21 — loss curves
# --------------------------------------------------------------------------
def loss() -> str:
    b = []
    ox, oy, w, h = 56, 34, 530, 190
    b.append(line(ox, oy, ox, oy + h, LINE, 1))
    b.append(line(ox, oy + h, ox + w, oy + h, LINE, 1))
    for i, t in enumerate([0, 500, 1000, 1500, 2000]):
        x = ox + t / 2000 * w
        b.append(txt(x, oy + h + 18, str(t), 9, MUTED, 400, "middle", "JetBrains Mono, monospace"))
    for v in [0, 0.1, 0.2]:
        y = oy + h - v / 0.25 * h
        b.append(txt(ox - 10, y + 3, f"{v:.1f}", 9, MUTED, 400, "end", "JetBrains Mono, monospace"))
        b.append(line(ox - 4, y, ox, y, LINE, 1))
    def curve(fn, col, dash=None):
        pts = []
        for i in range(81):
            t = i / 80 * 2000
            v = fn(t)
            pts.append(f"{ox + t/2000*w:.1f},{oy + h - v/0.25*h:.1f}")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2.2"{d}/>'
    train = lambda t: 0.012 + 0.20 * math.exp(-t / 420)
    val = lambda t: 0.018 + 0.19 * math.exp(-t / 520) + max(0, (t - 1150) / 850) ** 2 * 0.10
    b.append(curve(train, JADE))
    b.append(curve(val, TERRA))
    b.append(txt(ox + w - 8, oy + 18, "train", 9.5, JADE, 600, "end", "JetBrains Mono, monospace"))
    b.append(txt(ox + w - 8, oy + 34, "validation", 9.5, TERRA, 600, "end", "JetBrains Mono, monospace"))
    bx = ox + 1150 / 2000 * w
    b.append(line(bx, oy, bx, oy + h, OCHRE, 1.2, "4 4"))
    b.append(txt(bx + 8, oy + 14, "stop here", 9.5, OCHRE, 600, "start", "JetBrains Mono, monospace"))
    b.append(txt(20, 270, "The validation loss turns up while training loss keeps falling: the model is memorising.", 10.5, MUTED))
    return svg(640, 290, "".join(b))


# --------------------------------------------------------------------------
# 22 — Modal architecture
# --------------------------------------------------------------------------
def modal() -> str:
    b = []
    b.append(rect(20, 92, 116, 76, PAPER, LINE, 6, 1.2))
    b.append(txt(78, 124, "Browser", 11, INK, 600, "middle"))
    b.append(txt(78, 142, "Gradio UI", 9.5, MUTED, 400, "middle"))
    b.append(arrow(140, 130, 184, 130, MUTED, 1.3))
    b.append(rect(184, 100, 118, 60, SAND, LINE, 6, 1.2))
    b.append(txt(243, 126, "Modal edge", 11, INK, 600, "middle"))
    b.append(txt(243, 143, "HTTPS + auth", 9, MUTED, 400, "middle"))
    b.append(arrow(306, 130, 350, 130, MUTED, 1.3))
    b.append(rect(350, 44, 260, 190, "rgba(31,107,88,.05)", JADE, 8, 1.3))
    b.append(txt(364, 66, "GPU CONTAINER", 9, JADE, 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(rect(366, 78, 108, 54, PAPER, LINE, 5, 1))
    b.append(txt(420, 100, "Gradio", 10.5, INK, 600, "middle"))
    b.append(txt(420, 117, "Blocks", 9, MUTED, 400, "middle"))
    b.append(rect(486, 78, 108, 54, PAPER, LINE, 5, 1))
    b.append(txt(540, 100, "L4 / A10G", 10, INK, 600, "middle"))
    b.append(txt(540, 117, "16–24 GB", 9, MUTED, 400, "middle"))
    b.append(rect(366, 148, 228, 66, PAPER, LINE, 5, 1))
    b.append(txt(480, 170, "Modal Volume", 10.5, INK, 600, "middle"))
    b.append(txt(480, 188, "/weights · LoRA 18 MB", 9, MUTED, 400, "middle", "JetBrains Mono, monospace"))
    b.append(txt(480, 204, "cached, not baked", 8.5, JADE, 500, "middle"))
    b.append(txt(20, 262, "scale-to-zero  ·  per-second billing", 9.5, MUTED, 500, "start", "JetBrains Mono, monospace"))
    b.append(txt(20, 280, "cold start 30–60 s", 9.5, MUTED, 500, "start", "JetBrains Mono, monospace"))
    return svg(640, 300, "".join(b))


# --------------------------------------------------------------------------
# 23 — preprocessing
# --------------------------------------------------------------------------
def preprocess() -> str:
    b = []
    b.append(f'<defs><clipPath id="p0"><rect x="20" y="30" width="120" height="150" rx="3"/></clipPath>'
             f'<clipPath id="p1"><rect x="230" y="30" width="140" height="140" rx="3"/></clipPath></defs>')
    b.append(f'<image href="../assets/dataset/sample-04.jpg" x="20" y="30" width="120" height="150" preserveAspectRatio="xMidYMid slice" clip-path="url(#p0)"/>')
    b.append(rect(40, 40, 110, 110, "none", TERRA, 1.8, 1.8))
    b.append(txt(20, 204, "find the face", 9.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(txt(20, 220, "120 × 150", 9, MUTED, 400, family="JetBrains Mono, monospace"))
    b.append(arrow(148, 105, 200, 105, MUTED, 1.4))
    b.append(f'<image href="../assets/dataset/sample-04.jpg" x="230" y="30" width="140" height="140" preserveAspectRatio="xMidYMid slice" clip-path="url(#p1)"/>')
    b.append(rect(230, 30, 140, 140, "none", LINE, 3, 1))
    b.append(txt(230, 204, "square + resize", 9.5, MUTED, 500, family="JetBrains Mono, monospace"))
    b.append(txt(230, 220, "512 × 512", 9, TERRA, 600, family="JetBrains Mono, monospace"))
    b.append(arrow(378, 105, 430, 105, MUTED, 1.4))
    b.append(rect(430, 30, 180, 140, "rgba(31,107,88,.06)", JADE, 3, 1))
    b.append(txt(520, 70, "tensor", 10, JADE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(520, 96, "3 × 512 × 512", 11, JADE, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(520, 120, "scaled to [−1, 1]", 9.5, MUTED, 400, "middle"))
    b.append(txt(520, 144, "no flip · no EXIF", 9.5, MUTED, 400, "middle"))
    b.append(txt(20, 258, "One crop rule for every image. Consistency matters more than the perfect crop.", 10.5, MUTED))
    return svg(640, 280, "".join(b))



# --------------------------------------------------------------------------
# 24 — prompt + settings panel
# --------------------------------------------------------------------------
def prompt_recipe() -> str:
    b = []
    b.append(rect(18, 16, 604, 348, "#151814", "#2a2e27", 8, 1))
    for i, col in enumerate([TERRA, OCHRE, JADE]):
        b.append(f'<circle cx="{40+i*14}" cy="38" r="4" fill="{col}" opacity=".8"/>')
    b.append(txt(92, 42, "kenyan-faces · gradio", 9, "#8FA08B", 500, family="JetBrains Mono, monospace"))
    b.append(txt(44, 78, "PROMPT", 8.5, OCHRE, 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(txt(44, 102, "photo of", 11.5, "#EDE7D8", 400, family="JetBrains Mono, monospace"))
    b.append(rect(112, 88, 62, 20, "rgba(217,154,43,.16)", OCHRE, 3, 1))
    b.append(txt(143, 102, "knyface", 11.5, OCHRE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(182, 102, "person, Kenyan, natural skin,", 11.5, "#EDE7D8", 400, family="JetBrains Mono, monospace"))
    b.append(txt(44, 124, "soft window light, 50mm, shallow depth of field", 11.5, "#EDE7D8", 400, family="JetBrains Mono, monospace"))
    b.append(txt(44, 158, "NEGATIVE", 8.5, "#8FA08B", 600, family="JetBrains Mono, monospace", ls=1.2))
    b.append(txt(44, 180, "cartoon, 3d render, plastic skin, blurry, deformed", 11, "#B9B4A6", 400, family="JetBrains Mono, monospace"))
    settings = [("STEPS", "28"), ("CFG", "6.5"), ("SIZE", "512²"), ("SEED", "42")]
    for i, (k, v) in enumerate(settings):
        x = 44 + i * 132
        b.append(rect(x, 208, 118, 58, "#1D211C", "#33382F", 4, 1))
        b.append(txt(x + 12, 226, k, 8, "#8FA08B", 600, family="JetBrains Mono, monospace", ls=1.2))
        b.append(txt(x + 12, 250, v, 18, "#EDE7D8", 400, family="Fraunces, serif"))
    b.append(rect(44, 288, 118, 38, TERRA, "none", 4, 1))
    b.append(txt(103, 312, "Generate", 12, PAPER, 600, "middle"))
    b.append(txt(180, 312, "DPM-Solver++  ·  4 images  ·  same seed for comparison", 9, "#8FA08B", 400, family="JetBrains Mono, monospace"))
    b.append(txt(44, 350, "Prompt in the direction the data points. Keep the trigger early.", 9.5, "#6f7568", 400))
    return svg(640, 380, "".join(b))



# --------------------------------------------------------------------------
# 25 — full fine-tune vs LoRA
# --------------------------------------------------------------------------
def finetune() -> str:
    b = []
    # left
    b.append(txt(24, 30, "FULL FINE-TUNE", 9.5, TERRA, 600, family="JetBrains Mono, monospace", ls=1.2))
    for r in range(4):
        for c in range(4):
            b.append(rect(24 + c * 38, 48 + r * 38, 32, 32, "rgba(196,81,43,.55)", TERRA, 3, 1))
    b.append(txt(24, 220, "every weight updates", 11, INK, 500))
    b.append(txt(24, 240, "≈ 24 GB  ·  slow  ·  forgetting", 9.5, MUTED, 400, family="JetBrains Mono, monospace"))
    # right
    b.append(txt(300, 30, "LoRA", 9.5, JADE, 600, family="JetBrains Mono, monospace", ls=1.2))
    for r in range(4):
        for c in range(4):
            hot = (r, c) in [(1, 1), (2, 2), (1, 2)]
            fill = "rgba(31,107,88,.55)" if hot else "rgba(61,90,115,.10)"
            stroke = JADE if hot else BLUE
            b.append(rect(300 + c * 38, 48 + r * 38, 32, 32, fill, stroke, 3, 1))
    b.append(txt(300, 220, "~0.5% of weights update", 11, INK, 500))
    b.append(txt(300, 240, "≈ 9 GB  ·  fast  ·  reversible", 9.5, MUTED, 400, family="JetBrains Mono, monospace"))
    b.append(txt(260, 120, "vs", 16, MUTED, 400, "middle", "Fraunces, serif"))
    b.append(txt(24, 292, "Same base model. Different blast radius. The frozen weights are the insurance policy.", 10.5, MUTED))
    return svg(640, 320, "".join(b))


# --------------------------------------------------------------------------
# 26 — cross-attention
# --------------------------------------------------------------------------
def crossattn() -> str:
    b = []
    b.append(rect(20, 52, 150, 100, PAPER, LINE, 6, 1.2))
    b.append(txt(95, 76, "77 × 768", 12, INK, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(95, 94, "text embeddings", 9.5, MUTED, 400, "middle"))
    for i in range(3):
        b.append(line(34, 110 + i * 10, 156, 110 + i * 10, TERRA, 1.2, opacity=0.5))
    b.append(txt(95, 170, "prompt", 9.5, TERRA, 600, "middle", "JetBrains Mono, monospace"))

    b.append(rect(236, 64, 168, 76, "rgba(196,81,43,.07)", TERRA, 6, 1.4))
    b.append(txt(320, 92, "Cross-attention", 12, TERRA, 600, "middle"))
    b.append(txt(320, 110, "Q from latent", 9, MUTED, 400, "middle"))
    b.append(txt(320, 124, "K, V from text", 9, MUTED, 400, "middle"))

    b.append(rect(470, 52, 150, 100, PAPER, LINE, 6, 1.2))
    b.append(txt(545, 78, "latent", 11, INK, 600, "middle"))
    b.append(txt(545, 96, "64 × 64 × 4", 10, INK, 500, "middle", "JetBrains Mono, monospace"))
    b.append(txt(545, 116, "the canvas", 9, MUTED, 400, "middle"))
    b.append(txt(545, 170, "where to paint", 9.5, JADE, 600, "middle", "JetBrains Mono, monospace"))

    b.append(arrow(172, 102, 232, 102, TERRA, 1.3))
    b.append(arrow(468, 102, 406, 102, JADE, 1.3))
    b.append(txt(200, 92, "K V", 9, TERRA, 600, "middle", "JetBrains Mono, monospace"))
    b.append(txt(438, 92, "Q", 9, JADE, 600, "middle", "JetBrains Mono, monospace"))
    b.append(arrow(320, 144, 320, 190, MUTED, 1.3))
    b.append(rect(236, 194, 168, 52, PAPER, LINE, 5, 1.1))
    b.append(txt(320, 216, "updated latent", 10.5, INK, 600, "middle"))
    b.append(txt(320, 234, "→ next U-Net block", 9, MUTED, 400, "middle"))
    b.append(txt(20, 286, "Text does not get pasted on. It biases every denoising decision, at every resolution.", 10.5, MUTED))
    b.append(txt(20, 308, "Change the prompt and the same latent takes a different path.", 10.5, MUTED))
    return svg(640, 330, "".join(b))


FIGURES = {
    "venn": venn,
    "loop": loop,
    "neuron": neuron,
    "tensor": tensor,
    "conv": conv,
    "cnn": cnn,
    "vit": vit,
    "nexttoken": nexttoken,
    "bpe": bpe,
    "embedding": embedding,
    "attention": attention,
    "block": block,
    "sampling": sampling,
    "lora": lora,
    "forward": forward,
    "schedule": schedule,
    "reverse": reverse,
    "latent": latent,
    "cfg": cfg,
    "vram": vram,
    "loss": loss,
    "modal": modal,
    "prompt": prompt_recipe,
    "finetune": finetune,
    "crossattn": crossattn,
    "preprocess": preprocess,
}


def get(name: str) -> str:
    return FIGURES[name]()
