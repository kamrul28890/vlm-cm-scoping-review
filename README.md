# Vision-language models in active-phase construction management: scoping review companion repository

This repository accompanies the article:

> Md Kamruzzaman Kamrul. *Vision-language models in active-phase construction management: A PRISMA-ScR scoping review of architecture paradigms, technology readiness and evaluation practice.* Manuscript submitted for publication.

It provides the database search strings, the full-text topic-modeling scripts with their parameters and outputs, the scripts that draw the article's data figures, and the scripts behind the readiness, barrier and reporting tables. Study-level characteristics of the reviewed studies are in Supplementary Table S1 of the article.

Author: Md Kamruzzaman Kamrul, Bowen School of Construction Management, Purdue University ([ORCID 0000-0002-7859-5564](https://orcid.org/0000-0002-7859-5564)).

## Contents

```
01-search/
  search_strategy.md            executed Web of Science and Scopus strings, limits and result counts
07-analysis/framework/
  tm_common.py                  shared preprocessing, dictionary, C_v coherence and topic diversity
  build_fulltext.py             extracts and cleans study full texts from PDFs into fulltext_corpus.json
  lda_fulltext.py               LDA sweep, k = 2–10, three seeds per k
  lda_fulltext_inspect.py       LDA fit at chosen k; topic words and per-study dominant topic
  bertopic_fulltext.py          BERTopic sweep (k-means) and HDBSCAN reference fit; per-study topic
  lda_fulltext_sweep.csv        C_v, topic diversity and perplexity by k (mean and SD over seeds)
  lda_fulltext_topics.txt       topic words and per-topic C_v at k = 3 and k = 4
  lda_fulltext_assign_k3.csv    dominant LDA topic per study (k = 3); k4 file likewise
  bertopic_fulltext_sweep.csv   C_v and topic diversity by k
  bertopic_fulltext_topics.txt  BERTopic topic words
  bertopic_assign_k4.csv        per-study BERTopic topic (k-means, k = 4); hdbscan file likewise
  topic_model_comparison.md     side-by-side summary of the LDA and BERTopic results
scripts/
  make_figures.py               publication-trend, application, paradigm, heat-map and validation figures
  make_theme_rq2_figures.py     topic-model figure and multimodal-integration figure
  make_sankey_figure_v2.py      paradigm–geography–application Sankey figure (built in PowerPoint)
  pptx_to_png.py                PowerPoint-to-PNG export used by the Sankey script (Windows only)
  make_trl_figure.py            technology readiness level by paradigm and by application (Fig. 11)
  aei_profiles.py               readiness and barrier cross-tabulations by paradigm, reporting rates (Table 6),
                                publication dates, and overlap with the closest prior review (Section 4.2)
  model_families.py             model family and access (proprietary API or open weights) per study, by keyword rules
  make_pathway_figure.py        deployment pathway by paradigm (Fig. 12)
```

Studies are identified by internal study IDs (for example `s019`, `sb003`, `an001`) in the assignment files.

## Topic modeling

| Step | Setting |
|---|---|
| Text | Full text from the abstract onward; references, acknowledgements, URLs, DOIs and e-mail addresses removed |
| Tokens | Lower-cased alphabetic tokens longer than two characters; English (gensim) and domain stop words; bigrams (`Phrases`, min_count = 10, threshold = 15) |
| Dictionary | Terms in at least 5 and at most 50% of documents, at most 6,000 terms |
| LDA | gensim `LdaModel`, k = 2–10, seeds 1, 21 and 42, 20 passes, 200 iterations, alpha and eta learned (`auto`) |
| BERTopic | 200-word passages (passages under 80 words dropped), `all-MiniLM-L6-v2` embeddings, UMAP (15 neighbours, 5 components, cosine), k-means for k = 2–10 with seeds 1, 21 and 42; HDBSCAN (minimum cluster size 40) as a reference; a study's topic is the most frequent topic of its passages |
| Evaluation | C_v coherence over the top 10 words per topic, on the same tokens and dictionary for both methods; topic diversity |

## Running the scripts

Python 3.10 was used. Install the dependencies with `pip install -r requirements.txt`.

Four inputs are not distributed, so the scripts cannot run from this repository alone:

- **Full texts.** Publisher PDFs cannot be redistributed, so `fulltext_corpus.json` is not included. To rebuild it, obtain the PDFs and list them in `07-analysis/framework/fulltext_pdf_map.json` (study ID to PDF path), then run `build_fulltext.py`.
- **Study-level charting table.** The scripts read `04-extraction/extractions_merged.csv` and `04-extraction/records/`, which are not part of this repository. The study-level characteristics are reported in Supplementary Table S1 of the article.
- **Readiness coding.** `07-analysis/framework/trl_core.csv` (one technology readiness level per study, assigned with the rubric in Section 2.5 of the article) is not included. `make_trl_figure.py`, `make_pathway_figure.py`, `model_families.py`, `aei_profiles.py`, `lda_fulltext_inspect.py` and the `inspect` mode of `bertopic_fulltext.py` read it.
- **Prior-review study list.** The overlap check in `aei_profiles.py` reads `Analysis_Results.xlsx` from the public repository of Erfani and Mansouri (2026), https://github.com/MTUresearch/MLLM-in-construction, placed in `00-competing-reviews/erfani2026/`. Publication dates come from Crossref metadata cached by DOI.

With those inputs in place:

```
python 07-analysis/framework/build_fulltext.py
python 07-analysis/framework/lda_fulltext.py
python 07-analysis/framework/lda_fulltext_inspect.py 3 4
python 07-analysis/framework/bertopic_fulltext.py sweep
python 07-analysis/framework/bertopic_fulltext.py inspect
python scripts/make_figures.py
python scripts/make_theme_rq2_figures.py
python scripts/make_sankey_figure_v2.py   # needs Microsoft PowerPoint (Windows)
python scripts/make_trl_figure.py
python scripts/aei_profiles.py
python scripts/model_families.py
python scripts/make_pathway_figure.py
```

On Windows, gensim's coherence model runs single-process (`processes=1`), as set in `tm_common.py`.

## License

Code: MIT (see `LICENSE`). Search strings, topic-model outputs and documentation: CC BY 4.0.

## Citation

Please cite the article. Citation metadata for this repository is in `CITATION.cff`.
