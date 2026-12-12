# -*- coding: utf-8 -*-
"""Fig. 11 (AEI revision): technology readiness level (TRL) by paradigm and by application, from
07-analysis/framework/trl_core.csv. Same style as fig5_heatmap (sequential blues). Run from repo root."""
import csv, collections, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10, "xtick.color": "#5b6270", "ytick.color": "#5b6270", "text.color": "#1b1e24",
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})
INK, MUT = "#1b1e24", "#5b6270"
rows = list(csv.DictReader(open("07-analysis/framework/trl_core.csv", encoding="utf-8")))
assert len(rows) == 92
LEV = ["3", "4", "5", "6", "7"]
PAR = ["A", "B1", "B2", "C"]
APP = ["safety", "progress", "equipment", "documentation", "quality", "productivity", "inspection", "sustainability"]
cnt = collections.Counter((r["paradigm"], r["trl"]) for r in rows)
cnta = collections.Counter((r["application"], r["trl"]) for r in rows)
assert cnt[("C", "7")] == 4 and cnt[("B1", "5")] == 12 and not any(cnt[(p, l)] for p in ("A", "B1") for l in ("6", "7"))  # quoted in Section 3.3.4

fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw={"width_ratios": [1, 1], "wspace": 0.55})
for ax, groups, c, title in ((axes[0], PAR, cnt, "(a) Paradigm × TRL"), (axes[1], APP, cnta, "(b) Application × TRL")):
    mx = max(c.values())
    for i, g in enumerate(groups):
        for j, l in enumerate(LEV):
            v = c[(g, l)]
            if v == 0:
                ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="#f4f5f7", edgecolor="white", lw=2))
                continue
            t = 0.16 + 0.84 * v / mx
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=plt.cm.Blues(t), edgecolor="white", lw=2))
            ax.text(j + 0.5, i + 0.5, str(v), ha="center", va="center", color="white" if t > 0.6 else INK,
                    fontsize=9, fontweight="bold")
    ax.set_xlim(0, len(LEV)); ax.set_ylim(0, len(groups)); ax.invert_yaxis()
    ax.set_xticks([j + 0.5 for j in range(len(LEV))]); ax.set_xticklabels(LEV)
    ax.set_yticks([i + 0.5 for i in range(len(groups))]); ax.set_yticklabels([f"{g} ({sum(c[(g, l)] for l in LEV)})" for g in groups], fontsize=9)
    ax.set_xlabel("Technology readiness level", fontsize=9, color=INK)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axvline(2, color=MUT, lw=0.8, ls=(0, (3, 2)))  # TRL 3-4 laboratory | TRL 5-7 relevant/operational environment
    ax.set_title(title, fontsize=10.5, loc="left", color=INK, pad=6)
out = os.path.join("08-manuscript", "figures", "fig11_trl.png")
fig.savefig(out); plt.close(fig)
print(out)
