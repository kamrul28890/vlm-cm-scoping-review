# -*- coding: utf-8 -*-
"""Figure 6 (v2) - compact Sankey (paradigm -> country -> primary application) as a
native, editable PowerPoint slide, exported to PNG through PowerPoint itself
(scripts/pptx_to_png.py). Visual language follows Figures 1 and 2 v2.

make_sankey_figure.py (v1, matplotlib) is kept unchanged. This version drops the in-image
title and subtitle (the caption already carries them), moves paradigm labels outside the
ribbons, puts every label on one line, and spreads each column over one shared height.
Taxonomy, data loading and the cross-checks against core_stats.json are copied verbatim
from make_sankey_figure.py. Ribbons are freeform shapes (cubic Beziers sampled to lines).
Writes 08-manuscript/figures/fig_sankey_paradigm_geography_application_v2.pptx and .png.
"""
import csv, json, os, sys, colorsys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(REPO, "04-extraction", "extractions_merged.csv")
STATS = os.path.join(REPO, "07-analysis", "framework", "core_stats.json")
FIGDIR = os.path.join(REPO, "08-manuscript", "figures")
OUT_PNG = os.path.join(FIGDIR, "fig_sankey_paradigm_geography_application.png")
OUT_PDF = os.path.join(FIGDIR, "fig_sankey_paradigm_geography_application.pdf")
OUT_CSV = os.path.join(FIGDIR, "fig_sankey_flow_counts.csv")

# ----------------------------------------------------------------- taxonomy
PARADIGM_ORDER = ["C", "B1", "A", "B2"]          # drawn largest-first
PARADIGM_NAME = {
    "A": "A | Zero-/few-shot VLM",
    "B1": "B1 | Fine-tuned VLM",
    "B2": "B2 | Bespoke from scratch",
    "C": "C | Hybrid/agentic",
}
# Condensed from the Table 2 definitions in the manuscript.
PARADIGM_GLOSS = {
    "A": "prompting or few-shot inference, no parameter updates",
    "B1": "pretrained VLM adapted to construction data",
    "B2": "task-specific model, no foundation-model backbone",
    "C": "perception plus retrieval, knowledge graphs or planning",
}
PARADIGM_COLOR = {"A": "#2A78D6", "B1": "#EB6834", "B2": "#1BAF7A", "C": "#4A3AA7"}

REGION_ORDER = ["East Asia", "North America", "Europe", "South Asia",
                "West Asia", "Oceania"]
REGION_COLOR = {
    "East Asia": "#3B7392", "North America": "#3F8F62", "Europe": "#6E7FD6",
    "South Asia": "#D4832F", "West Asia": "#C25F74", "Oceania": "#3F9BA8",
}


def shade(hex_colour, t):
    """Lighten a hex colour toward white; t = 0 keeps it, t = 1 is near-white."""
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, l + t * (0.88 - l), sat)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))
COUNTRY_TO_REGION = {
    "China": "East Asia", "China (Hong Kong)": "East Asia",
    "South Korea": "East Asia", "Taiwan": "East Asia", "Japan": "East Asia",
    "United States": "North America", "Canada": "North America",
    "Germany": "Europe", "Italy": "Europe", "Croatia": "Europe",
    "Finland": "Europe", "Sri Lanka": "South Asia", "Pakistan": "South Asia",
    "India": "South Asia", "Australia": "Oceania", "Israel": "West Asia",
    "Turkey": "West Asia",
}
COUNTRY_SHORT = {"China (Hong Kong)": "Hong Kong", "United States": "USA"}
APP_ORDER = ["safety", "progress", "quality", "equipment", "documentation",
             "productivity", "inspection", "sustainability"]
# one hue per application domain, so the right-hand column is not a grey block
APP_COLOR = {
    "safety": "#B5524B", "progress": "#D18A3C", "quality": "#4C8C5A",
    "equipment": "#3E7CA6", "documentation": "#7A6BA8", "productivity": "#C97BA0",
    "inspection": "#4F9E96", "sustainability": "#87963C",
}

# ----------------------------------------------------------------- load
with open(SOURCE, encoding="utf-8-sig", newline="") as fh:
    rows_all = list(csv.DictReader(fh))

rows = []
for r in rows_all:
    if r["tier"].strip().lower() != "core":
        continue
    country = r["country"].strip()
    if country not in COUNTRY_TO_REGION:
        raise SystemExit(f"unmapped country for {r['screen_id']}: {country!r}")
    rows.append({
        "paradigm": r["architecture_paradigm"].strip(),
        "country": country,
        "region": COUNTRY_TO_REGION[country],
        "app": r["application_domain"].split(";", 1)[0].strip().lower(),
    })

TOTAL = len(rows)
par_n = Counter(r["paradigm"] for r in rows)
cty_n = Counter(r["country"] for r in rows)
app_n = Counter(r["app"] for r in rows)
reg_n = Counter(r["region"] for r in rows)

# Countries grouped by region (regions largest-first, countries largest-first
# inside each) so the regional blocks stay together and ribbons cross less.
COUNTRY_ORDER = []
for g in sorted(REGION_ORDER, key=lambda g: -reg_n[g]):
    COUNTRY_ORDER += [c for c, _ in sorted(
        ((c, n) for c, n in cty_n.items() if COUNTRY_TO_REGION[c] == g),
        key=lambda kv: (-kv[1], kv[0]))]
COUNTRY_COLOR = {}
for g in REGION_ORDER:
    cs = [c for c in COUNTRY_ORDER if COUNTRY_TO_REGION[c] == g]
    for i, c in enumerate(cs):
        t = 0.0 if len(cs) == 1 else 0.45 * i / (len(cs) - 1)
        COUNTRY_COLOR[c] = shade(REGION_COLOR[g], t)

S = json.load(open(STATS, encoding="utf-8"))
assert TOTAL == S["N"] == 90, (TOTAL, S["N"])
assert dict(par_n) == S["paradigm"], (dict(par_n), S["paradigm"])
assert dict(app_n) == S["app"], (dict(app_n), S["app"])
assert sum(cty_n.values()) == TOTAL
assert len(COUNTRY_ORDER) == len(cty_n) == 17, len(COUNTRY_ORDER)
assert set(par_n) == set(PARADIGM_ORDER) and set(app_n) == set(APP_ORDER)


def pct(n):
    return f"{100 * n / TOTAL:.1f}%"


def cname(c):
    return COUNTRY_SHORT.get(c, c)


sys.path.insert(0, os.path.join(REPO, "scripts"))
from pptx_to_png import export

OUT = os.path.join(FIGDIR, "fig_sankey_paradigm_geography_application_v2")
PARADIGM_LABEL = {"A": "Zero / few-shot VLM", "B1": "Fine-tuned VLM",
                  "B2": "Bespoke, from scratch", "C": "Hybrid / agentic"}
INK, MUT, RULE = "1B1E24", "5B6270", "D5DAE3"
FONT, FONT_SB = "Segoe UI", "Segoe UI Semibold"

# ----------------------------------------------------------------- text ruler
_mfig = plt.figure(); _rend = _mfig.canvas.get_renderer()
plt.rcParams["font.sans-serif"] = ["Segoe UI Semibold", "Segoe UI", "Arial"]


def text_w(s, fs):
    t = _mfig.text(0, 0, s, fontsize=fs)
    w = t.get_window_extent(_rend).width / _mfig.dpi
    t.remove()
    return w * 1.06          # PowerPoint shapes Segoe slightly wider than matplotlib


# ----------------------------------------------------------------- geometry (inches)
W = 6.47
U = 0.028                    # inches per study
PAD = 0.035                  # minimum gap between nodes
LINE = 0.118                 # minimum centre distance for two one-line labels
NODE_W = 0.07
TOP, BOT = 0.30, 0.10        # column-header strip, bottom margin
COL_X = [1.42, 3.20, 5.00]
FS_LAB, FS_NUM, FS_HEAD = 6.6, 6.6, 5.8

columns = [
    [(p, par_n[p]) for p in PARADIGM_ORDER],
    [(c, cty_n[c]) for c in COUNTRY_ORDER],
    [(a, app_n[a]) for a in APP_ORDER],
]
LABEL_H = [0.25, LINE, LINE]          # paradigm labels are two lines


def stack(col, ci):
    ys, y, prev = [], 0.0, None
    for key, val in col:
        h = val * U
        if prev is not None:
            pc, ph = prev
            centre = max(pc + ph / 2 + PAD + h / 2, pc + LABEL_H[ci])
            y = centre - h / 2
        ys.append([y, h])
        prev = (y + h / 2, h)
        y += h
    return ys


stacks = [stack(col, ci) for ci, col in enumerate(columns)]
FLOW_H = max(s[-1][0] + s[-1][1] for s in stacks)
pos = {}
for ci, (col, s) in enumerate(zip(columns, stacks)):
    # spread shorter columns over the same height so all three align top and bottom
    extra = (FLOW_H - (s[-1][0] + s[-1][1])) / (len(s) - 1)
    for i, ((key, _), (y, h)) in enumerate(zip(col, s)):
        pos[(ci, key)] = (TOP + y + i * extra, h)
H = TOP + FLOW_H + BOT

links = []
for p in PARADIGM_ORDER:
    for c in COUNTRY_ORDER:
        n = sum(1 for r in rows if r["paradigm"] == p and r["country"] == c)
        if n:
            links.append((0, p, c, n))
for c in COUNTRY_ORDER:
    for a in APP_ORDER:
        n = sum(1 for r in rows if r["country"] == c and r["app"] == a)
        if n:
            links.append((1, c, a, n))
for ci in (0, 1):
    assert sum(n for cc, _, _, n in links if cc == ci) == TOTAL, ci

# ----------------------------------------------------------------- pptx helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
EMU = 914400


def hexs(c):
    return c.lstrip("#").upper()


def set_alpha(shape, alpha):
    clr = shape.fill._xPr.find(qn("a:solidFill"))[0]
    clr.append(clr.makeelement(qn("a:alpha"), {"val": str(int(alpha * 100000))}))


def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, alpha=None, r=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if r is not None:
        s.adjustments[0] = min(0.5, r / min(w, h))
    s.shadow.inherit = False
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(hexs(fill))
    s.line.fill.background()
    if alpha is not None:
        set_alpha(s, alpha)
    return s


def text(x, y, w, h, runs, align=PP_ALIGN.LEFT):
    """runs: list of (text, size, colour, semibold); one line, no wrap."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = align
    for s, fs, colr, sb in runs:
        r = p.add_run(); r.text = s
        r.font.size = Pt(fs); r.font.name = FONT_SB if sb else FONT
        r.font.color.rgb = RGBColor.from_string(hexs(colr))
    return tb


def ribbon(x0, y0, x1, y1, h, colour, alpha=0.40, steps=28):
    xm = (x0 + x1) / 2

    def bez(t, ya, yb):        # cubic with horizontal tangents at both ends
        mt = 1 - t
        bx = mt**3 * x0 + 3 * mt**2 * t * xm + 3 * mt * t**2 * xm + t**3 * x1
        by = (mt**3 + 3 * mt**2 * t) * ya + (3 * mt * t**2 + t**3) * yb
        return bx, by
    top = [bez(i / steps, y0, y1) for i in range(steps + 1)]
    bot = [bez(i / steps, y0 + h, y1 + h) for i in range(steps, -1, -1)]
    pts = [(x * EMU, y * EMU) for x, y in top + bot]   # freeform rounds local units to int: use EMU
    fb = slide.shapes.build_freeform(*pts[0], scale=1.0)
    fb.add_line_segments(pts[1:], close=True)
    s = fb.convert_to_shape()
    s.shadow.inherit = False
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(hexs(colour))
    set_alpha(s, alpha)
    s.line.fill.background()


# ----------------------------------------------------------------- column headers
for x, ha, s in [(0.05, PP_ALIGN.LEFT, f"ARCHITECTURE PARADIGM  ·  {TOTAL} STUDIES"),
                 (COL_X[1], PP_ALIGN.LEFT, "COUNTRY"),
                 (COL_X[2], PP_ALIGN.LEFT, "PRIMARY APPLICATION")]:
    text(x, 0.04, 2.0, 0.16, [(s, FS_HEAD, MUT, True)], align=ha)
rect(0.05, 0.225, W - 0.10, 0.008, RULE)

# ----------------------------------------------------------------- ribbons (drawn first, under nodes)
out_off, in_off = defaultdict(float), defaultdict(float)
for ci, src, dst, n in links:
    h = n * U
    y0 = pos[(ci, src)][0] + out_off[(ci, src)]
    y1 = pos[(ci + 1, dst)][0] + in_off[(ci + 1, dst)]
    out_off[(ci, src)] += h; in_off[(ci + 1, dst)] += h
    colour = PARADIGM_COLOR[src] if ci == 0 else COUNTRY_COLOR[src]
    ribbon(COL_X[ci] + NODE_W, y0, COL_X[ci + 1], y1, h, colour)

# ----------------------------------------------------------------- nodes + labels
for ci, col in enumerate(columns):
    for key, val in col:
        y, h = pos[(ci, key)]
        c = (PARADIGM_COLOR[key] if ci == 0 else COUNTRY_COLOR[key] if ci == 1 else APP_COLOR[key])
        rect(COL_X[ci], y, NODE_W, h, c)
        cy = y + h / 2
        if ci == 0:     # outside the ribbons, right-aligned to the bar
            text(0.05, cy - 0.125, COL_X[0] - 0.13, 0.13,
                 [(f"{key}  ", FS_LAB + 0.4, c, True), (PARADIGM_LABEL[key], FS_LAB, INK, True)],
                 align=PP_ALIGN.RIGHT)
            text(0.05, cy, COL_X[0] - 0.13, 0.12,
                 [(f"{val}  ", FS_NUM, c, True), (pct(val), FS_NUM - 0.4, MUT, False)],
                 align=PP_ALIGN.RIGHT)
        elif ci == 1:   # over the ribbons, on a translucent white chip
            nm, cnt = cname(key), str(val)
            lw = text_w(nm + "  " + cnt, FS_LAB)
            lx = COL_X[1] + NODE_W + 0.04
            rect(lx - 0.025, cy - 0.052, lw + 0.05, 0.104, "FFFFFF",
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, alpha=0.82, r=0.03)
            text(lx, cy - 0.06, lw + 0.1, 0.12,
                 [(nm + "  ", FS_LAB, INK, True), (cnt, FS_NUM, REGION_COLOR[COUNTRY_TO_REGION[key]], True)])
        else:
            text(COL_X[2] + NODE_W + 0.06, cy - 0.06, W - COL_X[2] - NODE_W - 0.1, 0.12,
                 [(key.title() + "  ", FS_LAB, INK, True), (f"{val}  ", FS_NUM, c, True),
                  (pct(val), FS_NUM - 0.4, MUT, False)])

plt.close(_mfig)
prs.save(OUT + ".pptx")
export(OUT + ".pptx", OUT + ".png", 600)
print(f"wrote {OUT}.pptx  ({W:.2f} x {H:.2f} in, {len(links)} ribbons)")
