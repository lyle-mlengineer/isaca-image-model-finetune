"""Visual system for the deck: palette, typography, and print CSS."""
from __future__ import annotations

import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "assets" / "fonts"

INK = "#151713"
INK_SOFT = "#3B3E36"
MUTED = "#7C7C6E"
BONE = "#F7F2E7"
PAPER = "#FFFDF8"
TERRA = "#C4512B"
OCHRE = "#D99A2B"
JADE = "#1F6B58"
CLAY = "#8C3B2E"
LINE = "#D8D1C0"
DARK = "#101310"


def _font_face(family: str, slug: str, weights: list[int]) -> str:
    out = []
    for w in weights:
        path = FONT_DIR / "static" / f"{slug}-{w}.ttf"
        data = path.read_bytes()
        b64 = base64.b64encode(data).decode()
        out.append(
            f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{w};"
            f"font-display:block;src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
        )
    return "\n".join(out)


FONTS = "\n".join(
    [
        _font_face("Inter", "inter", [300, 400, 500, 600, 700]),
        _font_face("Fraunces", "fraunces", [300, 400, 500, 600, 700]),
        _font_face("JetBrains Mono", "jetbrains", [400, 500, 600]),
    ]
)

GRAIN = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E"
    "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3'/%3E"
    "%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E\")"
)

CSS = f"""
{FONTS}

:root {{
  --ink:{INK}; --ink-soft:{INK_SOFT}; --muted:{MUTED}; --bone:{BONE};
  --paper:{PAPER}; --terra:{TERRA}; --ochre:{OCHRE}; --jade:{JADE};
  --clay:{CLAY}; --line:{LINE}; --dark:{DARK};
}}

* {{ box-sizing:border-box; }}
html,body {{ margin:0; padding:0; }}
body {{
  background:#1b1d19; color:var(--ink);
  font-family:'Inter',system-ui,sans-serif;
  -webkit-font-smoothing:antialiased; text-rendering:geometricPrecision;
}}
.slide {{
  position:relative; width:1280px; height:720px; overflow:hidden;
  background:var(--bone); color:var(--ink);
  page-break-after:always; break-after:page;
}}
.slide:last-child {{ page-break-after:auto; break-after:auto; }}
.slide.dark {{ background:var(--dark); color:var(--bone); }}
.slide.paper {{ background:var(--paper); }}
/* no full-page grain: feTurbulence rasterises into a huge vector pattern in Chrome's PDF */

@media screen {{
  body {{ padding:36px 0 60px; display:flex; flex-direction:column; gap:34px; align-items:center; }}
  .slide {{ box-shadow:0 24px 70px rgba(0,0,0,.45); }}
}}
@media print {{
  @page {{ size:1280px 720px; margin:0; }}
  body {{ background:#fff; }}
  .slide {{ box-shadow:none; }}
}}

/* ---------- shared chrome ---------- */
.rail {{
  position:absolute; top:38px; left:64px; right:64px; display:flex;
  align-items:center; justify-content:space-between;
  font-family:'JetBrains Mono',monospace; font-size:10.5px; letter-spacing:.16em;
  text-transform:uppercase; color:var(--muted);
}}
.dark .rail {{ color:rgba(247,242,231,.55); }}
.rail .l {{ display:flex; align-items:center; gap:12px; }}
.rail .dot {{ width:6px; height:6px; border-radius:50%; background:var(--terra); }}
.rail .r {{ display:flex; align-items:center; gap:14px; }}
.rule {{ position:absolute; top:64px; left:64px; right:64px; height:1px; background:var(--line); }}
.dark .rule {{ background:rgba(247,242,231,.16); }}

.foot {{
  position:absolute; bottom:30px; left:64px; right:64px; display:flex;
  justify-content:space-between; align-items:center;
  font-family:'JetBrains Mono',monospace; font-size:9.5px; letter-spacing:.14em;
  text-transform:uppercase; color:#9a978a;
}}
.dark .foot {{ color:rgba(247,242,231,.4); }}

.kicker {{
  font-family:'JetBrains Mono',monospace; font-size:11px; letter-spacing:.2em;
  text-transform:uppercase; color:var(--terra); margin-bottom:18px;
  display:flex; align-items:center; gap:10px;
}}
.kicker::before {{ content:''; width:22px; height:1px; background:var(--terra); }}
.dark .kicker {{ color:var(--ochre); }}
.dark .kicker::before {{ background:var(--ochre); }}

h1.title {{
  font-family:'Fraunces',Georgia,serif; font-weight:500; font-size:46px; line-height:1.06;
  letter-spacing:-.015em; margin:0 0 16px; color:var(--ink);
}}
.dark h1.title {{ color:var(--bone); }}
.deck {{ font-size:16.5px; line-height:1.55; color:var(--ink-soft); max-width:820px; margin:0; }}
.dark .deck {{ color:rgba(247,242,231,.72); }}
.serif {{ font-family:'Fraunces',Georgia,serif; }}
.mono {{ font-family:'JetBrains Mono',monospace; }}
.terra {{ color:var(--terra); }}
.ochre {{ color:var(--ochre); }}
.jade {{ color:var(--jade); }}

.content {{ position:absolute; top:108px; left:64px; right:64px; bottom:66px; }}
.content.center {{ display:flex; flex-direction:column; justify-content:center; }}

/* ---------- cover ---------- */
.cover {{ background:var(--dark); color:var(--bone); }}
.cover .grainline, .end .grainline {{
  position:absolute; inset:0;
  background:
    radial-gradient(900px 520px at 78% 18%, rgba(196,81,43,.20), transparent 60%),
    radial-gradient(700px 500px at 8% 92%, rgba(31,107,88,.22), transparent 65%);
}}
.cover .frame, .end .frame {{ position:absolute; inset:26px; border:1px solid rgba(247,242,231,.14); }}
.cover .wrap {{ position:absolute; left:82px; top:92px; width:760px; }}
.cover .eyebrow {{
  font-family:'JetBrains Mono',monospace; font-size:11px; letter-spacing:.26em;
  text-transform:uppercase; color:var(--ochre); margin-bottom:28px;
}}
.cover h1 {{
  font-family:'Fraunces',Georgia,serif; font-weight:400; font-size:104px; line-height:.92;
  letter-spacing:-.035em; margin:0;
}}
.cover h1 em {{ font-style:italic; color:var(--ochre); }}
.cover .sub {{
  margin-top:26px; font-size:21px; line-height:1.45; color:rgba(247,242,231,.78);
  max-width:620px; font-weight:300;
}}
.cover .meta {{
  position:absolute; left:82px; bottom:74px; display:flex; gap:44px;
  font-family:'JetBrains Mono',monospace; font-size:10px; letter-spacing:.12em;
  text-transform:uppercase; color:rgba(247,242,231,.55);
}}
.cover .meta b {{ display:block; color:var(--bone); font-weight:500; margin-top:7px; letter-spacing:.04em; text-transform:none; font-size:12px; }}
.cover .faces {{ position:absolute; right:78px; top:86px; width:322px; }}
.cover .faces .col {{ display:flex; gap:12px; }}
.cover .faces img {{
  width:100%; height:150px; object-fit:cover; border-radius:3px;
  filter:grayscale(.15) contrast(1.02);
}}
.cover .faces .cap {{
  margin-top:14px; font-family:'JetBrains Mono',monospace; font-size:9px;
  letter-spacing:.1em; color:rgba(247,242,231,.4); text-transform:uppercase;
}}

/* ---------- section ---------- */
.section {{ background:var(--dark); color:var(--bone); }}
.section .num {{
  position:absolute; right:58px; top:44px; font-family:'Fraunces',Georgia,serif;
  font-size:300px; line-height:.8; font-weight:300; letter-spacing:-.06em;
  color:transparent; -webkit-text-stroke:1px rgba(247,242,231,.22);
}}
.section .wrap {{ position:absolute; left:82px; top:170px; width:760px; }}
.section .kicker {{ color:var(--ochre); }}
.section h1 {{ font-family:'Fraunces',Georgia,serif; font-weight:400; font-size:76px; line-height:.98; letter-spacing:-.03em; margin:0; }}
.section h1 em {{ font-style:italic; color:var(--ochre); }}
.section .blurb {{ margin-top:24px; font-size:19px; line-height:1.5; color:rgba(247,242,231,.72); max-width:600px; font-weight:300; }}
.section .points {{ position:absolute; left:82px; bottom:86px; display:flex; gap:34px; }}
.section .points div {{ font-size:12px; color:rgba(247,242,231,.62); max-width:190px; line-height:1.45; }}
.section .points b {{ display:block; font-family:'JetBrains Mono',monospace; font-size:10px; color:var(--ochre); letter-spacing:.14em; margin-bottom:7px; }}
.section .dots {{ position:absolute; right:82px; bottom:82px; display:flex; gap:8px; }}
.section .dots i {{ width:7px; height:7px; border-radius:50%; background:rgba(247,242,231,.18); }}
.section .dots i.on {{ background:var(--ochre); }}

/* ---------- bullets ---------- */
.bullets {{ display:flex; flex-direction:column; gap:24px; margin-top:4px; }}
.bullets .b {{ display:grid; grid-template-columns:34px 1fr; gap:16px; align-items:start; }}
.bullets .b .n {{
  font-family:'JetBrains Mono',monospace; font-size:10px; letter-spacing:.1em;
  color:var(--terra); padding-top:5px;
}}
.bullets .b p {{ margin:0; font-size:18.5px; line-height:1.5; color:var(--ink-soft); }}
.bullets .b p b {{ color:var(--ink); font-weight:600; }}
.bullets.compact {{ gap:16px; }}
.bullets.compact .b p {{ font-size:16.5px; }}

/* ---------- cards ---------- */
.cards {{ display:grid; gap:16px; margin-top:8px; }}
.cards.c2 {{ grid-template-columns:1fr 1fr; }}
.cards.c3 {{ grid-template-columns:repeat(3,1fr); }}
.cards.c4 {{ grid-template-columns:repeat(4,1fr); }}
.card {{
  border:1px solid var(--line); background:rgba(255,253,248,.55);
  padding:22px 22px 20px; border-radius:3px; position:relative; min-height:156px;
}}
.card .n {{
  font-family:'JetBrains Mono',monospace; font-size:10px; letter-spacing:.14em;
  color:var(--terra); margin-bottom:16px;
}}
.card h3 {{ font-family:'Fraunces',Georgia,serif; font-size:22px; font-weight:500; margin:0 0 9px; line-height:1.15; }}
.card p {{ margin:0; font-size:14px; line-height:1.55; color:var(--ink-soft); }}
.card.accent {{ background:var(--dark); color:var(--bone); border-color:var(--dark); }}
.card.accent p {{ color:rgba(247,242,231,.7); }}
.card.accent .n {{ color:var(--ochre); }}
.card.fill {{ background:#EFE7D7; }}

/* ---------- stats ---------- */
.stats {{ display:grid; gap:0; margin-top:6px; border-top:1px solid var(--line); }}
.stats.c3 {{ grid-template-columns:repeat(3,1fr); }}
.stats.c4 {{ grid-template-columns:repeat(4,1fr); }}
.stat {{ padding:26px 24px 22px 0; border-right:1px solid var(--line); }}
.stat:last-child {{ border-right:none; }}
.stat .v {{ font-family:'Fraunces',Georgia,serif; font-size:60px; line-height:.95; font-weight:400; letter-spacing:-.03em; }}
.stat .v small {{ font-size:24px; letter-spacing:0; color:var(--muted); }}
.stat .l {{ margin-top:10px; font-size:13px; font-weight:600; }}
.stat .s {{ margin-top:4px; font-size:11.5px; color:var(--muted); line-height:1.4; }}

/* ---------- tables ---------- */
table.t {{ width:100%; border-collapse:collapse; margin-top:6px; }}
table.t th {{
  text-align:left; font-family:'JetBrains Mono',monospace; font-size:9.5px;
  letter-spacing:.12em; text-transform:uppercase; color:var(--muted);
  padding:0 12px 10px 0; border-bottom:1px solid var(--ink); font-weight:500;
}}
table.t td {{
  padding:14px 12px 14px 0; border-bottom:1px solid var(--line);
  font-size:15px; color:var(--ink-soft); vertical-align:top;
}}
table.t.compact td {{ padding:8.5px 12px 8.5px 0; font-size:14px; }}
table.t.compact th {{ padding-bottom:8px; }}
table.t td:first-child {{ color:var(--ink); font-weight:600; }}
table.t td.num {{ font-family:'JetBrains Mono',monospace; font-size:12.5px; }}
table.t tr.hl td {{ background:rgba(196,81,43,.07); }}
table.t td .ok {{ color:var(--jade); font-weight:600; }}
table.t td .no {{ color:var(--terra); font-weight:600; }}
table.t td .mid {{ color:var(--ochre); font-weight:600; }}

/* ---------- code ---------- */
.code {{
  background:#151814; color:#EDE7D8; border-radius:4px; padding:22px 26px;
  font-family:'JetBrains Mono',monospace; font-size:12.5px; line-height:1.72;
  white-space:pre; overflow:hidden; border:1px solid #2a2e27;
}}
.code .c {{ color:#8FA08B; }}
.code .k {{ color:#E3A33B; }}
.code .s {{ color:#D98B6A; }}
.code .p {{ color:#7FB3A4; }}
.code .dim {{ color:#6f7568; }}
.caption {{ margin-top:12px; font-size:11.5px; color:var(--muted); font-family:'JetBrains Mono',monospace; letter-spacing:.02em; }}

/* ---------- figure ---------- */
.fig {{ display:flex; align-items:center; justify-content:center; }}
.fig svg {{ max-width:100%; height:auto; }}
.figcap {{ margin-top:10px; font-size:11px; color:var(--muted); line-height:1.45; }}
.figcap b {{ color:var(--ink); font-weight:600; }}

/* ---------- image grid ---------- */
.grid {{ display:grid; gap:9px; }}
.grid img {{ width:100%; height:100%; object-fit:cover; border-radius:2px; display:block; }}
.grid .cell {{ position:relative; overflow:hidden; background:#ddd6c6; }}
.grid .cell span {{
  position:absolute; left:6px; bottom:5px; font-family:'JetBrains Mono',monospace;
  font-size:8px; color:#fff; text-shadow:0 1px 3px rgba(0,0,0,.7); letter-spacing:.06em;
}}

/* ---------- quote ---------- */
.quote {{ font-family:'Fraunces',Georgia,serif; font-size:44px; line-height:1.18; font-weight:400; letter-spacing:-.02em; max-width:900px; }}
.quote em {{ font-style:italic; color:var(--terra); }}
.attr {{ margin-top:26px; font-family:'JetBrains Mono',monospace; font-size:10.5px; letter-spacing:.16em; text-transform:uppercase; color:var(--muted); }}

/* ---------- steps ---------- */
.steps {{ display:flex; gap:12px; margin-top:10px; align-items:stretch; }}
.step {{ flex:1; padding:22px 18px 20px; border:1px solid var(--line); border-top:2px solid var(--terra); background:rgba(255,253,248,.55); min-height:206px; position:relative; }}
.step.on {{ border-top-color:var(--terra); }}
.step .n {{ font-family:'Fraunces',serif; font-size:30px; color:var(--terra); letter-spacing:-.02em; line-height:1; }}
.step h4 {{ font-size:15px; margin:18px 0 8px; font-weight:600; }}
.step p {{ margin:0; font-size:11.5px; line-height:1.5; color:var(--muted); }}

/* ---------- misc ---------- */
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:44px; align-items:start; }}
.two.wide {{ grid-template-columns:.88fr 1.12fr; gap:34px; }}
.two.narrow {{ grid-template-columns:.85fr 1.15fr; }}
.callout {{
  border-left:3px solid var(--terra); background:rgba(196,81,43,.06);
  padding:18px 20px; font-size:14px; line-height:1.55; color:var(--ink-soft);
}}
.callout b {{ color:var(--ink); }}
.tag {{
  display:inline-block; font-family:'JetBrains Mono',monospace; font-size:9px;
  letter-spacing:.12em; text-transform:uppercase; border:1px solid var(--line);
  padding:4px 8px; border-radius:20px; color:var(--muted); margin-right:6px;
}}
.dark .tag {{ border-color:rgba(247,242,231,.25); color:rgba(247,242,231,.6); }}
.bigidea {{
  font-family:'Fraunces',Georgia,serif; font-size:30px; line-height:1.2;
  letter-spacing:-.015em; color:var(--ink);
}}
.dark .bigidea {{ color:var(--bone); }}
.bigidea em {{ font-style:italic; color:var(--terra); }}
.dark .bigidea em {{ color:var(--ochre); }}
"""


def standalone_html(body: str, extra_css: str = "") -> str:
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Faces of Kenya — Fine-tuning an image model</title>
<style>{CSS}{extra_css}</style></head><body>{body}</body></html>"""
