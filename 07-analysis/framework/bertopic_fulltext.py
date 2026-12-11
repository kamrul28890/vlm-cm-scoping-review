"""BERTopic on the full texts of the included studies.
Papers are split into ~200-word passages; passages are embedded (all-MiniLM-L6-v2) and clustered.
Topic words come from c-TF-IDF over the same preprocessed tokens used for LDA, so C_v coherence
and topic diversity are computed identically for both methods. A paper's topic = mode of its passages."""
import csv, json, os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tm_common import FW, load_corpus, coherence, diversity, tokenize
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.cluster import KMeans
from umap import UMAP
from bertopic import BERTopic

ids, corpus, toks, dic, bigram = load_corpus()
passages, owner = [], []
for i in ids:
    words = corpus[i]["text"].split()
    for s in range(0, len(words), 200):
        chunk = " ".join(words[s:s + 200])
        if len(chunk.split()) >= 80:
            passages.append(chunk); owner.append(i)
ptoks = [" ".join(w for w in bigram[tokenize(p)] if w in dic.token2id) for p in passages]
print("passages", len(passages), flush=True)

emb_path = FW + "/bertopic_passage_embeddings.npy"
if os.path.exists(emb_path) and np.load(emb_path).shape[0] == len(passages):
    emb = np.load(emb_path)
else:
    from sentence_transformers import SentenceTransformer
    emb = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2").encode(passages, batch_size=64, show_progress_bar=False)
    np.save(emb_path, emb)
vec = CountVectorizer(token_pattern=r"\S+", min_df=1)  # c-TF-IDF fits on one document per topic

def fit(cluster, seed):
    tm = BERTopic(umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=seed),
                  hdbscan_model=cluster, vectorizer_model=vec, calculate_probabilities=False, verbose=False)
    topics, _ = tm.fit_transform(ptoks, embeddings=emb)
    tw = [[w for w, _ in tm.get_topic(t)[:10]] for t in sorted(set(topics)) if t != -1]
    return tm, topics, tw

mode = sys.argv[1] if len(sys.argv) > 1 else "sweep"
if mode == "sweep":
    rows = []
    for k in range(2, 11):
        cvs, divs = [], []
        for s in (1, 21, 42):
            _, _, tw = fit(KMeans(n_clusters=k, random_state=s, n_init=10), s)
            cvs.append(coherence(tw, toks, dic)[0]); divs.append(diversity(tw))
        rows.append((k, np.mean(cvs), np.std(cvs), np.mean(divs)))
        print(f"k={k:2d} C_v={np.mean(cvs):.3f}±{np.std(cvs):.3f} diversity={np.mean(divs):.2f}", flush=True)
    with open(FW + "/bertopic_fulltext_sweep.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["k", "cv_mean", "cv_sd", "diversity"]); w.writerows(rows)
    # BERTopic's own choice of topic number (HDBSCAN), for reference
    from hdbscan import HDBSCAN
    tm, topics, tw = fit(HDBSCAN(min_cluster_size=40, metric="euclidean", cluster_selection_method="eom",
                                 prediction_data=True), 42)
    c = collections.Counter(topics)
    print(f"HDBSCAN: {len(tw)} topics, outlier passages {c.get(-1, 0)}/{len(topics)}, C_v={coherence(tw, toks, dic)[0]:.3f}", flush=True)

if mode == "inspect":
    import csv as _c
    from hdbscan import HDBSCAN
    meta = {r["screen_id"]: r for r in _c.DictReader(open(os.path.join(FW, "..", "..", "04-extraction", "extractions_merged.csv"), encoding="utf-8"))}
    trl = {r["screen_id"]: r["trl"] for r in _c.DictReader(open(FW + "/trl_core.csv", encoding="utf-8"))}
    lines = []
    for label, cluster in (("HDBSCAN (automatic)", HDBSCAN(min_cluster_size=40, prediction_data=True)),
                           ("k-means k=4", KMeans(n_clusters=4, random_state=42, n_init=10))):
        tm, topics, tw = fit(cluster, 42)
        cv, per = coherence(tw, toks, dic)
        lines.append(f"\n===== BERTopic {label}: {len(tw)} topics, C_v={cv:.3f}, diversity={diversity(tw):.2f}")
        tids = [t for t in sorted(set(topics)) if t != -1]
        for j, t in enumerate(tids):
            pas = [owner[i] for i, x in enumerate(topics) if x == t]
            papers = collections.Counter(pas)
            lines.append(f"T{t}: {len(pas)} passages from {len(papers)} papers, C_v={per[j]:.2f}\n  words: {', '.join(w for w, _ in tm.get_topic(t)[:12])}")
        # paper-level: dominant non-outlier topic
        dom = {}
        for i in ids:
            c = collections.Counter(x for o, x in zip(owner, topics) if o == i and x != -1)
            dom[i] = c.most_common(1)[0][0] if c else -1
        lines.append("  paper-level dominant topic:")
        for t in tids:
            mem = [i for i in ids if dom[i] == t]
            if not mem: continue
            par = collections.Counter(meta[s]["architecture_paradigm"] for s in mem)
            app = collections.Counter(meta[s]["application_domain"].split(";")[0].strip() for s in mem)
            tr = collections.Counter(trl[s] for s in mem)
            lines.append(f"   T{t} n={len(mem)} paradigm {dict(sorted(par.items()))} | app {dict(app.most_common(4))} | TRL {dict(sorted(tr.items()))}")
        with open(FW + f"/bertopic_assign_{'hdbscan' if 'HDB' in label else 'k4'}.csv", "w", newline="", encoding="utf-8") as f:
            w = _c.writer(f); w.writerow(["screen_id", "topic"]); w.writerows(dom.items())
    txt = "\n".join(lines); print(txt)
    open(FW + "/bertopic_fulltext_topics.txt", "w", encoding="utf-8").write(txt)
