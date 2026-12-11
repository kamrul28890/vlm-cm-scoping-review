"""Extract and clean full texts of the included studies for topic modelling.
Keeps the text from the abstract onward, drops references/acknowledgements and page furniture."""
import csv, json, os, re
import fitz  # PyMuPDF

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
m = json.load(open(REPO + "/07-analysis/framework/fulltext_pdf_map.json"))
m["an002"] = REPO + "/09-package/07_old-papers/03_core/Safety_Progress_102. Can Vision-Model understand Construction Workers.pdf"
json.dump(m, open(REPO + "/07-analysis/framework/fulltext_pdf_map.json", "w"), indent=1)
meta = {r["screen_id"]: r for r in csv.DictReader(open(REPO + "/04-extraction/extractions_merged.csv", encoding="utf-8"))}

def clean(t):
    t = re.sub(r"-\n(?=[a-z])", "", t)                 # de-hyphenate line breaks
    t = re.sub(r"\s+", " ", t)
    a = re.search(r"(?i)\babstract\b|a b s t r a c t", t)
    if a and a.start() < len(t) * 0.25:
        t = t[a.start():]
    cut = [x.start() for x in re.finditer(r"(?i)\b(references|bibliography|acknowledg(e)?ments?|declaration of competing interest|credit authorship)\b", t)]
    cut = [c for c in cut if c > len(t) * 0.5]
    if cut:
        t = t[:min(cut)]
    t = re.sub(r"https?://\S+|doi:\s*\S+|\S+@\S+", " ", t)
    return t

out, flags = {}, []
for sid, path in m.items():
    doc = fitz.open(path)
    raw = "\n".join(p.get_text() for p in doc)
    first = re.sub(r"[^a-z0-9]", "", " ".join(p.get_text() for p in list(doc)[:2]).lower())
    tw = [w for w in re.findall(r"[a-z]{5,}", meta[sid]["title"].lower())]
    hit = sum(w in first for w in tw) / max(1, len(tw))
    txt = clean(raw)
    out[sid] = {"title": meta[sid]["title"], "pdf": path, "n_words": len(txt.split()), "title_match": round(hit, 2), "text": txt}
    if hit < 0.6 or len(txt.split()) < 1500:
        flags.append((sid, round(hit, 2), len(txt.split()), path[-70:]))
json.dump(out, open(REPO + "/07-analysis/framework/fulltext_corpus.json", "w", encoding="utf-8"), ensure_ascii=False)
L = sorted(v["n_words"] for v in out.values())
print(len(out), "docs; words min/median/max", L[0], L[len(L) // 2], L[-1])
print("flags:", flags)
