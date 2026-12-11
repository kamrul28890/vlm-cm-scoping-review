"""Shared preprocessing + evaluation for the full-text topic models (LDA and BERTopic),
so both are scored on the same tokens, dictionary and coherence measure."""
import json, os, re
from gensim.corpora import Dictionary
from gensim.models.phrases import Phrases, Phraser
from gensim.models import CoherenceModel
from gensim.parsing.preprocessing import STOPWORDS

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FW = REPO + "/07-analysis/framework"
DOMAIN_STOP = set("""construction site sites study studies paper propose proposed proposes approach method methods
model models results result based using used use framework system systems research data performance novel existing
new shows show demonstrate demonstrates achieve achieved achieves compared accuracy different various potential
provide provides provided including include includes improve improved improves effectively effective significant
significantly current however also well within across first two three one high large key main able work process
fig figure figures table tables section et al eq equation respectively thus therefore may can could would should
shown see given value values number set sets total time times case cases step steps order way ways part parts
multimodal author authors journal vol pp ieee elsevier springer mdpi copyright rights reserved license
""".split())
STOP = set(STOPWORDS) | DOMAIN_STOP


def tokenize(t):
    t = t.lower().replace("-", " ")
    return [w for w in re.findall(r"[a-z][a-z0-9]+", t) if len(w) > 2 and w not in STOP]


def load_corpus():
    corpus = json.load(open(FW + "/fulltext_corpus.json", encoding="utf-8"))
    ids = sorted(corpus)
    toks = [tokenize(corpus[i]["title"] + ". " + corpus[i]["text"]) for i in ids]
    bigram = Phraser(Phrases(toks, min_count=10, threshold=15))
    toks = [bigram[t] for t in toks]
    dic = Dictionary(toks)
    dic.filter_extremes(no_below=5, no_above=0.5, keep_n=6000)
    return ids, corpus, toks, dic, bigram


def coherence(topics, toks, dic, topn=10):
    """C_v over the shared tokenized full texts; topics = list of word lists."""
    topics = [[w for w in t if w in dic.token2id][:topn] for t in topics]
    topics = [t for t in topics if len(t) >= 3]
    cm = CoherenceModel(topics=topics, texts=toks, dictionary=dic, coherence="c_v", processes=1)
    return cm.get_coherence(), cm.get_coherence_per_topic()


def diversity(topics, topn=10):
    words = [w for t in topics for w in t[:topn]]
    return len(set(words)) / max(1, len(words))
