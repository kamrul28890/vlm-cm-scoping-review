"""v1.18: foundation-model families and access (proprietary API vs open weights) per included study, coded by explicit
keyword rules on the charted model field (algorithm_model), then crossed with year, paradigm, TRL and barriers.
Run from repo root. Output: 07-analysis/tables/model_families_core.csv (per study) and model_access_summary_core.csv."""
import csv, re, collections

rows = [r for r in csv.DictReader(open("04-extraction/extractions_merged.csv", encoding="utf-8")) if r["tier"] == "core"]
assert len(rows) == 86  # n after the step 8 consensus (2026-12-19)
trl = {r["screen_id"]: int(r["trl"]) for r in csv.DictReader(open("07-analysis/framework/trl_core.csv", encoding="utf-8"))}
bar = {b["barrier"]: set(s.strip() for s in b["screen_ids"].split(";")) for b in csv.DictReader(open("07-analysis/tables/deployment_barriers_core.csv", encoding="utf-8"))}

# one rule per family; matched case-insensitively on the charted model description. Generic wording ('LMM', 'pre-trained VLM')
# names no family and stays 'not specified'.
# shortcut: keyword rules on one charted field, not a re-reading of the full texts; upgrade by charting the model name explicitly
FAM = {
    "Proprietary model via API": r"gpt-?4v|gpt-?4o|gpt-?5|chatgpt|gemini|copilot|gpt-4-class|openai gpt|gpt api|gpt-based llm|gpt-3\.5|gpt-4\b|gpt family|tc-gpt|fine-tuned gpt|gpt-3\b",
    "Contrastive encoder (CLIP family)": r"\bclip\b|conclip|clip-vit|clip2safety",
    "Open generative VLM": r"llava|qwen2?(\.5)?-vl|qwen2\.5-7b|internvl|minigpt|cogagent|paligemma|florence-2|glm-4v|llama-3\.2-vision|gemma 3|glamm|instructblip|\bblip\b|lisa-style|vision-language transformer|vision-and-language transformer|vilt",
    "Open text LLM": r"llama-?[23]\b|deepseek|flan-t5|\bbart\b|\bbert\b|c-bert",
    "Text-to-image generator": r"stable diffusion|dall-e|text-to-image",
    "Bespoke encoder-decoder": r"resnet101|lstm|cnn encoder|cnn-based|encoder-decoder|dense image captioning|style-enhanced transformer|transformer image captioning|transformer visual relationship",
}
PROPRIETARY = "Proprietary model via API"
out = []
for r in rows:
    t = r["algorithm_model"].lower()
    fams = [f for f, rx in FAM.items() if re.search(rx, t)]
    out.append((r["screen_id"], int(r["year"]), r["architecture_paradigm"], trl[r["screen_id"]], fams))
with open("07-analysis/tables/model_families_core.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["screen_id", "year", "paradigm", "trl", "families", "proprietary_api"])
    for s, y, p, l, fams in out:
        w.writerow([s, y, p, l, "; ".join(fams) or "not specified", int(PROPRIETARY in fams)])

N = len(out)
fam_n = collections.Counter(f for *_, fams in out for f in fams)
unspec = [s for s, *_, fams in out if not fams]
prop = [o for o in out if PROPRIETARY in o[4]]
openw = [o for o in out if o[4] and PROPRIETARY not in o[4]]
print("families:", dict(fam_n), "| not specified:", len(unspec), unspec)
for lab, grp in (("proprietary API", prop), ("open/bespoke only", openw)):
    n = len(grp); hi = sum(o[3] >= 5 for o in grp)
    cost = sum(o[0] in bar["Computational and operational cost"] for o in grp)
    rel = sum(o[0] in bar["Model reliability"] for o in grp)
    print(f"{lab}: n={n}, TRL5+={hi} ({100*hi/n:.0f}%), cost barrier={cost} ({100*cost/n:.0f}%), reliability={rel} ({100*rel/n:.0f}%)")
for per, ys in (("2020-2023", range(2020, 2024)), ("2024", [2024]), ("2025", [2025]), ("2026", [2026])):
    g = [o for o in out if o[1] in ys]
    print(per, "n", len(g), {f: sum(f in o[4] for o in g) for f in FAM})
for p in ("A", "B1", "B2", "C"):
    g = [o for o in out if o[2] == p]
    print(p, len(g), {f: sum(f in o[4] for o in g) for f in FAM})
