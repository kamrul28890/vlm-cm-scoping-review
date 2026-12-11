# Full-text topic modelling: LDA vs BERTopic (92 included studies)

Corpus: full texts of the 92 included studies (median 9,208 words; references and acknowledgements removed),
`build_fulltext.py` -> `fulltext_corpus.json`. Both methods use the same preprocessing, dictionary (5,236 terms)
and C_v coherence (`tm_common.py`), so their scores are directly comparable.

| | LDA (whole papers) | BERTopic, k-means (200-word passages) | BERTopic, HDBSCAN (automatic) |
|---|---|---|---|
| Unit | paper | 4,345 passages; paper = majority topic | same |
| C_v vs k (3 seeds) | peaks at k = 3 (0.52 ± 0.04), then falls | 0.50–0.57, flat, no elbow | 11 topics, C_v 0.75 |
| Seed stability (SD) | 0.02–0.06 | 0.00–0.05 | n/a |
| Topic diversity at chosen k | 0.97 (k = 3) | 1.00 (k = 3), 0.95 (k = 4) | 0.84 |
| Paper-level balance | 45 / 19 / 28 | k = 4: 43 / 30 / 15 / 4 | 79 of 92 papers in one topic |
| Verdict | clear, interpretable, balanced | same themes, no principled k | degenerate: 7 of 10 minor topics come from 1–3 papers |

## Themes (LDA, k = 3)

- **T0 Knowledge-grounded safety reasoning** (45 papers): PPE, LLMs, ontology, rules, regulations, VQA, graphs.
  Mostly Paradigm C (28); 14 of 45 at TRL >= 5.
- **T1 Embodied and spatial systems** (19): BIM, robots, point clouds, navigation, sensors, execution.
  Mostly C (11); 10 of 19 at TRL >= 5 (the most field-mature theme).
- **T2 Vision-to-language generation** (28): captioning, encoder-decoders, CLIP, zero-shot, Qwen.
  Mostly B1 + B2 (21); 27 of 28 at TRL 4 (almost entirely laboratory).

BERTopic at k = 3 recovers the same three themes (safety-regulation reasoning; captioning/zero-shot;
BIM/robot/embodied), C_v 0.53. Paper-level agreement with LDA is modest (ARI 0.20 at k = 3, 0.26 vs BERTopic
k = 4) because full papers mix passages from several themes.

Files: `lda_fulltext_sweep.csv`, `lda_fulltext_topics.txt`, `lda_fulltext_assign_k3.csv`,
`bertopic_fulltext_sweep.csv`, `bertopic_fulltext_topics.txt`, `bertopic_assign_k4.csv`,
`fig_topic_model_comparison.png`.
