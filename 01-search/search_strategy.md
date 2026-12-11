# Database search strategy

Searches of record, executed on 20 July 2026. The three concept groups are technology (vision-language and multimodal AI), setting (construction) and task (construction-management activities), combined with AND.

## Web of Science Core Collection

Field: `TS=` (title, abstract, author keywords, Keywords Plus).
Limits: publication years 2015–2026; English; document types Article and Review Article; no subject-category filter.
Results: 374 before limits, **283 after limits**.

```
TS=("vision-language model*" OR "vision language model*" OR "visual language model*" OR VLM OR "vision-language" OR "large multimodal model*" OR LMM OR "multimodal large language model*" OR MLLM OR "multimodal learning" OR "multimodal deep learning" OR "multimodal AI" OR "multimodal fusion" OR "cross-modal" OR "image captioning" OR "video captioning" OR "visual question answering" OR VQA OR "image-text" OR "scene graph" OR "scene understanding" OR "foundation model*" OR "generative AI" OR "large language model*" OR LLM OR ChatGPT OR "GPT-4*" OR CLIP OR BLIP OR LLaVA OR "video-language") AND TS=("construction site*" OR "construction management" OR "construction engineering" OR "building construction" OR "construction project*" OR "construction industry" OR "construction phase" OR AEC OR "civil engineering" OR jobsite OR "job site*" OR "building site*") AND TS=("safety" OR "hazard" OR "PPE" OR "progress" OR "tracking" OR "monitoring" OR "surveillance" OR "activity" OR "action" OR "behavior" OR "inspection" OR "productivity" OR "quality" OR "defect" OR "detection" OR "recognition" OR "equipment" OR "worker" OR "as-built" OR "video" OR "temporal" OR "spatiotemporal")
```

## Scopus

Field: `TITLE-ABS-KEY`. Plurals are written out because Scopus wildcards are unreliable inside quoted phrases; the concepts match the Web of Science string.
Limits: publication years 2015–2026 (in the query); English; document types Article and Review; no subject-area filter.
Results: 589 before limits, **320 after limits** (293 articles, 27 reviews).

```
TITLE-ABS-KEY("vision-language model" OR "vision-language models" OR "visual language model" OR "visual language models" OR VLM OR "vision-language" OR "large multimodal model" OR "large multimodal models" OR LMM OR "multimodal large language model" OR "multimodal large language models" OR MLLM OR "multimodal learning" OR "multimodal deep learning" OR "multimodal AI" OR "multimodal fusion" OR "cross-modal" OR "image captioning" OR "video captioning" OR "visual question answering" OR VQA OR "image-text" OR "scene graph" OR "scene graphs" OR "scene understanding" OR "foundation model" OR "foundation models" OR "generative AI" OR "large language model" OR "large language models" OR LLM OR ChatGPT OR "GPT-4" OR "GPT-4o" OR CLIP OR BLIP OR LLaVA OR "video-language") AND TITLE-ABS-KEY("construction site" OR "construction sites" OR "construction management" OR "construction engineering" OR "building construction" OR "construction project" OR "construction projects" OR "construction industry" OR "construction phase" OR AEC OR "civil engineering" OR jobsite OR "job site" OR "job sites" OR "building site" OR "building sites") AND TITLE-ABS-KEY("safety" OR "hazard" OR "PPE" OR "progress" OR "tracking" OR "monitoring" OR "surveillance" OR "activity" OR "action" OR "behavior" OR "inspection" OR "productivity" OR "quality" OR "defect" OR "detection" OR "recognition" OR "equipment" OR "worker" OR "as-built" OR "video" OR "temporal" OR "spatiotemporal") AND PUBYEAR > 2014 AND PUBYEAR < 2027
```

## Totals

603 records (283 + 320); 346 unique records after removing 257 duplicates. Citation searching and a targeted ancestry search supplemented the database search; see Section 2.3 of the article.
