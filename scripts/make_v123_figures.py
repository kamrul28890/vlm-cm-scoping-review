# -*- coding: utf-8 -*-
"""Manuscript v1.23 (ASCE) figures that are new at the revision:
  Fig. 1  knowledge-locus framework (conceptual matrix), fig_v123_1_locus.png
  Fig. 4  reported evaluation stage by paradigm, strict vs lenient TRL 5, fig_v123_4_stage.png
Grayscale only, so both print in black and white (ASCE figure rule). Fig. 4 counts are read from the
records (paradigm) and the internal evidence-profile summary (TRL codes, strict-rule demotions)."""
import csv, glob, json, os, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(REPO, "08-manuscript", "figures")
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 9,
                     "savefig.dpi": 600, "savefig.bbox": "tight", "axes.spines.top": False, "axes.spines.right": False})
INK = "#1a1a1a"

# ---------------- Fig. 1: knowledge-locus framework ----------------
LOCI = ["Model parameters", "Prompt", "External structure", "Person"]
KINDS = [("Perceptual", "objects, people, actions,\nconditions in the image"),
         ("Normative", "rules, codes, tolerances,\nprocedures"),
         ("Project", "BIM, schedule, layout,\nearlier site records")]
CELL = [["General; learned\nfrom many images", "Class names or\nexamples in the input", "Detector or tool\ncalled at run time", "Manual labels\nor checks"],
        ["Needs labelled data;\nretraining to update", "Easy to change; may\nbe ignored or invented", "Editable, citable:\nrules, retrieval, graph", "Accountable\njudgement; labour"],
        ["Unique to each project;\ncannot be learned", "Limited by context\nlength; re-entered", "Queried at run time:\nBIM, schedule, twin", "Site staff\nsupply facts"]]
FIT = {(0, 0), (1, 2), (2, 2)}
fig, ax = plt.subplots(figsize=(6.5, 3.9))
ax.set_xlim(0, 6.5); ax.set_ylim(0, 3.9); ax.axis("off")
x0, cw, top, rh = 1.3, 1.3, 3.45, 0.62
for j, l in enumerate(LOCI):
    ax.text(x0 + cw * (j + 0.5), top + 0.18, l, ha="center", va="center", fontsize=8.5, fontweight="bold", color=INK)
ax.text(x0 + 2 * cw, top + 0.42, "Knowledge locus: where the system holds it", ha="center", fontsize=8, color="#555555")
for i, (k, sub) in enumerate(KINDS):
    y = top - rh * (i + 1)
    ax.text(0.05, y + rh * 0.62, k, ha="left", va="center", fontsize=8.5, fontweight="bold", color=INK)
    ax.text(0.05, y + rh * 0.28, sub, ha="left", va="center", fontsize=6.4, color="#444444", linespacing=1.0)
    for j in range(4):
        fit = (i, j) in FIT
        ax.add_patch(plt.Rectangle((x0 + cw * j + 0.02, y + 0.02), cw - 0.04, rh - 0.04,
                                   facecolor="#9a9a9a" if fit else "#f2f2f2", edgecolor="#555555", lw=0.6))
        ax.text(x0 + cw * (j + 0.5), y + rh / 2, ("Fit\n" if fit else "") + CELL[i][j], ha="center", va="center",
                fontsize=6.2, color="white" if fit else INK, fontweight="bold" if fit else "normal", linespacing=1.05)
ax.text(0.05, top + 0.18, "Kind of knowledge", fontsize=8, color="#555555", va="center")
yb = top - 3 * rh - 0.18
props = [("P1 (examined, not supported)", "Systems that hold needed\nproject knowledge externally\nreach on-site use more often"),
         ("P4 (examined)", "Every locus raises offline\naccuracy, so offline gains do not\nseparate designs that reach sites"),
         ("P2, P3, P5 (agenda)", "Barrier follows the locus; volatile\nknowledge favours an external\nlocus; parameter-held rules\ntransfer poorly")]
for j, (h, t) in enumerate(props):
    xx = 0.05 + j * 2.15
    ax.add_patch(plt.Rectangle((xx, yb - 0.98), 2.05, 0.98, facecolor="white", edgecolor="#555555", lw=0.6, ls="-" if j < 2 else "--"))
    ax.text(xx + 0.08, yb - 0.14, h, fontsize=7.4, fontweight="bold", va="center", color=INK)
    ax.text(xx + 0.08, yb - 0.6, t, fontsize=6.4, va="center", color=INK, linespacing=1.1)
fig.savefig(os.path.join(FIG, "fig_v123_1_locus.png")); plt.close(fig)

# ---------------- Fig. 4: reported evaluation stage by paradigm ----------------
recs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(REPO, "04-extraction/records/*.json"))]
par = {r["screen_id"]: r["architecture_paradigm"] for r in recs if r["tier"] == "core"}
loc = list(csv.DictReader(open(os.path.join(REPO, "04-extraction/locus_evidence/locus_evidence_core.csv"), encoding="utf-8")))
dem = set(json.load(open(os.path.join(REPO, "04-extraction/locus_evidence/locus_evidence_summary.json")))["trl5_demoted_strict"])
assert len(par) == len(loc) == 86  # after the step 8 consensus (2026-12-19)
SEG = ["3", "4", "5", "5d", "6", "7"]
cnt = collections.defaultdict(collections.Counter)
for r in loc:
    t = r["trl"] + ("d" if r["screen_id"] in dem else "")
    cnt[par[r["screen_id"]]][t] += 1
    cnt["All"][t] += 1
assert sum(cnt["All"].values()) == 86 and cnt["All"]["5d"] == 14 and cnt["All"]["6"] + cnt["All"]["7"] == 9
rows = ["All", "C", "B1", "A", "B2"]
NAME = {"All": "All studies", "C": "C hybrid or agentic", "B1": "B1 fine-tuned VLM", "A": "A zero/few-shot VLM", "B2": "B2 bespoke model"}
COL = {"3": "#ececec", "4": "#c8c8c8", "5": "#8f8f8f", "5d": "#8f8f8f", "6": "#4d4d4d", "7": "#1a1a1a"}
LAB = {"3": "TRL 3", "4": "TRL 4", "5": "TRL 5 (strict and lenient)", "5d": "TRL 5 (lenient only)", "6": "TRL 6", "7": "TRL 7"}
fig, ax = plt.subplots(figsize=(6.5, 2.7))
for i, p in enumerate(rows):
    n = sum(cnt[p].values()); left = 0.0
    y = len(rows) - 1 - i + (0.25 if p == "All" else 0)
    for s in SEG:
        v = cnt[p][s]
        if not v:
            continue
        w = 100 * v / n
        ax.barh(y, w, left=left, height=0.62, color=COL[s], edgecolor="white" if s != "5d" else "#f5f5f5",
                hatch="////" if s == "5d" else None, lw=0.8, label=LAB[s] if i == 0 else None)
        if w >= 5:
            hat = dict(boxstyle="square,pad=0.15", fc="white", ec="none") if s == "5d" else None  # readable over hatching
            ax.text(left + w / 2, y, str(v), ha="center", va="center", fontsize=7.5, bbox=hat,
                    color="white" if s in ("5", "6", "7") else INK)
        left += w
    ax.text(-1.5, y, f"{NAME[p]} (n = {n})", ha="right", va="center", fontsize=8, color=INK)
ax.set_xlim(0, 100); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xlabel("Share of studies (%)")
ax.legend(ncol=3, frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.42, 1.0), handlelength=1.6)
fig.savefig(os.path.join(FIG, "fig_v123_4_stage.png")); plt.close(fig)
print("wrote fig_v123_1_locus.png and fig_v123_4_stage.png;", {p: dict(cnt[p]) for p in rows})
