"""AEI revision, Phase 2.1-2.2: readiness (TRL) and barrier profiles by paradigm, from existing charted data.
Run from repo root. Inputs: 07-analysis/framework/trl_core.csv, 07-analysis/tables/deployment_barriers_core.csv.
Outputs: 07-analysis/tables/{trl_x_paradigm,trl_x_application,barrier_x_paradigm}_core.csv"""
import csv, collections

T = "07-analysis/tables/"
trl = list(csv.DictReader(open("07-analysis/framework/trl_core.csv", encoding="utf-8")))
assert len(trl) == 86 and len({r["screen_id"] for r in trl}) == 86  # after the step 8 consensus (2026-12-19)
par = {r["screen_id"]: r["paradigm"] for r in trl}
PAR = ["A", "B1", "B2", "C"]
LEV = ["3", "4", "5", "6", "7"]


def crosstab(rows, key, cols, path):
    groups = sorted({r[key] for r in rows}, key=lambda g: (g not in PAR, g))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([key] + [f"TRL{c}" for c in cols] + ["total", "n_TRL5plus", "pct_TRL5plus"])
        for g in groups:
            c = collections.Counter(r["trl"] for r in rows if r[key] == g)
            n = sum(c.values()); hi = sum(c[x] for x in ("5", "6", "7"))
            w.writerow([g] + [c[x] for x in cols] + [n, hi, round(100 * hi / n)])
    return groups


crosstab(trl, "paradigm", LEV, T + "trl_x_paradigm_core.csv")
crosstab(trl, "application", LEV, T + "trl_x_application_core.csv")

npar = collections.Counter(par.values())
assert npar == {"C": 43, "B1": 16, "A": 18, "B2": 9}, npar  # step 8 consensus applied and charted (2026-12-19)
with open(T + "barrier_x_paradigm_core.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["barrier"] + [f"{p}_n" for p in PAR] + [f"{p}_pct" for p in PAR] + ["total_n"])
    for b in csv.DictReader(open(T + "deployment_barriers_core.csv", encoding="utf-8")):
        ids = [s.strip() for s in b["screen_ids"].split(";") if s.strip()]
        assert all(i in par for i in ids), b["barrier"]
        assert len(ids) == int(b["n_core"]), b["barrier"]
        c = collections.Counter(par[i] for i in ids)
        w.writerow([b["barrier"]] + [c[p] for p in PAR] + [round(100 * c[p] / npar[p]) for p in PAR] + [len(ids)])

# Phase 2.3: current reporting rates for the checklist (only fields the charting form covers)
import json
cs = json.load(open("07-analysis/framework/core_stats.json", encoding="utf-8"))
fam = {r["family"]: int(r["n_core_papers_using"]) for r in csv.DictReader(open(T + "metric_family_totals_core.csv", encoding="utf-8"))}
N = cs["N"]; assert N == 86
items = [
    ("Public dataset only (no private data)", 2, N),  # 84 of 86 use private/self-built data (Section 3.2.4)
    ("Real-site validation", cs["validation"]["real-site"], N),
    ("Controlled field validation", cs["validation"]["controlled-field"], N),
    ("Compute hardware reported", cs["hw_reported"], N),
    ("Efficiency metric (latency, throughput, cost)", fam["Efficiency"], N),
    ("Human evaluation of outputs", fam["Human evaluation"], N),
    ("Temporal input (beyond single frame)", N - cs["temporal"]["none"], N),
    ("Human-in-the-loop in safety studies", cs["hil_safety"], cs["n_safety"]),
]
with open(T + "reporting_checklist_core.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["item", "n", "denominator", "pct"])
    for name, n, d in items:
        w.writerow([name, n, d, round(100 * n / d)])

for p in ("trl_x_paradigm", "trl_x_application", "barrier_x_paradigm", "reporting_checklist"):
    print(open(T + p + "_core.csv", encoding="utf-8").read())

# Section 1: included studies first published after February 2025 (end of Erfani & Mansouri 2026's window).
# Earliest Crossref date (online, print or issued) per DOI, from the cached metadata in scripts/manuscript_build/cr/.
import sys, os
sys.path.insert(0, os.path.join("scripts", "manuscript_build"))
from fetch import path as cr_path
ids = {r["screen_id"] for r in trl}
recs = [json.load(open(f"04-extraction/records/{i}.json", encoding="utf-8")) for i in ids]
after = 0
for r in recs:
    if r["screen_id"] == "sb055":  # first released on arXiv in Aug 2024; the journal version (ESWA, 2025) came later
        continue
    if r["screen_id"] == "sb014":  # Crossref has no online date (print 2025-03); the PDF says available online 6 January 2025
        continue
    m = json.load(open(cr_path(r["doi"].lower()), encoding="utf-8"))["message"]
    dp = min(tuple((m[k]["date-parts"][0] + [1, 1])[:2]) for k in ("published-online", "published-print", "issued", "published") if m.get(k))
    after += dp >= (2025, 3)
assert after == 57, after  # quoted in Section 1 and the abstract (n = 86, 2026-12-19)
print("first published after Feb 2025:", after, "of", len(recs))

# Section 4.2 / Table 5: overlap with Erfani & Mansouri (2026), using their published list of 83 studies.
import re, unicodedata, difflib
import pandas as pd
nm = lambda s: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip()
erf = pd.read_excel("00-competing-reviews/erfani2026/Analysis_Results.xlsx", sheet_name="Sheet2")
assert len(erf) == 83 and erf["TYPE"].value_counts().to_dict() == {"LLM": 57, "MLM": 26}
ours = {nm(r["title"]): r["screen_id"] for r in recs}
shared = {}
for t, ty in zip(erf["Title"], erf["TYPE"]):
    m = difflib.get_close_matches(nm(t), list(ours), n=1, cutoff=0.85)  # cutoff catches subtitle/spelling variants only (checked by hand)
    if m:
        shared[ours[m[0]]] = ty
assert len(shared) == 12 and sum(v == "MLM" for v in shared.values()) == 11, shared  # three shared studies excluded at step 8 consensus (2026-12-19)
print("shared with Erfani & Mansouri:", len(shared), "of which multimodal there:", sum(v == "MLM" for v in shared.values()))
