# Retrieval evaluation methodology

Each fixture contains `documents` with unique string IDs and text, and `queries` with query text, kind, and either binary `relevant` document IDs or `grades` mapping document IDs to relevance values 0–2. Supply `source_id` to group reformulations derived from one underlying query or document; such reformulations are correlated observations.

The lexical runner reports Recall@100, Precision@10, MRR@10 and nDCG@10. Recall, precision and MRR treat grades above zero as relevant. nDCG uses exponential gains `2^grade - 1` and logarithmic rank discount. Duplicated result IDs count only once. Unjudged documents receive zero gain under this evaluation convention. Queries with no positive judgments receive zero on all four metrics; report and inspect their count in any real dataset before drawing conclusions.

The comparison tool computes mean paired deltas within each source group, then weights those group means equally. It resamples independent groups with replacement for a percentile 95% bootstrap interval and uses a two-sided paired sign-flip test. Up to 16 independent groups use exact enumeration; larger comparisons use seeded Monte Carlo sampling. A held-out set and sufficient independent source groups are necessary to draw meaningful conclusions about real-world improvements.

Run the synthetic example:

```sh
python -X utf8 -m fidel_search.benchmark --output bench/results/smoke-report.json
python -X utf8 -m bench.compare bench/results/smoke-report.json
```

Six deliberately constructed cases collapse into four source groups. The grouped nDCG@10 delta is +0.625; the exact sign-flip p-value is 0.25. This is a smoke check of the evaluation pipeline, not statistically significant evidence of population-level improvement.

`adversarial-smoke.json` uses artificial letter sequences to probe several simultaneous homophone changes versus a one-character non-equivalent decoy. Its grades are predetermined test expectations, not linguistic judgments. This is useful for demonstrating a specific difference between generic typo tolerance and explicit equivalence rules; it must never be presented as a natural-language benchmark.
