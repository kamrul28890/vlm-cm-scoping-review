# -*- coding: utf-8 -*-
"""Render the five distribution figures from the master table.
Single-hue magnitude bars (dataviz principle); the dashboard's validated
4-hue set for the categorical paradigm-x-year lines; sequential blues for the
heatmap. 300 dpi PNG into 08-manuscript/figures/."""
import json, glob, os, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(REPO, "08-manuscript", "figures")
os.makedirs(FIG, exist_ok=True)

# style
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10, "axes.edgecolor": "#5b6270", "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "xtick.color": "#5b6270",
    "ytick.color": "#5b6270", "text.color": "#1b1e24", "axes.labelcolor": "#1b1e24",
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})
ACCENT = "#2a6ef0"        # single-hue magnitude
INK = "#1b1e24"; MUT = "#5b6270"
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]  # dashboard's validated 4-hue set

recs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(REPO, "04-extraction/records/*.json"))]
core = [d for d in recs if d["tier"] == "core"]
def prim(d): return d["application_domain"].split(";")[0].strip()

def hbar(ax, labels, vals, total=None, color=ACCENT, valfmt=lambda v: str(v)):
    y = range(len(labels))
    ax.barh(y, vals, color=color, height=0.66, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.16)
    ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    for i, v in enumerate(vals):
        lbl = valfmt(v) + (f"  ({round(100*v/total)}%)" if total else "")
        ax.text(v + max(vals)*0.015, i, lbl, va="center", ha="left", fontsize=9, color=INK)
    ax.xaxis.grid(True, color="#e7eaef", zorder=0); ax.set_axisbelow(True)

# ---------- Fig 2 — publication year of the included (core) studies, by arm (stacked) ----------
yrs = [str(y) for y in range(2020, 2027)]
arms = [("database", "Database search", ACCENT), ("snowball", "Citation searching", "#9cc0f5"),
        ("ancestry", "Ancestry search", "#1c5cab")]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
bottom = [0] * len(yrs)
for key, lab, col in arms:
    vals = [sum(1 for d in core if d["year"] == y and d.get("source_arm") == key) for y in yrs]
    ax.bar(yrs, vals, bottom=bottom, color=col, label=lab, zorder=3, width=0.72, edgecolor="white", linewidth=1)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_ylabel("Included studies (n)"); ax.tick_params(length=0)
for i, t in enumerate(bottom):
    if t: ax.text(i, t + 0.6, str(t), ha="center", fontsize=8.5, color=INK)
ax.yaxis.grid(True, color="#e7eaef", zorder=0); ax.set_axisbelow(True)
ax.set_ylim(0, max(bottom) * 1.16)
ax.legend(frameon=False, loc="upper left", fontsize=9)
fig.savefig(os.path.join(FIG, "fig2_year.png")); plt.close(fig)

# ---------- Fig 3 — primary application domain (core) ----------
ad = collections.Counter(prim(d) for d in core).most_common()
fig, ax = plt.subplots(figsize=(6.4, 3.2))
hbar(ax, [a for a, _ in ad], [n for _, n in ad], total=len(core))
ax.set_xlabel("Included studies (n)")
fig.savefig(os.path.join(FIG, "fig3_application.png")); plt.close(fig)

# ---------- Fig 4 — paradigm distribution + paradigm x year ----------
pc = collections.Counter(d["architecture_paradigm"] for d in core)
order = [p for p, _ in pc.most_common()]  # descending, as the counts change
labels4 = {"A": "A · zero/few-shot", "B1": "B1 · fine-tuned VLM", "B2": "B2 · bespoke", "C": "C · hybrid/agentic"}
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.3), gridspec_kw={"width_ratios": [1, 1.15]})
hbar(axes[0], [labels4[p] for p in order], [pc[p] for p in order], total=len(core))
axes[0].set_xlabel("Included studies (n)"); axes[0].set_title("(a) Paradigm distribution", fontsize=10.5, loc="left", color=INK)
# paradigm x year lines
yy = list(range(2020, 2027))
for k, p in enumerate(["A", "B1", "B2", "C"]):
    series = [sum(1 for d in core if d["architecture_paradigm"] == p and d["year"] == str(y)) for y in yy]
    axes[1].plot(yy, series, marker="osD^"[k], ls=["-", "--", ":", "-."][k], ms=4, lw=2, color=CAT[k], label=p, zorder=3)  # marker and dash keep the lines apart in black and white (ASCE)
axes[1].set_title("(b) Paradigm × year", fontsize=10.5, loc="left", color=INK)
axes[1].set_xlabel("Year"); axes[1].set_ylabel("Included studies (n)")
axes[1].tick_params(length=0); axes[1].yaxis.grid(True, color="#e7eaef", zorder=0); axes[1].set_axisbelow(True)
axes[1].legend(frameon=False, fontsize=9, title="Paradigm", title_fontsize=9, loc="upper left")
axes[1].set_xticks(yy)
axes[1].yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
fig.savefig(os.path.join(FIG, "fig4_paradigm.png")); plt.close(fig)

# ---------- Fig 5 — paradigm x application heatmap ----------
PARA = ["A", "B1", "B2", "C"]
DOMS = ["safety", "progress", "equipment", "documentation", "quality", "productivity",
        "inspection", "sustainability"]
M = [[sum(1 for d in core if d["architecture_paradigm"] == p and prim(d) == dm) for dm in DOMS] for p in PARA]
fig, ax = plt.subplots(figsize=(7.6, 3.1))
import numpy as np
Mn = np.array(M); mx = Mn.max()
for i in range(len(PARA)):
    for j in range(len(DOMS)):
        v = M[i][j]
        if v == 0:
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="#f4f5f7", edgecolor="white", lw=2))
            ax.plot([j+0.32, j+0.68], [i+0.5, i+0.5], color="#eb6834", lw=1.6)  # gap dash
        else:
            t = 0.16 + 0.84*v/mx
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=plt.cm.Blues(t), edgecolor="white", lw=2))
            ax.text(j+0.5, i+0.5, str(v), ha="center", va="center",
                    color="white" if t > 0.6 else INK, fontsize=10, fontweight="bold")
ax.set_xlim(0, len(DOMS)); ax.set_ylim(0, len(PARA)); ax.invert_yaxis()
ax.set_xticks([j+0.5 for j in range(len(DOMS))]); ax.set_xticklabels(DOMS, rotation=30, ha="right")
ax.set_yticks([i+0.5 for i in range(len(PARA))]); ax.set_yticklabels(PARA)
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Empty cells (dash) = unstudied paradigm × application combinations", fontsize=9, color=MUT, loc="left", pad=8)
fig.savefig(os.path.join(FIG, "fig5_heatmap.png")); plt.close(fig)

# ---------- Fig 6 — validation setting by publication period (core) ----------
# 2020-2023 are pooled: annual counts there are 3/1/6/3, too small to read as a series.
PERIODS = [("2020–2023", {"2020", "2021", "2022", "2023"}), ("2024", {"2024"}),
           ("2025", {"2025"}), ("2026*", {"2026"})]
# ordinal by realism of the setting -> sequential ramp, light (lab) to dark (real-site)
VSET = [("lab", "Laboratory data only", "#c5d9f7"), ("controlled-field", "Controlled field or user trial", "#6ea3ee"),
        ("real-site", "Active-site data", ACCENT)]
counts = {lbl: collections.Counter(d["validation_setting"] for d in core if d["year"] in yset)
          for lbl, yset in PERIODS}
labels = [lbl for lbl, _ in PERIODS]

fig, ax = plt.subplots(figsize=(6.6, 3.0))
bottom = [0] * len(labels)
for key, legend, colr in VSET:
    vals = [counts[l][key] for l in labels]
    ax.bar(labels, vals, bottom=bottom, color=colr, width=0.6, label=legend,
           edgecolor="white", linewidth=2, zorder=3)
    for i, v in enumerate(vals):
        if v >= 3:
            ax.text(i, bottom[i] + v / 2, str(v), ha="center", va="center", fontsize=9,
                    color=INK if colr != ACCENT else "white")
    bottom = [b + v for b, v in zip(bottom, vals)]

# share validated in the field, printed above each bar
for i, l in enumerate(labels):
    tot = sum(counts[l].values())
    field = counts[l]["real-site"] + counts[l]["controlled-field"]
    ax.text(i, bottom[i] + max(bottom) * 0.04, f"{round(100*field/tot)}% site or field",
            ha="center", va="bottom", fontsize=9, color=MUT)

ax.set_ylabel("Included studies (n)")
ax.set_ylim(0, max(bottom) * 1.20)
ax.tick_params(length=0)
ax.yaxis.grid(True, color="#e7eaef", zorder=0); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=3,
          bbox_to_anchor=(0, 1.16), columnspacing=1.4, handlelength=1.1)
fig.savefig(os.path.join(FIG, "fig6_validation.png")); plt.close(fig)

# Figure 2 of the manuscript (the PRISMA-ScR flow) is no longer built here.
# It is generated as an editable PowerPoint by scripts/make_prisma_figure.py;
# the old two-arm matplotlib version is in 99-archive/2026-10-15_first-draft-pipeline/.

print("wrote 5 figures to", FIG)
for f in sorted(os.listdir(FIG)): print("  ", f)
