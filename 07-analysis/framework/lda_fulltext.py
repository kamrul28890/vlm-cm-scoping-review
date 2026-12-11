"""LDA on the full texts of the included studies: k sweep with C_v coherence, topic diversity and perplexity."""
import csv, json, sys
import numpy as np
from gensim.models import LdaModel
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tm_common import FW, load_corpus, coherence, diversity

ids, corpus, toks, dic, _ = load_corpus()
bow = [dic.doc2bow(t) for t in toks]
print("docs", len(ids), "vocab", len(dic), "tokens", sum(map(len, toks)), flush=True)
rows = []
for k in range(2, 11):
    cvs, divs, pps = [], [], []
    for s in (1, 21, 42):
        lda = LdaModel(bow, id2word=dic, num_topics=k, random_state=s, passes=20, iterations=200,
                       alpha="auto", eta="auto", chunksize=100)
        tw = [[w for w, _ in lda.show_topic(t, 10)] for t in range(k)]
        cvs.append(coherence(tw, toks, dic)[0]); divs.append(diversity(tw))
        pps.append(np.exp2(-lda.log_perplexity(bow)))
    rows.append((k, np.mean(cvs), np.std(cvs), np.mean(divs), np.mean(pps), np.std(pps)))
    print(f"k={k:2d} C_v={np.mean(cvs):.3f}±{np.std(cvs):.3f} diversity={np.mean(divs):.2f} perplexity={np.mean(pps):.0f}", flush=True)
with open(FW + "/lda_fulltext_sweep.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["k", "cv_mean", "cv_sd", "diversity", "perplexity_mean", "perplexity_sd"]); w.writerows(rows)
