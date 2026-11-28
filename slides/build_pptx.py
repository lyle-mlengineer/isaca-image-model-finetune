"""Build a native, editable 16:9 PowerPoint from the same slide content."""
from __future__ import annotations

import html
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

import content

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "assets" / "figures"
DATASET = ROOT / "assets" / "dataset"
OUT = ROOT / "docs" / "Kenyan-Faces-Slides.pptx"

INK = RGBColor(0x15, 0x17, 0x13)
SOFT = RGBColor(0x3B, 0x3E, 0x36)
MUTED = RGBColor(0x7C, 0x7C, 0x6E)
BONE = RGBColor(0xF7, 0xF2, 0xE7)
PAPER = RGBColor(0xFF, 0xFD, 0xF8)
TERRA = RGBColor(0xC4, 0x51, 0x2B)
OCHRE = RGBColor(0xD9, 0x9A, 0x2B)
JADE = RGBColor(0x1F, 0x6B, 0x58)
LINE = RGBColor(0xD8, 0xD1, 0xC0)
DARK = RGBColor(0x10, 0x13, 0x10)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SERIF = "Georgia"
SANS = "Arial"
MONO = "Consolas"

W, H = 13.333, 7.5
M = 0.62


def rgb_hex(c: RGBColor) -> str:
    return f"{c[0]:02X}{c[1]:02X}{c[2]:02X}"


def bg(slide, color: RGBColor):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def rect(slide, x, y, w, h, fill=None, line=None, lw=0.75, rounded=False, shape=None):
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE)
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    style = s._element.find(qn("p:style"))
    if style is not None:
        s._element.remove(style)
    spPr = s._element.spPr
    for e in spPr.findall(qn("a:effectLst")):
        spPr.remove(e)
    spPr.append(spPr.makeelement(qn("a:effectLst"), {}))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    if rounded:
        try:
            s.adjustments[0] = 0.05
        except Exception:
            pass
    return s


def text(slide, x, y, w, h, value, font=SANS, size=12, color=INK, bold=False,
         italic=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0,
         space_after=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    p.space_after = Pt(space_after)
    r = p.add_run()
    r.text = value
    f = r.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    return tb


def rich(slide, x, y, w, h, value, font=SERIF, size=34, color=INK, em_color=TERRA,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=0.95, bold=False):
    """Render <br> and <em> in a textbox."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = re.split(r"<br\s*/?>", value)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        parts = re.split(r"(<em>.*?</em>)", line)
        for part in parts:
            if not part:
                continue
            is_em = part.startswith("<em>")
            txt = re.sub(r"<[^>]+>", "", part)
            r = p.add_run()
            r.text = html.unescape(txt)
            f = r.font
            f.name = font
            f.size = Pt(size)
            f.bold = bold
            f.italic = is_em
            f.color.rgb = em_color if is_em else color
    return tb


def bullets(slide, x, y, w, h, items, size=12.5, color=SOFT, lead_color=INK, gap=13):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.12
        p.space_after = Pt(gap)
        rn = p.add_run()
        rn.text = f"{i+1:02d}   "
        rn.font.name = MONO
        rn.font.size = Pt(8)
        rn.font.color.rgb = TERRA
        rl = p.add_run()
        rl.text = lead + " — "
        rl.font.name = SANS
        rl.font.size = Pt(size)
        rl.font.bold = True
        rl.font.color.rgb = lead_color
        rb = p.add_run()
        rb.text = body
        rb.font.name = SANS
        rb.font.size = Pt(size)
        rb.font.color.rgb = color
    return tb


def picture_cover(slide, path: Path, x, y, w, h):
    iw, ih = Image.open(path).size
    target = w / h
    src = iw / ih
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if src > target:
        crop = (1 - target / src) / 2
        pic.crop_left = crop
        pic.crop_right = crop
    else:
        crop = (1 - src / target) / 2
        pic.crop_top = crop
        pic.crop_bottom = crop
    return pic


def rail(slide, label: str, idx: int, total: int, dark=False):
    c = RGBColor(0xB9, 0xB4, 0xA6) if dark else MUTED
    text(slide, W - M - 1.6, 0.34, 1.6, 0.25, f"{idx:02d} / {total:02d}", MONO, 8, c,
         align=PP_ALIGN.RIGHT)
    rect(slide, M, 0.62, W - 2 * M, 0.008, LINE if not dark else RGBColor(0x33, 0x38, 0x2F))


def footer(slide, dark=False):
    c = RGBColor(0x8A, 0x86, 0x78) if not dark else RGBColor(0x6A, 0x6E, 0x62)
    text(slide, M, 7.06, 7.5, 0.2, "FACES OF KENYA  ·  FINE-TUNING AN IMAGE MODEL", MONO, 7, c)
    text(slide, W - M - 1.0, 7.06, 1.0, 0.2, "2026", MONO, 7, c, align=PP_ALIGN.RIGHT)


def header_block(slide, s, dark=False):
    text(slide, M, 0.98, 8.0, 0.22, s["kicker"].upper(), MONO, 8.5, OCHRE if dark else TERRA)
    rect(slide, M, 1.22, 0.28, 0.012, OCHRE if dark else TERRA)
    title = s["title"]
    size = 33 if len(re.sub(r"<[^>]+>", "", title)) < 58 else 29
    rich(slide, M, 1.34, W - 2 * M, 0.8, title, SERIF, size, BONE if dark else INK,
         OCHRE if dark else TERRA, spacing=0.95)
    text(slide, M, 2.03, 10.9, 0.55, re.sub(r"<[^>]+>", "", s["deck"]), SANS, 12.5,
         RGBColor(0xC9, 0xC3, 0xB4) if dark else SOFT, spacing=1.12)


# --------------------------------------------------------------------------
def slide_cover(prs, s):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, DARK)
    rect(sl, 0.24, 0.24, W - 0.48, H - 0.48, None, RGBColor(0x33, 0x38, 0x2F), 0.9)
    # soft accent panel
    rect(sl, 8.0, -1.4, 7.2, 5.2, RGBColor(0x1A, 0x20, 0x1B), None, shape=MSO_SHAPE.OVAL)
    text(sl, 0.82, 0.92, 7.0, 0.25, s["eyebrow"].upper(), MONO, 8.5, OCHRE)
    rich(sl, 0.82, 1.42, 8.0, 2.6, "<br>".join(s["title"]), SERIF, 66, BONE, OCHRE, spacing=0.9)
    text(sl, 0.84, 4.22, 6.4, 1.1, s["subtitle"], SANS, 15, RGBColor(0xC9, 0xC3, 0xB4), spacing=1.18)
    # meta
    x = 0.82
    for k, v in s["meta"]:
        text(sl, x, 6.32, 2.5, 0.2, k.upper(), MONO, 7, RGBColor(0x8A, 0x86, 0x78))
        text(sl, x, 6.55, 2.6, 0.5, v, SANS, 8.5, BONE)
        x += 2.55
    # faces
    for i, p in enumerate(s["images"]):
        col, row = i % 2, i // 2
        picture_cover(sl, ROOT / p.replace("../", ""), 9.62 + col * 1.62, 0.98 + row * 1.56, 1.52, 1.44)
    text(sl, 9.62, 5.78, 3.3, 0.3, "TRAINING SAMPLES  ·  KENYAN-CELEB-FACES", MONO, 6.5,
         RGBColor(0x8A, 0x86, 0x78))


def slide_section(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, DARK)
    text(sl, 9.35, 0.15, 3.8, 4.6, s["num"], SERIF, 230, RGBColor(0x24, 0x28, 0x22),
         align=PP_ALIGN.RIGHT)
    text(sl, 0.82, 1.55, 6.0, 0.25, s["kicker"].upper(), MONO, 8.5, OCHRE)
    rect(sl, 0.82, 1.8, 0.3, 0.012, OCHRE)
    rich(sl, 0.82, 1.98, 8.0, 2.2, s["title"], SERIF, 48, BONE, OCHRE, spacing=0.95)
    text(sl, 0.84, 3.72, 6.6, 1.0, s["blurb"], SANS, 13, RGBColor(0xC9, 0xC3, 0xB4), spacing=1.18)
    x = 0.84
    for a, b in s["points"]:
        text(sl, x, 6.02, 2.1, 0.2, a.upper(), MONO, 7, OCHRE)
        text(sl, x, 6.25, 2.0, 0.5, b, SANS, 8.5, RGBColor(0xB9, 0xB4, 0xA6), spacing=1.1)
        x += 2.45
    footer(sl, True)


def slide_bullets(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    if s.get("figure"):
        bullets(sl, M, 2.72, 5.55, 4.1, s["bullets"], 11.8)
        path = FIG / f"{s['figure']}.png"
        iw, ih = Image.open(path).size
        box_w, box_h = 6.15, 3.65
        scale = min(box_w / (iw / 96), box_h / (ih / 96))
        w, h = (iw / 96) * scale, (ih / 96) * scale
        x = M + 5.85 + (box_w - w) / 2
        y = 2.55 + (box_h - h) / 2
        sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        text(sl, M + 5.85, 6.34, 6.2, 0.4, re.sub(r"<[^>]+>", "", s["figcap"]), SANS, 8, MUTED, spacing=1.1)
    else:
        bullets(sl, M, 2.72, 11.8, 3.9, s["bullets"], 13)
    footer(sl)


def slide_cards(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    cols = s["cols"]
    n = len(s["cards"])
    rows = (n + cols - 1) // cols
    gap = 0.18
    cw = (W - 2 * M - gap * (cols - 1)) / cols
    ch = 1.62 if rows == 2 else 2.05
    y0 = 2.62
    for i, (num, title, body) in enumerate(s["cards"]):
        r, c = divmod(i, cols)
        x = M + c * (cw + gap)
        y = y0 + r * (ch + gap)
        rect(sl, x, y, cw, ch, PAPER, LINE, 0.7, rounded=True)
        text(sl, x + 0.18, y + 0.14, 0.8, 0.2, num, MONO, 7.5, TERRA)
        text(sl, x + 0.18, y + 0.38, cw - 0.36, 0.34, title, SERIF, 14.5, INK)
        text(sl, x + 0.18, y + 0.74, cw - 0.36, ch - 0.8, body, SANS, 9.8, SOFT, spacing=1.08)
    if s.get("bigidea"):
        rich(sl, M, 6.28, 10.8, 0.5, s["bigidea"], SERIF, 19, INK, TERRA, spacing=1.0)
    footer(sl)


def slide_stats(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    n = len(s["stats"])
    cw = (W - 2 * M) / n
    rect(sl, M, 2.7, W - 2 * M, 0.008, INK)
    for i, (v, u, label, sub) in enumerate(s["stats"]):
        x = M + i * cw
        tb = sl.shapes.add_textbox(Inches(x), Inches(2.9), Inches(cw - 0.15), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r1 = p.add_run(); r1.text = v
        r1.font.name = SERIF; r1.font.size = Pt(40); r1.font.color.rgb = INK
        r2 = p.add_run(); r2.text = " " + u
        r2.font.name = SERIF; r2.font.size = Pt(17); r2.font.italic = True; r2.font.color.rgb = MUTED
        text(sl, x, 4.0, cw - 0.25, 0.25, label, SANS, 10, INK, bold=True)
        text(sl, x, 4.26, cw - 0.3, 0.6, sub, SANS, 8.5, MUTED, spacing=1.1)
    footer(sl)


def slide_table(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    rows = len(s["rows"]) + 1
    cols = len(s["headers"])
    top = 2.62
    tbl_h = 0.42 + len(s["rows"]) * (0.52 if rows <= 6 else 0.42)
    gf = sl.shapes.add_table(rows, cols, Inches(M), Inches(top), Inches(W - 2 * M), Inches(tbl_h))
    tbl = gf.table
    tbl.first_row = True
    tbl.horz_banding = False
    widths = {
        3: [0.28, 0.14, 0.58],
        4: [0.30, 0.18, 0.16, 0.36],
        5: [0.24, 0.12, 0.10, 0.18, 0.36],
    }[cols]
    for i in range(cols):
        tbl.columns[i].width = Emu(int(Inches(W - 2 * M) * widths[i]))
    for j, h in enumerate(s["headers"]):
        cell = tbl.cell(0, j)
        cell.fill.background()
        cell.margin_left = Inches(0.04)
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.04)
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h.upper()
        r.font.name = MONO
        r.font.size = Pt(7.5)
        r.font.color.rgb = MUTED
    for i, row in enumerate(s["rows"], 1):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xF2, 0xEB, 0xDC) if i % 2 == 0 else BONE
            cell.margin_left = Inches(0.04)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            clean = re.sub(r"<[^>]+>", "", val)
            r = p.add_run()
            r.text = clean
            r.font.name = SANS
            r.font.size = Pt(9.5)
            r.font.bold = j == 0
            r.font.color.rgb = INK if j == 0 else SOFT
            if "class=\"ok\"" in val:
                r.font.color.rgb = JADE
            elif "class=\"no\"" in val:
                r.font.color.rgb = TERRA
            elif "class=\"mid\"" in val:
                r.font.color.rgb = OCHRE
    if s.get("note"):
        text(sl, M, top + tbl_h + 0.12, 11.6, 0.3, s["note"], SANS, 8, MUTED)
    if s.get("bigidea"):
        rich(sl, M, 6.18, 11.2, 0.5, s["bigidea"], SERIF, 19, INK, TERRA, spacing=1.0)
    footer(sl)


def _code_runs(p, line):
    parts = re.split(r"(#[^\n]*|--[a-z0-9_\-]+|\"[^\"]*\")", line)
    for part in parts:
        if not part:
            continue
        r = p.add_run()
        r.text = part
        r.font.name = MONO
        r.font.size = Pt(8.3)
        if part.startswith("#"):
            r.font.color.rgb = RGBColor(0x8F, 0xA0, 0x8B)
        elif part.startswith("--"):
            r.font.color.rgb = OCHRE
        elif part.startswith('"'):
            r.font.color.rgb = RGBColor(0xD9, 0x8B, 0x6A)
        else:
            r.font.color.rgb = RGBColor(0xED, 0xE7, 0xD8)


def slide_code(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    lines = s["code"].splitlines()
    h = min(4.1, 0.3 + len(lines) * 0.172)
    rect(sl, M, 2.62, W - 2 * M, h, RGBColor(0x15, 0x18, 0x14), RGBColor(0x2A, 0x2E, 0x27), 0.8, rounded=True)
    tb = sl.shapes.add_textbox(Inches(M + 0.24), Inches(2.62 + 0.16), Inches(W - 2 * M - 0.48), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.0
        _code_runs(p, line)
    text(sl, M, 2.62 + h + 0.1, 11.8, 0.3, s["caption"], MONO, 7.5, MUTED)
    footer(sl)


def slide_imagegrid(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    cols, rows = s["cols"], s["rows"]
    gap = 0.08
    cw = (W - 2 * M - gap * (cols - 1)) / cols
    ch = 1.52
    y0 = 2.62
    for i, p in enumerate(s["images"]):
        r, c = divmod(i, cols)
        picture_cover(sl, ROOT / p.replace("../", ""), M + c * (cw + gap), y0 + r * (ch + gap), cw, ch)
    text(sl, M, y0 + rows * (ch + gap) + 0.08, 11.8, 0.3, re.sub(r"<[^>]+>", "", s["figcap"]), SANS, 8, MUTED)
    footer(sl)


def slide_pipeline(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, BONE)
    rail(sl, s["kicker"], idx, total)
    header_block(sl, s)
    n = len(s["steps"])
    gap = 0.13
    cw = (W - 2 * M - gap * (n - 1)) / n
    for i, (num, title, body) in enumerate(s["steps"]):
        x = M + i * (cw + gap)
        rect(sl, x, 2.72, cw, 2.55, PAPER, LINE, 0.7)
        rect(sl, x, 2.72, cw, 0.028, TERRA)
        text(sl, x + 0.16, 2.92, 0.8, 0.35, num, SERIF, 22, TERRA)
        text(sl, x + 0.16, 3.38, cw - 0.32, 0.5, title, SANS, 10.5, INK, bold=True)
        text(sl, x + 0.16, 3.78, cw - 0.32, 1.3, body, SANS, 9.2, MUTED, spacing=1.1)
    footer(sl)


def slide_quote(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, DARK)
    rail(sl, "Coda", idx, total, dark=True)
    rich(sl, 0.95, 2.15, 10.9, 2.2, s["quote"], SERIF, 32, BONE, OCHRE, spacing=1.12)
    text(sl, 0.95, 4.6, 8.0, 0.3, s["attr"].upper(), MONO, 8, RGBColor(0x8A, 0x86, 0x78))
    footer(sl, True)


def slide_end(prs, s, idx, total):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg(sl, DARK)
    rect(sl, 0.24, 0.24, W - 0.48, H - 0.48, None, RGBColor(0x33, 0x38, 0x2F), 0.9)
    text(sl, 0.82, 1.55, 4.0, 0.25, "THANK YOU", MONO, 8.5, OCHRE)
    rich(sl, 0.82, 1.8, 8.0, 1.5, s["title"], SERIF, 86, BONE, OCHRE, spacing=0.9)
    text(sl, 0.84, 3.55, 7.5, 0.6, s["subtitle"], SANS, 14, RGBColor(0xC9, 0xC3, 0xB4))
    x = 0.84
    for label, value in s["links"]:
        text(sl, x, 4.85, 3.5, 0.2, label.upper(), MONO, 7, RGBColor(0x8A, 0x86, 0x78))
        text(sl, x, 5.08, 3.6, 0.4, value, SANS, 9, BONE)
        x += 3.7
    footer(sl, True)


RENDER = {
    "cover": lambda prs, s, i, n: slide_cover(prs, s),
    "section": slide_section,
    "bullets": slide_bullets,
    "twocol": slide_bullets,
    "cards": slide_cards,
    "stats": slide_stats,
    "table": slide_table,
    "code": slide_code,
    "imagegrid": slide_imagegrid,
    "pipeline": slide_pipeline,
    "quote": slide_quote,
    "end": slide_end,
}


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    total = len(content.SLIDES)
    for i, s in enumerate(content.SLIDES, 1):
        RENDER[s["layout"]](prs, s, i, total)
        prs.slides[-1].notes_slide.notes_text_frame.text = s.get("notes", "")
    OUT.parent.mkdir(exist_ok=True)
    prs.save(OUT)
    print(f"wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
