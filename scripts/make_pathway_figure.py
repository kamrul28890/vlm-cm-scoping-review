# -*- coding: utf-8 -*-
"""Fig. 12 (v1.18): deployment-pathway synthesis. For each paradigm: adaptation route -> leading barrier -> readiness reached ->
priority actions (Tables 6 and 7). Numbers are read from 07-analysis/tables and trl_core.csv and checked. Run from repo root."""
import csv, collections, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
                     "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight"})
INK, MUT, LINE, PANEL = "#1b1e24", "#5b6270", "#d5d9e0", "#f6f7f9"
CAT = {"A": "#2a78d6", "B1": "#eb6834", "B2": "#1baf7a", "C": "#4a3aa7"}  # same hues as Fig. 6 and the graphical abstract

trl = list(csv.DictReader(open("07-analysis/framework/trl_core.csv", encoding="utf-8")))
bxp = {r["barrier"]: r for r in csv.DictReader(open("07-analysis/tables/barrier_x_paradigm_core.csv", encoding="utf-8"))}
n = collections.Counter(r["paradigm"] for r in trl)
hi = {p: sum(int(r["trl"]) >= 5 for r in trl if r["paradigm"] == p) for p in n}
mx = {p: max(int(r["trl"]) for r in trl if r["paradigm"] == p) for p in n}
on = {p: sum(int(r["trl"]) >= 6 for r in trl if r["paradigm"] == p) for p in n}
pct = lambda p: round(100 * hi[p] / n[p])
lead = {p: max(bxp, key=lambda b: int(bxp[b][f"{p}_pct"])) for p in n}
assert lead == {"A": "Model reliability", "B1": "Data scarcity", "B2": "Data scarcity", "C": "Limited validation and generalization"}, lead
assert [pct(p) for p in ("A", "B1", "B2", "C")] == [45, 57, 60, 66] and [on[p] for p in ("A", "B1", "B2", "C")] == [0, 0, 1, 12]
SHORT = {"Model reliability": "Model reliability", "Data scarcity": "Data scarcity",
         "Limited validation and generalization": "Limited validation\nand generalization"}
ROWS = [
    ("A", "Zero/few-shot\npretrained VLMs", "Prompt a general model;\nno weight updates", "Grounding by retrieval or\nrule checks; expert rating\nof outputs"),
    ("B1", "Fine-tuned\nfoundation VLMs", "Fine-tune a foundation\nmodel on construction data", "Release data or test splits;\nvalidate on held-out sites"),
    ("B2", "Bespoke\nfrom-scratch models", "Train a task-specific\nmodel from scratch", "Shared public benchmarks;\nheld-out-site validation"),
    ("C", "Hybrid/agentic\npipelines", "Compose models with rules,\nretrieval or digital twins", "Report latency, hardware\nand cost; test across sites"),
]
HEAD = ["Paradigm", "Adaptation route", "Leading barrier", "Readiness reached", "Priority actions"]
X = [0.0, 1.75, 3.55, 5.15, 6.65]; W = [1.6, 1.65, 1.45, 1.35, 1.75]
fig = plt.figure(figsize=(8.6, 4.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 8.6); ax.set_ylim(0, 4.4); ax.axis("off")
for x, w, h in zip(X, W, HEAD):
    ax.text(x + 0.05 + w / 2, 4.30, h, ha="center", va="center", fontsize=9.5, fontweight="bold", color=INK)
for i, (p, name, route, act) in enumerate(ROWS):
    y = 3.30 - i * 0.90; hgt = 0.78
    b = lead[p]
    cells = [f"{p}: {name}\n(n = {n[p]})", route,
             f"{SHORT[b]}\n{bxp[b][p + '_pct']}% of studies",
             f"TRL 5 or above: {pct(p)}%\non site (TRL 6+): {on[p]}", act]
    for k, (x, w, t) in enumerate(zip(X, W, cells)):
        ax.add_patch(FancyBboxPatch((x + 0.05, y), w, hgt, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc="white" if k else CAT[p], ec=LINE if k else CAT[p], lw=0.9))
        ax.text(x + 0.05 + w / 2, y + hgt / 2, t, ha="center", va="center", fontsize=7.6 if k else 7.8,
                color="white" if k == 0 else INK, fontweight="bold" if k == 0 else "normal", linespacing=1.2)
        if k < 4:
            ax.add_patch(FancyArrowPatch((x + 0.05 + w + 0.01, y + hgt / 2), (X[k + 1] + 0.04, y + hgt / 2),
                                         arrowstyle="-|>", mutation_scale=8, color=MUT, lw=0.8))
ax.add_patch(FancyBboxPatch((0.05, 0.05), 8.35, 0.42, boxstyle="round,pad=0,rounding_size=0.06", fc=PANEL, ec=LINE, lw=0.9))
ax.text(4.22, 0.26, "Shared by all routes: public benchmarks, multi-site validation, temporal and 3D reasoning, verified grounding with human oversight",
        ha="center", va="center", fontsize=7.8, color=INK)
out = os.path.join("08-manuscript", "figures", "fig12_pathway.png")
fig.savefig(out, facecolor="white"); plt.close(fig); print(out)
