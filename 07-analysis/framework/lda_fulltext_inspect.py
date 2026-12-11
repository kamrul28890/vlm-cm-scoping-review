"""Fit full-text LDA at chosen k values; report top words, per-topic C_v, and how papers'
dominant topics line up with paradigm, application and TRL."""
import csv, sys, collections
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tm_common import FW, REPO, load_corpus, coherence, diversity
from gensim.models import LdaModel

ids, corpus, toks, dic, _ = load_corpus()
bow = [dic.doc2bow(t) for t in toks]
meta = {r["screen_id"]: r for r in csv.DictReader(open(REPO + "/04-extraction/extractions_merged.csv", encoding="utf-8"))}
trl = {r["screen_id"]: r["trl"] for r in csv.DictReader(open(FW + "/trl_core.csv", encoding="utf-8"))}
out = []
for k in map(int, sys.argv[1:]):
    lda = LdaModel(bow, id2word=dic, num_topics=k, random_state=42, passes=40, iterations=400, alpha="auto", eta="auto")
    tw = [[w for w, _ in lda.show_topic(t, 15)] for t in range(k)]
    cv, per = coherence(tw, toks, dic)
    out.append(f"\n===== LDA full text, k={k}: C_v={cv:.3f}, diversity={diversity(tw):.2f}")
    dom = [max(lda.get_document_topics(b, minimum_probability=0), key=lambda x: x[1])[0] for b in bow]
    for t in range(k):
        mem = [ids[i] for i, d in enumerate(dom) if d == t]
        par = collections.Counter(meta[s]["architecture_paradigm"] for s in mem)
        app = collections.Counter(meta[s]["application_domain"].split(";")[0].strip() for s in mem)
        tr = collections.Counter(trl[s] for s in mem)
        out.append(f"T{t} n={len(mem)} C_v={per[t]:.2f}\n  words: {', '.join(tw[t])}\n"
                   f"  paradigm {dict(sorted(par.items()))} | app {dict(app.most_common(5))} | TRL {dict(sorted(tr.items()))}\n"
                   f"  e.g. {'; '.join(meta[s]['title'][:60] for s in mem[:3])}")
    with open(FW + f"/lda_fulltext_assign_k{k}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["screen_id", "topic"]); w.writerows(zip(ids, dom))
txt = "\n".join(out); print(txt)
open(FW + "/lda_fulltext_topics.txt", "w", encoding="utf-8").write(txt)
