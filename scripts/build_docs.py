"""Build the handbook as a print-ready PDF and an editable DOCX.

    python scripts/build_docs.py            # both formats
    python scripts/build_docs.py --pdf      # PDF only
    python scripts/build_docs.py --docx     # DOCX only

The source of truth is `docs/handbook.md`. The PDF is rendered with WeasyPrint
using the same palette and fonts as the slide deck; the DOCX is built with
python-docx and opens with live heading styles and a table of contents.
"""
from __future__ import annotations

import argparse
import html as htmllib
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "handbook.md"
FONTS = ROOT / "assets" / "fonts" / "static"
OUT_PDF = ROOT / "docs" / "Kenyan-Faces-Handbook.pdf"
OUT_DOCX = ROOT / "docs" / "Kenyan-Faces-Handbook.docx"

INK = "#151713"
SOFT = "#3B3E36"
MUTED = "#7C7C6E"
BONE = "#F7F2E7"
PAPER = "#FFFDF8"
TERRA = "#C4512B"
OCHRE = "#D99A2B"
JADE = "#1F6B58"
LINE = "#D8D1C0"
DARK = "#101310"


# --------------------------------------------------------------------------- #
# source
# --------------------------------------------------------------------------- #
def read_source() -> tuple[dict, str]:
    raw = SOURCE.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        _, front, body = raw.split("---", 2)
        for line in front.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, body.strip()


def plain(text: str) -> str:
    text = htmllib.unescape(text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    return text.strip()


# --------------------------------------------------------------------------- #
# markdown -> html (PDF)
# --------------------------------------------------------------------------- #
def render_html(body: str) -> tuple[str, list[tuple[int, str, str]]]:
    from markdown_it import MarkdownIt

    md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable("table")
    out = md.render(body)

    toc: list[tuple[int, str, str]] = []

    def heading(m: re.Match) -> str:
        level = int(m.group(1))
        inner = m.group(2)
        if level > 2:
            return f"<h{level}>{inner}</h{level}>"
        slug = f"sec-{len(toc) + 1}"
        toc.append((level, plain(inner), slug))
        return f'<h{level} id="{slug}">{inner}</h{level}>'

    out = re.sub(r"<h([1-3])>(.*?)</h\1>", heading, out, flags=re.S)

    # images: alt text becomes a caption beneath the figure
    def figure(m: re.Match) -> str:
        src, alt = m.group(1), m.group(2)
        alt = htmllib.unescape(re.sub(r"<[^>]+>", "", alt))
        cap = f"<figcaption>{alt}</figcaption>" if alt else ""
        return f'<figure><img src="{src}" alt="">{cap}</figure>'

    out = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"\s*/?></p>', figure, out)

    # markdown tables wrapped so they can be styled independently
    out = re.sub(r"<table>", '<div class="table-wrap"><table>', out)
    out = out.replace("</table>", "</table></div>")
    return out, toc


def css() -> str:
    faces = []
    for family, slug, weights in (
        ("Fraunces", "fraunces", [400, 500, 600]),
        ("Inter", "inter", [300, 400, 500, 600]),
        ("JetBrains Mono", "jetbrains", [400, 500]),
    ):
        for w in weights:
            faces.append(
                f"@font-face{{font-family:'{family}';font-weight:{w};font-style:normal;"
                f"src:url('file://{FONTS / f'{slug}-{w}.ttf'}') format('truetype');}}"
            )

    return f"""
{''.join(faces)}

@page {{
  size: A4;
  margin: 24mm 23mm 22mm 23mm;
  @top-left  {{ content: 'Faces of Kenya'; font: 300 7.5pt Inter; letter-spacing:.18em;
                text-transform:uppercase; color:{MUTED}; }}
  @top-right {{ content: 'Handbook'; font: 300 7.5pt Inter; letter-spacing:.18em;
                text-transform:uppercase; color:{MUTED}; }}
  @bottom-center {{ content: counter(page); font: 400 8.5pt Inter; color:{MUTED}; }}
}}
@page :first {{ margin: 0; @top-left{{content:none}} @top-right{{content:none}}
                @bottom-center{{content:none}} }}
@page part {{ @top-left {{ content: none }} @top-right {{ content: none }} }}

* {{ box-sizing: border-box; }}
html {{ font-size: 10pt; }}
body {{ font-family:'Inter', sans-serif; font-weight: 400; color:{SOFT};
        line-height: 1.6; margin:0; hyphens:auto; hyphenate-limit-chars: 7 4 3;
        text-align: justify; }}

/* ---------- cover ---------- */
.cover {{ page: cover; height: 297mm; width: 210mm; background:{DARK};
          color:{BONE}; padding: 34mm 26mm; position:relative; page-break-after:always; }}
.cover .eyebrow {{ font: 400 8pt 'JetBrains Mono'; letter-spacing:.26em;
                   text-transform:uppercase; color:{OCHRE}; }}
.cover h1, .cover h2 {{ page-break-before: auto; page-break-after: auto; }}
.cover h1 {{ font-family:'Fraunces'; font-weight:400; font-size:52pt; line-height:.95;
             letter-spacing:-.02em; margin: 16mm 0 0; color:{BONE}; }}
.cover h2 {{ font-family:'Fraunces'; font-weight:400; font-size:19pt; line-height:1.3;
             margin: 8mm 0 0; color:rgba(247,242,231,.82); max-width:140mm; }}
.cover .bar {{ width: 46mm; height: 3px; background:{TERRA}; margin: 12mm 0; }}
.cover .stand {{ font-size:10.5pt; font-weight:300; color:rgba(247,242,231,.62);
                 max-width:120mm; }}
.cover .meta {{ position:absolute; left:26mm; right:26mm; bottom:32mm;
                display:flex; justify-content:space-between; font-size:8.5pt;
                color:rgba(247,242,231,.55); letter-spacing:.06em; }}
.cover .meta b {{ display:block; color:{BONE}; font-weight:500; letter-spacing:0;
                  text-transform:none; margin-top:2px; }}
.cover .rule {{ position:absolute; left:26mm; right:26mm; bottom:56mm; height:1px;
                background:rgba(247,242,231,.18); }}

/* ---------- contents ---------- */
.contents {{ page-break-after: always; }}
.contents h1 {{ font-family:'Fraunces'; font-weight:500; font-size:26pt; color:{INK};
                margin:0 0 4mm; }}
.contents .kicker {{ font:400 7.5pt 'JetBrains Mono'; letter-spacing:.22em;
                     text-transform:uppercase; color:{TERRA}; margin-bottom:3mm; }}
.toc {{ list-style:none; padding:0; margin:0; }}
.toc li {{ margin:0; padding: 1.5mm 0; border-bottom: 1px dotted {LINE}; }}
.toc li.part {{ border-bottom:none; padding-top: 5mm; }}
.toc li.part a {{ font-family:'Fraunces'; font-size:14pt; color:{INK}; }}
.toc li.chap a {{ color:{SOFT}; font-size:10pt; }}
.toc a {{ text-decoration:none; display:block; }}
.toc li.chap a::after, .toc li.part a::after {{ content: target-counter(attr(href), page);
  font-family:'JetBrains Mono'; font-size:8.5pt; color:{MUTED}; float:right; }}
.toc li.chap a {{ padding-left: 4mm; }}

/* ---------- body ---------- */
main h1 {{ page-break-before: always; font-family:'Fraunces'; font-weight:500;
      font-size:25pt; line-height:1.1; color:{INK}; margin: 0 0 7mm; }}
h1::before {{ content:''; display:block; width:34mm; height:2px; background:{TERRA};
              margin-bottom:6mm; }}
h2 {{ font-family:'Fraunces'; font-weight:500; font-size:15.5pt; color:{INK};
      margin: 9mm 0 3mm; page-break-after: avoid; }}
h2::before {{ content:''; display:block; width:8mm; height:1.5px; background:{OCHRE};
              margin-bottom:3mm; }}
h3 {{ font-family:'Inter'; font-weight:600; font-size:10.5pt; letter-spacing:.02em;
      color:{INK}; margin:6mm 0 2mm; page-break-after: avoid; }}
p {{ margin: 0 0 3.2mm; }}
strong {{ color:{INK}; font-weight:600; }}
em {{ font-style:italic; }}
a {{ color:{JADE}; text-decoration:none; border-bottom:1px solid rgba(31,107,88,.3); }}
code {{ font-family:'JetBrains Mono'; font-size:8.6pt; background:{BONE};
        border:1px solid {LINE}; border-radius:2px; padding:.4mm 1.2mm; color:{INK}; }}
pre {{ background:#F3EEE3; border-left:2.5px solid {TERRA}; padding:4mm 5mm;
       margin: 0 0 4.5mm; page-break-inside: avoid; overflow:hidden; }}
pre code {{ background:none; border:none; padding:0; font-size:8.2pt; line-height:1.5;
            color:#2C2E27; white-space:pre-wrap; }}
blockquote {{ margin: 4mm 0 4.5mm; padding: 3mm 5mm; background:{PAPER};
              border-left: 2px solid {OCHRE}; color:{SOFT}; font-size:9.6pt; }}
blockquote p {{ margin:0; }}
hr {{ border:none; border-top:1px solid {LINE}; margin:6mm 0; }}
ul, ol {{ margin: 0 0 3.6mm; padding-left: 6mm; }}
li {{ margin: 0 0 1.4mm; }}
figure {{ margin: 5mm 0 6mm; page-break-inside: avoid; }}
figure img {{ width:100%; border:1px solid {LINE}; background:{PAPER}; }}
figcaption {{ font-size:8.2pt; color:{MUTED}; margin-top:2mm; line-height:1.45; }}
.table-wrap {{ margin: 0 0 5mm; page-break-inside: avoid; }}
table {{ width:100%; border-collapse: collapse; font-size:8.8pt; hyphens: manual; }}
figcaption, pre, .toc {{ hyphens: manual; }}
thead th {{ background:{INK}; color:{BONE}; text-align:left; font-weight:500;
            padding:2.2mm 2.6mm; font-size:8pt; letter-spacing:.04em; }}
tbody td {{ padding: 2mm 2.6mm; border-bottom:1px solid {LINE}; vertical-align:top; }}
tbody tr:nth-child(even) td {{ background:rgba(247,242,231,.6); }}
"""

def build_pdf(meta: dict, body_html: str, toc: list[tuple[int, str, str]]) -> Path:
    from weasyprint import HTML

    items = []
    for level, title, slug in toc:
        cls = "part" if level == 1 else "chap"
        items.append(
            f'<li class="{cls}"><a href="#{slug}"><span>{htmllib.escape(title)}</span></a></li>'
        )
    contents = (
        '<section class="contents"><div class="kicker">Contents</div>'
        "<h1>The whole book, at a glance</h1><ul class=\"toc\">"
        + "".join(items)
        + "</ul></section>"
    )

    title = meta.get("title", "Faces of Kenya")
    subtitle = meta.get("subtitle", "")
    document = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{htmllib.escape(title)} — Handbook</title><style>{css()}</style></head><body>
<section class="cover">
  <div class="eyebrow">A practical handbook · {htmllib.escape(meta.get('edition', ''))}</div>
  <h1>{htmllib.escape(title)}</h1>
  <h2>{htmllib.escape(subtitle)}</h2>
  <div class="bar"></div>
  <div class="stand">{htmllib.escape(meta.get('standfirst', ''))}</div>
  <div class="rule"></div>
  <div class="meta">
    <div>Author<b>{htmllib.escape(meta.get('author', ''))}</b></div>
    <div>Edition<b>{htmllib.escape(meta.get('date', ''))}</b></div>
  </div>
</section>
{contents}
<main>{body_html}</main>
</body></html>"""

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=document, base_url=str(ROOT / "docs")).write_pdf(str(OUT_PDF))
    return OUT_PDF


# --------------------------------------------------------------------------- #
# markdown -> docx
# --------------------------------------------------------------------------- #
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_runs(par, text: str, size: float | None = None, color: str | None = None) -> None:
    from docx.shared import Pt, RGBColor

    for part in INLINE.split(text):
        if not part:
            continue
        run = par.add_run()
        bold = italic = mono = False
        if part.startswith("**") and part.endswith("**"):
            part, bold = part[2:-2], True
        elif part.startswith("*") and part.endswith("*"):
            part, italic = part[1:-1], True
        elif part.startswith("`") and part.endswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("["):
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            part = f"{label} ({url})"
        run.text = part
        run.bold = bold
        run.italic = italic
        if mono:
            run.font.name = "Consolas"
            run.font.size = Pt((size or 10) - 0.8)
        elif size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color.lstrip("#"))


def shade(cell_or_par, hex_fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    el = cell_or_par._tc if hasattr(cell_or_par, "_tc") else cell_or_par._p
    pr = el.get_or_add_tcPr() if hasattr(cell_or_par, "_tc") else el.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill.lstrip("#"))
    pr.append(shd)


def cell_borders(cell, color: str = "D8D1C0") -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:color"), color)
        borders.append(edge)
    tcPr.append(borders)


def page_number_footer(section) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt

    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run()
    for instr, kind in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fld = OxmlElement("w:instrText")
            fld.set(qn("xml:space"), "preserve")
            fld.text = " PAGE "
            run._r.append(fld)
        else:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), instr)
            run._r.append(fc)
    run.font.name = "Inter"
    run.font.size = Pt(8)


def heading_entries(body: str) -> list[tuple[int, str]]:
    entries: list[tuple[int, str]] = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            entries.append((2, plain(stripped[3:])))
        elif stripped.startswith("# "):
            entries.append((1, plain(stripped[2:])))
    return entries


def add_toc(doc, entries: list[tuple[int, str]], pages: dict[str, int]) -> None:
    """A static, pre-paginated contents list.

    A live TOC field is nicer in Word but renders as a blank page in LibreOffice,
    Google Docs and most PDF converters, so we measure the pagination once with
    LibreOffice and write the numbers in. Word users can still regenerate it.
    """
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    for idx, (level, title) in enumerate(entries):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(6 if level == 1 else 2)
        par.paragraph_format.space_before = Pt(12 if level == 1 else 0)
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.tab_stops.add_tab_stop(
            Cm(16.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        if level == 2:
            par.paragraph_format.left_indent = Cm(0.6)
        run = par.add_run(title)
        run.font.name = "Georgia" if level == 1 else "Inter"
        run.font.size = Pt(12 if level == 1 else 9.5)
        run.font.bold = level == 1
        run.font.color.rgb = RGBColor.from_string("151713" if level == 1 else "3B3E36")
        page = pages.get(title)
        run = par.add_run("\t" + (str(page) if page else ""))
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor.from_string("7C7C6E")


def measure_pages(docx_path: Path, entries: list[tuple[int, str]]) -> dict[str, int]:
    """Render the DOCX with LibreOffice and read which page each heading lands on."""
    import subprocess
    import tempfile

    exe = next((c for c in ("libreoffice", "soffice") if shutil.which(c)), None)
    if not exe:
        return {}
    outdir = Path(tempfile.mkdtemp(prefix="handbook-pages-"))
    try:
        subprocess.run(
            [exe, "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(docx_path)],
            check=True, capture_output=True, timeout=300,
        )
    except Exception:
        return {}
    pdf = outdir / (docx_path.stem + ".pdf")
    if not pdf.exists():
        return {}

    norm = lambda t: re.sub(r"\s+", " ", t).strip().lower()
    wanted = {norm(t): t for _, t in entries}
    found: dict[str, int] = {}
    page = 1
    try:
        while page < 400:
            text = subprocess.run(
                ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
                capture_output=True, text=True, timeout=60,
            ).stdout
            if not text:
                break
            lines = {norm(line) for line in text.splitlines() if line.strip()}
            for key, title in list(wanted.items()):
                # The contents page also lists every title, followed by a page
                # number. A body heading is the whole line, so match exactly.
                if key in lines:
                    found[title] = page
                    del wanted[key]
            page += 1
    except Exception:
        return found
    return found


def build_docx(meta: dict, body: str, pages: dict[str, int] | None = None) -> Path:
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Inter"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string("3B3E36")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(8)

    for name, size, color in (("Heading 1", 24, "151713"), ("Heading 2", 15, "151713"),
                              ("Heading 3", 11, "151713")):
        st = doc.styles[name]
        st.font.name = "Georgia"
        st.font.size = Pt(size)
        st.font.bold = name != "Heading 1"
        st.font.color.rgb = RGBColor.from_string(color)
        st.paragraph_format.space_before = Pt(0 if name == "Heading 1" else 18)
        st.paragraph_format.space_after = Pt(10 if name == "Heading 1" else 6)
        st.paragraph_format.keep_with_next = True

    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.1))
    sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
    page_number_footer(sec)

    # ---- cover ---------------------------------------------------------
    cover = doc.add_paragraph()
    cover.paragraph_format.space_before = Pt(90)
    run = cover.add_run(meta.get("title", "Faces of Kenya"))
    run.font.name = "Georgia"
    run.font.size = Pt(46)
    run.font.color.rgb = RGBColor.from_string("151713")

    sub = doc.add_paragraph()
    sub.paragraph_format.space_before = Pt(10)
    run = sub.add_run(meta.get("subtitle", ""))
    run.font.name = "Georgia"
    run.font.size = Pt(17)
    run.font.color.rgb = RGBColor.from_string("C4512B")

    rule = doc.add_paragraph()
    rule.paragraph_format.space_before = Pt(16)
    run = rule.add_run("—" * 12 + "  " + meta.get("edition", ""))
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string("7C7C6E")

    stand = doc.add_paragraph()
    stand.paragraph_format.space_before = Pt(26)
    run = stand.add_run(meta.get("standfirst", ""))
    run.font.name = "Inter"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor.from_string("3B3E36")

    meta_par = doc.add_paragraph()
    meta_par.paragraph_format.space_before = Pt(120)
    run = meta_par.add_run(
        f"{meta.get('author', '')}   ·   {meta.get('date', '')}"
    )
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor.from_string("7C7C6E")
    doc.add_page_break()

    # ---- contents ------------------------------------------------------
    kicker = doc.add_paragraph()
    run = kicker.add_run("CONTENTS")
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string("C4512B")
    add_toc(doc, heading_entries(body), pages or {})
    doc.add_page_break()

    # ---- body ----------------------------------------------------------
    lines = body.splitlines()
    i = 0
    last_kind = None
    ol_counter = 0
    while i < len(lines):
        kind_before = last_kind
        last_kind = None
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            code: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.4)
            par.paragraph_format.space_before = Pt(4)
            par.paragraph_format.space_after = Pt(12)
            par.paragraph_format.line_spacing = 1.15
            shade(par, "F3EEE3")
            run = par.add_run("\n".join(code))
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            title = stripped[level:].strip()
            if level == 1:
                doc.add_page_break()
            doc.add_heading(plain(title), level=min(level, 3))
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1]:
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            rows = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
            if not rows:
                continue
            table = doc.add_table(rows=len(rows), cols=len(rows[0]))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = True
            for r, row in enumerate(rows):
                for c, value in enumerate(row[: len(rows[0])]):
                    cell = table.cell(r, c)
                    cell_borders(cell)
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_after = Pt(2)
                    par.paragraph_format.line_spacing = 1.2
                    if r == 0:
                        shade(cell, "151713")
                        run = par.add_run(plain(value))
                        run.font.name = "Inter"
                        run.font.size = Pt(8.5)
                        run.font.bold = True
                        run.font.color.rgb = RGBColor.from_string("F7F2E7")
                    else:
                        add_runs(par, value, size=8.5)
                        if r % 2 == 0:
                            shade(cell, "F7F2E7")
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
            continue

        img = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img:
            alt, src = img.group(1), img.group(2)
            path = (ROOT / "docs" / src).resolve()
            if path.exists():
                doc.add_picture(str(path), width=Cm(16.6))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if alt:
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cap.add_run(alt)
                run.font.name = "Inter"
                run.font.size = Pt(8)
                run.font.italic = True
                run.font.color.rgb = RGBColor.from_string("7C7C6E")
            i += 1
            continue

        if stripped.startswith(">"):
            quote: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip().lstrip(">").strip())
                i += 1
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.5)
            par.paragraph_format.space_before = Pt(4)
            par.paragraph_format.space_after = Pt(10)
            shade(par, "FFFDF8")
            add_runs(par, " ".join(quote), size=9.5)
            continue

        if re.match(r"^[-*] ", stripped):
            while i < len(lines) and re.match(r"^[-*] ", lines[i].strip()):
                item = [lines[i].strip()[2:]]
                i += 1
                while i < len(lines) and lines[i].strip() and not re.match(
                    r"^(\d+\. |[-*] |#|```|\||>)", lines[i].strip()
                ):
                    item.append(lines[i].strip())
                    i += 1
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Cm(0.8)
                par.paragraph_format.first_line_indent = Cm(-0.45)
                par.paragraph_format.space_after = Pt(3)
                par.paragraph_format.line_spacing = 1.45
                dot = par.add_run("•  ")
                dot.font.color.rgb = RGBColor.from_string("C4512B")
                add_runs(par, " ".join(item))
                last_kind = "ul"
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and re.match(r"^[-*] ", lines[j].strip()):
                    i = j
            continue

        if re.match(r"^\d+\. ", stripped):
            if kind_before != "ol":
                ol_counter = 0
            while i < len(lines) and re.match(r"^\d+\. ", lines[i].strip()):
                ol_counter += 1
                item = [re.sub(r"^\d+\.\s+", "", lines[i].strip())]
                i += 1
                while i < len(lines) and lines[i].strip() and not re.match(
                    r"^(\d+\. |[-*] |#|```|\||>)", lines[i].strip()
                ):
                    item.append(lines[i].strip())
                    i += 1
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Cm(0.8)
                par.paragraph_format.first_line_indent = Cm(-0.8)
                par.paragraph_format.space_after = Pt(3)
                par.paragraph_format.line_spacing = 1.45
                num = par.add_run(f"{ol_counter}.  ")
                num.font.name = "Consolas"
                num.font.size = Pt(9)
                num.font.color.rgb = RGBColor.from_string("C4512B")
                add_runs(par, " ".join(item))
                last_kind = "ol"
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and re.match(r"^\d+\. ", lines[j].strip()):
                    i = j
            continue

        if stripped == "---":
            par = doc.add_paragraph()
            run = par.add_run("—" * 30)
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor.from_string("D8D1C0")
            i += 1
            continue

        para: list[str] = []
        while i < len(lines) and lines[i].strip() and not re.match(
            r"^(#|```|\||>|[-*] |\d+\. |!\[|---)", lines[i].strip()
        ):
            para.append(lines[i].strip())
            i += 1
        if para:
            par = doc.add_paragraph()
            par.paragraph_format.line_spacing = 1.5
            add_runs(par, " ".join(para))

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", action="store_true", help="build the PDF only")
    ap.add_argument("--docx", action="store_true", help="build the DOCX only")
    args = ap.parse_args()

    meta, body = read_source()
    if not args.docx:
        html_body, toc = render_html(body)
        out = build_pdf(meta, html_body, toc)
        print(f"wrote {out.relative_to(ROOT)}  ({len(toc)} headings)")
    if not args.pdf:
        out = build_docx(meta, body)
        pages = measure_pages(out, heading_entries(body))
        if pages:
            out = build_docx(meta, body, pages)
            print(f"wrote {out.relative_to(ROOT)}  ({len(pages)} contents entries numbered)")
        else:
            print(f"wrote {out.relative_to(ROOT)}  (live contents field)")


if __name__ == "__main__":
    main()
