# -*- coding: utf-8 -*-
"""Two new multi-panel figures, in the house style of Figures 1, 2 and 6 v2.

fig_lda_themes      Section 3.4  (a) LDA coherence by k, (b) theme x paradigm, (c) theme share by period
fig_rq2_fusion      Section 3.8  (a) input-modality group by paradigm, (b) temporal scope x automation

Data: 04-extraction/extractions_merged.csv (core tier), 07-analysis/framework/lda_fulltext_sweep.csv
and lda_fulltext_assign_k3.csv. Every number the manuscript quotes is asserted before drawing.
Writes PNG (600 dpi) and PDF (vector) to 08-manuscript/figures/.
"""
import csv, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FW = os.path.join(REPO, "07-analysis", "framework")
FIG = os.path.join(REPO, "08-manuscript", "figures")

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Swis721 BT", "Arial", "DejaVu Sans"],  # Helvetica cut
    "font.size": 6.4, "axes.edgecolor": "#C7CDD6", "axes.linewidth": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": "#5B6270", "ytick.color": "#5B6270", "xtick.labelsize": 6.0, "ytick.labelsize": 6.0,
    "xtick.major.size": 2, "ytick.major.size": 2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "text.color": "#1B1E24", "axes.labelcolor": "#5B6270", "axes.labelsize": 6.1,
    "pdf.fonttype": 42,
})
INK, MUT, GRID = "#1B1E24", "#5B6270", "#E7EAEF"
PAR = ["A", "B1", "B2", "C"]
PCOL = {"A": "#2A78D6", "B1": "#EB6834", "B2": "#1BAF7A", "C": "#4A3AA7"}   # house paradigm palette
# LDA topic index -> (theme, colour); hues chosen to stay clear of the paradigm palette
THEME = {0: ("Knowledge-grounded\nsafety reasoning", "#13808F"),
         1: ("Embodied and\nspatial systems", "#C0417A"),
         2: ("Vision-to-language\ngeneration", "#C79A2A")}
SEQ = LinearSegmentedColormap.from_list("seq", ["#F2F5FA", "#2A6EF0"])  # single-hue magnitude, as Fig. 8


def save(fig, name):
    for ext, kw in (("png", {"dpi": 600}), ("pdf", {})):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight", pad_inches=0.03,
                    facecolor="white", **kw)
    plt.close(fig)
    print("wrote", name)


def panel(ax, letter, title):
    ax.text(0, 1.0, f"{letter}", transform=ax.transAxes, fontsize=7.4, weight="bold", va="bottom", ha="left")
    ax.text(0.075, 1.0, title, transform=ax.transAxes, fontsize=6.6, weight="bold", va="bottom", ha="left")


def ink_on(rgb):
    r, g, b = to_rgb(rgb)
    return "white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.6 else INK


# ============================================================ data
rows = [r for r in csv.DictReader(open(os.path.join(REPO, "04-extraction", "extractions_merged.csv"),
                                       encoding="utf-8-sig")) if r["tier"].strip().lower() == "core"]
topic = {r["screen_id"]: int(r["topic"]) for r in csv.DictReader(open(os.path.join(FW, "lda_fulltext_assign_k3.csv")))}
sweep = list(csv.DictReader(open(os.path.join(FW, "lda_fulltext_sweep.csv"))))
# the LDA model was fitted on 92 full texts (the 90 included + 2 later excluded); its panels use those 92
import glob, json
tm_rows = rows + [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(REPO, "04-extraction", "records_excluded", "*.json"))
                  if os.path.basename(f)[:-5] in topic]
assert len(rows) == 90 and len(tm_rows) == 92 and {r["screen_id"] for r in tm_rows} == set(topic)

ks = [int(s["k"]) for s in sweep]
cv = [float(s["cv_mean"]) for s in sweep]
sd = [float(s["cv_sd"]) for s in sweep]
KBEST = ks[cv.index(max(cv))]
assert KBEST == 3

txp = Counter((topic[r["screen_id"]], r["architecture_paradigm"]) for r in tm_rows)
tn = Counter(topic[r["screen_id"]] for r in tm_rows)
assert (tn[0], tn[1], tn[2]) == (45, 19, 28)
assert txp[(2, "B1")] + txp[(2, "B2")] == 21 and txp[(2, "C")] == 2


def period(y):
    return "2020–23" if int(y) <= 2023 else y


PERIODS = ["2020–23", "2024", "2025", "2026"]
txy = Counter((topic[r["screen_id"]], period(str(r["year"]))) for r in tm_rows)
pn = Counter(period(str(r["year"])) for r in tm_rows)
assert (txy[(2, "2020–23")], pn["2020–23"], txy[(2, "2026")], pn["2026"]) == (7, 13, 6, 33)
assert [txy[(1, p)] for p in PERIODS] == [0, 1, 6, 12]


def modality(s):
    t = sorted(x.strip() for x in s.split(","))
    if t == ["image", "text"]:
        return "it"
    if set(t) <= {"image", "text", "video"} and "video" in t:
        return "video"
    return "other"


mxp = Counter((modality(r["input_modality"]), r["architecture_paradigm"]) for r in rows)
mn = Counter(modality(r["input_modality"]) for r in rows)
assert (mn["it"], mn["video"], mn["other"]) == (66, 9, 15)

AUTO = {"automated", "fully-automated"}
txa = Counter((r["temporal_component"] != "none", r["automation_level"] in AUTO) for r in rows)
assert txa[(False, True)] + txa[(True, True)] == 66 and txa[(True, True)] + txa[(True, False)] == 15

# ============================================================ figure: LDA themes (Section 3.4)
fig = plt.figure(figsize=(6.47, 2.05))
axa = fig.add_axes([0.055, 0.17, 0.235, 0.70])
axb = fig.add_axes([0.445, 0.17, 0.25, 0.70])
axc = fig.add_axes([0.765, 0.17, 0.235, 0.70])

# (a) coherence curve
panel(axa, "a", "Topic coherence by number of themes")
lo = [m - s for m, s in zip(cv, sd)]; hi = [m + s for m, s in zip(cv, sd)]
axa.fill_between(ks, lo, hi, color="#2A6EF0", alpha=0.12, lw=0)
axa.plot(ks, cv, color="#2A6EF0", lw=1.2, marker="o", ms=2.6, zorder=3)
kb = ks.index(KBEST)
axa.plot([KBEST], [cv[kb]], marker="o", ms=5.5, mfc="white", mec="#2A6EF0", mew=1.4, zorder=4)
axa.annotate(f"peak at k = {KBEST}\nC$_v$ = {cv[kb]:.2f}", (KBEST, cv[kb]), xytext=(5.1, 0.535),
             fontsize=5.8, color=INK, va="center",
             arrowprops=dict(arrowstyle="-", color=MUT, lw=0.6, shrinkA=1, shrinkB=4))
axa.set_xticks(ks); axa.set_xlim(1.6, 10.4)
axa.set_ylim(0.32, 0.58); axa.set_yticks([0.35, 0.40, 0.45, 0.50, 0.55])
axa.set_xlabel("Number of topics, k", labelpad=2); axa.set_ylabel("Coherence, C$_v$", labelpad=2)
axa.yaxis.grid(True, color=GRID, lw=0.6); axa.set_axisbelow(True)

# (b) theme x paradigm heatmap; row labels double as the theme legend for (c)
panel(axb, "b", "Themes by architecture paradigm")
order = [0, 1, 2]
vmax = max(txp.values())
for i, t in enumerate(order):
    for j, p in enumerate(PAR):
        v = txp[(t, p)]
        col = SEQ(v / vmax)
        axb.add_patch(plt.Rectangle((j, i), 1, 1, fc=col, ec="white", lw=1.6))
        axb.text(j + 0.5, i + 0.52, str(v), ha="center", va="center", fontsize=6.6,
                 weight="bold", color=ink_on(col) if v else "#AAB2BF")
axb.set_xlim(0, 4); axb.set_ylim(3, 0); axb.axis("off")
for j, p in enumerate(PAR):
    axb.text(j + 0.5, 3.1, p, ha="center", va="top", fontsize=6.4, weight="bold", color=PCOL[p])
for i, t in enumerate(order):
    name, colr = THEME[t]
    axb.add_patch(plt.Rectangle((-0.17, i + 0.18), 0.07, 0.64, fc=colr, ec="none", clip_on=False))
    axb.text(-0.25, i + 0.40, name, ha="right", va="center", fontsize=5.9, color=INK, linespacing=1.15)
    axb.text(-0.25, i + 0.80, f"n = {tn[t]}", ha="right", va="center", fontsize=5.5, color=MUT)

# (c) theme share by period, 100% stacked; embodied at the base so its rise reads from zero
panel(axc, "c", "Theme share by period")
stack = [1, 0, 2]
x = range(len(PERIODS))
base = [0.0] * len(PERIODS)
for t in stack:
    vals = [txy[(t, p)] / pn[p] for p in PERIODS]
    axc.bar(x, vals, bottom=base, width=0.66, color=THEME[t][1], ec="white", lw=0.6, zorder=3)
    for xi, (v, b, p) in enumerate(zip(vals, base, PERIODS)):
        if txy[(t, p)] and v >= 0.055:
            axc.text(xi, b + v / 2, str(txy[(t, p)]), ha="center", va="center", fontsize=5.7 if v >= 0.09 else 5.4,
                     color="white", weight="bold", zorder=4)
    base = [b + v for b, v in zip(base, vals)]
axc.set_xticks(list(x)); axc.set_xticklabels([f"{p}\nn = {pn[p]}" for p in PERIODS], fontsize=5.5)
axc.tick_params(axis="x", length=0, pad=2)
axc.set_ylim(0, 1); axc.set_yticks([0, 0.25, 0.5, 0.75, 1]); axc.set_yticklabels(["0", "25", "50", "75", "100%"])
axc.spines["left"].set_visible(False); axc.tick_params(axis="y", length=0)
axc.yaxis.grid(True, color=GRID, lw=0.6); axc.set_axisbelow(True)
save(fig, "fig_lda_themes")

# ============================================================ figure: RQ2 fusion and temporal scope (Section 3.8)
fig = plt.figure(figsize=(6.47, 1.55))
axa = fig.add_axes([0.165, 0.25, 0.33, 0.58])
axb = fig.add_axes([0.665, 0.25, 0.33, 0.58])
XMAX = 82


def hbars(ax, labels, segs, totals, names, rows_span=3):
    """segs: per row, list of (value, colour); names: short label per segment position."""
    ax.set_xlim(0, XMAX)                      # before measuring text widths in data units
    for i, row in enumerate(segs):
        left, small = 0, []
        for (v, colr), nm in zip(row, names):
            if 0 < v < 4:
                small.append(f"{nm} {v}")
            if not v:
                continue
            ax.barh(i, v, left=left, height=0.62, color=colr, ec="white", lw=0.6, zorder=3)
            if v >= 4:
                ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=5.7,
                        color=ink_on(colr), weight="bold", zorder=4)
            left += v
        t = ax.text(left + 1.2, i, str(totals[i]), ha="left", va="center", fontsize=6.1, weight="bold", color=INK)
        if small:
            w = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted()).width
            ax.text(left + 1.2 + w + 1.5, i, "  ·  ".join(small), ha="left", va="center", fontsize=5.4, color=MUT)
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=6.1, color=INK, linespacing=1.1)
    pad = (rows_span - len(labels)) / 2       # same bar thickness in both panels
    ax.set_ylim(len(labels) - 0.45 + pad, -0.45 - pad); ax.set_xlim(0, XMAX)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.spines["left"].set_visible(False)
    ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.set_xlabel("Studies", labelpad=2)


def legend(ax, items, y=1.0):
    x = 0.0
    for lab, colr in items:
        ax.add_patch(plt.Rectangle((x, y + 0.035), 0.028, 0.075, transform=ax.transAxes, fc=colr,
                                   ec="none", clip_on=False))
        t = ax.text(x + 0.04, y + 0.072, lab, transform=ax.transAxes, fontsize=5.7, va="center", color=INK)
        w = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transAxes.inverted()).width
        x += 0.04 + w + 0.05


MOD = [("it", "Image + text only"), ("video", "With video"), ("other", "With 3D, BIM,\nsensor or other")]
hbars(axa, [m[1] for m in MOD], [[(mxp[(m, p)], PCOL[p]) for p in PAR] for m, _ in MOD], [mn[m] for m, _ in MOD],
      PAR)
axa.text(-0.47, 1.20, "a", transform=axa.transAxes, fontsize=7.4, weight="bold", va="bottom")
axa.text(-0.40, 1.20, "Input modality by paradigm", transform=axa.transAxes, fontsize=6.6,
         weight="bold", va="bottom")
legend(axa, [(p, PCOL[p]) for p in PAR], y=1.0)

AUT, HIL = "#13808F", "#E58FAA"   # teal / rose: clear of the paradigm hues
TEMP = [(False, "Single-frame"), (True, "Explicit temporal")]
hbars(axb, [t[1] for t in TEMP], [[(txa[(t, True)], AUT), (txa[(t, False)], HIL)] for t, _ in TEMP],
      [txa[(t, True)] + txa[(t, False)] for t, _ in TEMP], ["automated", "human in the loop"])
axb.text(-0.47, 1.20, "b", transform=axb.transAxes, fontsize=7.4, weight="bold", va="bottom")
axb.text(-0.40, 1.20, "Temporal scope by automation level", transform=axb.transAxes, fontsize=6.6,
         weight="bold", va="bottom")
legend(axb, [("Automated", AUT), ("Human in the loop", HIL)], y=1.0)
save(fig, "fig_rq2_fusion_temporal")
