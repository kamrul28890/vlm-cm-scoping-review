# Vision-language models in active-phase construction management: scoping review companion repository

This repository accompanies the article:

> Md Kamruzzaman Kamrul. *Vision-language models in active-phase construction management: A PRISMA-ScR scoping review of architecture paradigms, technology readiness and evaluation practice.* Manuscript submitted for publication.

It holds the database search strings, the Supplemental Tables S1 to S3 of the article, and the scripts that draw the article's data figures and descriptive tables.

Author: Md Kamruzzaman Kamrul, Bowen School of Construction Management, Purdue University ([ORCID 0000-0002-7859-5564](https://orcid.org/0000-0002-7859-5564)).

## Contents

```
01-search/
  search_strategy.md              executed Web of Science and Scopus strings, limits and result counts
Supplemental_Tables_S1-S3.xlsx
  Table S1                        charted characteristics of the 86 included studies, with field definitions
  Table S2                        all 25 inferential tests, with Benjamini-Hochberg (q) and Holm corrections
  Table S3                        crisp-set QCA of on-site use: truth table and threshold sweep, with and without industry partnership
scripts/
  make_figures.py                 architecture paradigms and paradigms by year (Fig. 3), and descriptive figures
                                  (publication year, application, paradigm by application, validation setting)
  make_v123_figures.py            knowledge-locus framework (Fig. 1) and reported evaluation stage by paradigm (Fig. 4)
  aei_profiles.py                 readiness and barrier cross-tabulations by paradigm, reporting rates, publication
                                  dates, and overlap with Erfani and Mansouri (2026)
  model_families.py               model family and access (proprietary API or open weights) per study, by keyword rules
  make_trl_figure.py              readiness level by paradigm and by application (earlier version of the article)
  make_pathway_figure.py          deployment pathway by paradigm (earlier version of the article)
  make_sankey_figure_v2.py        paradigm, geography and application Sankey figure, built in PowerPoint (earlier version)
  pptx_to_png.py                  PowerPoint-to-PNG export used by the Sankey script (Windows only)
```

Studies are identified by internal study IDs (for example `s019`, `sb003`), which match Table S1.

Earlier versions of the article built the architecture-paradigm typology with topic models. The current version assigns paradigms with written decision rules (Table 2 of the article), so the topic-model scripts and outputs were removed from this repository. They remain in its commit history.

## Running the scripts

Python 3.10 was used. Install the dependencies with `pip install -r requirements.txt`.

The scripts read inputs that are not distributed, so they cannot run from this repository alone:

- **Study-level charting records.** `04-extraction/extractions_merged.csv` and `04-extraction/records/`. The study-level characteristics are reported in Table S1.
- **Readiness and evidence-profile coding.** `07-analysis/framework/trl_core.csv` and `04-extraction/locus_evidence/`, coded with the rules in the Methods of the article, and the derived tables in `07-analysis/`.
- **Prior-review study list.** The overlap check in `aei_profiles.py` reads `Analysis_Results.xlsx` from the public repository of Erfani and Mansouri (2026), https://github.com/MTUresearch/MLLM-in-construction, placed in `00-competing-reviews/erfani2026/`. Publication dates come from Crossref metadata cached by DOI.

With those inputs in place, run from the repository root:

```
python scripts/make_figures.py
python scripts/make_v123_figures.py
python scripts/aei_profiles.py
python scripts/model_families.py
```

## License

Code: MIT (see `LICENSE`). Search strings, supplemental tables and documentation: CC BY 4.0.

## Citation

Please cite the article. Citation metadata for this repository is in `CITATION.cff`.
