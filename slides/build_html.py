"""Render the deck to a print-ready HTML file (and a speaker-notes markdown)."""
from __future__ import annotations

import html
import pathlib
import re

import content
import figures
from theme import standalone_html

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "slides" / "deck.html"
NOTES = ROOT / "docs" / "speaker-notes.md"


def fig(name: str) -> str:
    return figures.get(name)


def header(s: dict, idx: int, total: int, section: str = "") -> str:
    label = section or s.get("kicker", "")
    return f"""
    <div class="rail">
      <div class="l"><span class="dot"></span></div>
      <div class="r"><span>{idx:02d} / {total:02d}</span></div>
    </div>
    <div class="rule"></div>
    """


def footer(s: dict) -> str:
    return """
    <div class="foot">
      <span>Faces of Kenya · fine-tuning an image model</span>
      <span>2026</span>
    </div>
    """


def render_cover(s: dict) -> str:
    faces = s["images"]
    rows = "".join(
        '<div class="row">' + "".join(f'<img src="{f}" alt="">' for f in faces[i : i + 2]) + "</div>"
        for i in range(0, len(faces), 2)
    )
    meta = "".join(f"<div>{html.escape(k)}<b>{html.escape(v)}</b></div>" for k, v in s["meta"])
    title = "<br>".join(s["title"])
    return f"""
<section class="slide cover">
  <div class="grainline"></div>
  <div class="frame"></div>
  <div class="wrap">
    <div class="eyebrow">{s['eyebrow']}</div>
    <h1>{title}</h1>
    <div class="sub">{s['subtitle']}</div>
  </div>
  <div class="faces">
    {rows}
    <div class="cap">Samples from the training set<br>lyle-mlengineer/kenyan-celeb-faces</div>
  </div>
  <div class="meta">{meta}</div>
</section>"""


def render_section(s: dict, idx: int, total: int) -> str:
    points = "".join(f"<div><b>{html.escape(a)}</b>{html.escape(b)}</div>" for a, b in s["points"])
    dots = "".join(f'<i class="{"on" if i == int(s["num"]) else ""}"></i>' for i in range(1, 7))
    return f"""
<section class="slide section">
  <div class="num">{s['num']}</div>
  <div class="wrap">
    <div class="kicker">{s['kicker']}</div>
    <h1>{s['title']}</h1>
    <div class="blurb">{s['blurb']}</div>
  </div>
  <div class="points">{points}</div>
  <div class="dots">{dots}</div>
  {footer(s)}
</section>"""


def render_bullets(s: dict, idx: int, total: int, wide: bool = True) -> str:
    items = "".join(
        f'<div class="b"><div class="n">{i+1:02d}</div><p><b>{a}</b> — {b}</p></div>'
        for i, (a, b) in enumerate(s["bullets"])
    )
    figure = ""
    if s.get("figure"):
        figure = f'<div><div class="fig">{fig(s["figure"])}</div><div class="figcap">{s["figcap"]}</div></div>'
        body = f'<div class="two {"wide" if wide else ""}"><div class="bullets">{items}</div>{figure}</div>'
    else:
        body = f'<div class="bullets">{items}</div>'
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div style="margin-top:{'26px' if s.get('figure') else '34px'}">{body}</div>
  </div>
  {footer(s)}
</section>"""


def render_cards(s: dict, idx: int, total: int) -> str:
    cards = "".join(
        f'<div class="card"><div class="n">{a}</div><h3>{b}</h3><p>{c}</p></div>'
        for a, b, c in s["cards"]
    )
    big = f'<div class="bigidea" style="margin-top:26px;max-width:900px;font-size:27px">{s["bigidea"]}</div>' if s.get("bigidea") else ""
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div class="cards c{s['cols']}" style="margin-top:22px">{cards}</div>
    {big}
  </div>
  {footer(s)}
</section>"""


def render_stats(s: dict, idx: int, total: int) -> str:
    stats = "".join(
        f'<div class="stat"><div class="v">{v}<small> {u}</small></div>'
        f'<div class="l">{a}</div><div class="s">{b}</div></div>'
        for v, u, a, b in s["stats"]
    )
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content center">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div class="stats c{len(s['stats'])}" style="margin-top:46px">{stats}</div>
  </div>
  {footer(s)}
</section>"""


def render_table(s: dict, idx: int, total: int) -> str:
    head = "".join(f"<th>{h}</th>" for h in s["headers"])
    rows = ""
    for r in s["rows"]:
        cls = ' class="hl"' if r[0].startswith("SD 1.5 + LoRA") else ""
        rows += "<tr" + cls + ">" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
    note = f'<div class="figcap" style="margin-top:18px">{s["note"]}</div>' if s.get("note") else ""
    big = f'<div class="bigidea" style="margin-top:34px;max-width:940px;font-size:27px">{s["bigidea"]}</div>' if s.get("bigidea") else ""
    compact = " compact" if len(s["rows"]) > 5 else ""
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <table class="t{compact}" style="margin-top:30px"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>
    {note}
    {big}
  </div>
  {footer(s)}
</section>"""


def render_code(s: dict, idx: int, total: int) -> str:
    code = html.escape(s["code"])
    # light-touch syntax colouring
    code = re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', code)
    code = re.sub(r"(--[a-z0-9_\-]+)", r'<span class="k">\1</span>', code)
    code = re.sub(r'(&quot;[^&]*?&quot;)', r'<span class="s">\1</span>', code)
    dense = " dense" if s["code"].count("\n") > 16 else ""
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div class="code{dense}" style="margin-top:24px">{code}</div>
    <div class="caption">{s['caption']}</div>
  </div>
  {footer(s)}
</section>"""


def render_imagegrid(s: dict, idx: int, total: int) -> str:
    cells = "".join(
        f'<div class="cell" style="height:150px"><img src="{im}" alt=""></div>' for im in s["images"]
    )
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div class="grid" style="grid-template-columns:repeat({s['cols']},1fr);margin-top:26px">{cells}</div>
    <div class="figcap" style="margin-top:14px">{s['figcap']}</div>
  </div>
  {footer(s)}
</section>"""


def render_pipeline(s: dict, idx: int, total: int) -> str:
    steps = "".join(
        f'<div class="step on"><div class="n">{a}</div><h4>{b}</h4><p>{c}</p></div>'
        for a, b, c in s["steps"]
    )
    return f"""
<section class="slide">
  {header(s, idx, total)}
  <div class="content">
    <div class="kicker">{s['kicker']}</div>
    <h1 class="title">{s['title']}</h1>
    <p class="deck">{s['deck']}</p>
    <div class="steps" style="margin-top:54px">{steps}</div>
  </div>
  {footer(s)}
</section>"""


def render_quote(s: dict, idx: int, total: int) -> str:
    return f"""
<section class="slide dark">
  {header(s, idx, total, "Coda")}
  <div class="content center">
    <div class="quote">{s['quote']}</div>
    <div class="attr">{s['attr']}</div>
  </div>
  {footer(s)}
</section>"""


def render_end(s: dict, idx: int, total: int) -> str:
    links = "".join(
        f'<div><span>{a}</span><b>{b}</b></div>' for a, b in s["links"]
    )
    return f"""
<section class="slide dark end">
  <div class="grainline"></div>
  <div class="frame"></div>
  <div class="content center" style="left:82px">
    <div class="kicker">Thank you</div>
    <h1 class="title" style="font-size:132px;line-height:.9">{s['title']}</h1>
    <p class="deck" style="font-size:21px;margin-top:18px">{s['subtitle']}</p>
    <div class="links">{links}</div>
  </div>
  {footer(s)}
</section>"""


RENDERERS = {
    "cover": lambda s, i, n: render_cover(s),
    "section": render_section,
    "bullets": render_bullets,
    "twocol": render_bullets,
    "cards": render_cards,
    "stats": render_stats,
    "table": render_table,
    "code": render_code,
    "imagegrid": render_imagegrid,
    "pipeline": render_pipeline,
    "quote": render_quote,
    "end": render_end,
}

EXTRA_CSS = """
.faces .row { display:flex; gap:10px; margin-bottom:10px; }
.faces .row img { width:50%; height:138px; }
.end .links { display:flex; gap:44px; margin-top:48px; }
.end .links div { font-family:'JetBrains Mono',monospace; font-size:9px; letter-spacing:.14em; text-transform:uppercase; color:rgba(247,242,231,.45); }
.end .links b { display:block; margin-top:7px; font-family:'Inter',sans-serif; font-size:12px; letter-spacing:0; text-transform:none; color:var(--bone); font-weight:400; }
.code.dense { font-size:11px; line-height:1.58; padding:18px 22px; }
.fig svg { width:100%; height:auto; display:block; }
.two { align-items:center; }
"""


def build() -> None:
    total = len(content.SLIDES)
    body = []
    for i, s in enumerate(content.SLIDES, 1):
        body.append(RENDERERS[s["layout"]](s, i, total))
    doc = standalone_html("\n".join(body), EXTRA_CSS)
    OUT.write_text(doc, encoding="utf-8")

    # speaker notes
    lines = ["# Speaker notes — Faces of Kenya", ""]
    for i, s in enumerate(content.SLIDES, 1):
        raw = s.get("title")
        if isinstance(raw, list):
            raw = " ".join(raw)
        raw = raw or s.get("quote", "Cover")
        title = re.sub(r"<[^>]+>", "", raw).replace("\n", " ")
        lines += [f"## {i:02d}. {title}", "", s.get("notes", "").strip(), ""]
    NOTES.parent.mkdir(exist_ok=True)
    NOTES.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB) and {NOTES}")


if __name__ == "__main__":
    build()
