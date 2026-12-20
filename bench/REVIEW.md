# Search benchmark review protocol

Run the candidate generator from the repository root:

```sh
python -X utf8 -m bench.variants bench/smoke.json
```

The emitted JSONL records identify the original string, proposed spelling, transformation rule, Unicode character position and stable candidate ID. These are unjudged review candidates, not an evaluation dataset.

For the multi-character spelling probes required by Meilisearch validation, pass `--changes 2` or `--changes 3` and `--limit-per-document 20`. These records include each changed position and its rule ID. They retain the same source ID for statistical grouping. Single-change candidate IDs are unchanged.

Two fluent reviewers independently grade a candidate against its intended document: 0 = irrelevant, 1 = partially relevant, 2 = relevant. Each records one JSON object per line with `candidate_id`, `reviewer_id` (an agreed pseudonym) and integer `grade`. Do not inspect the second reviewer's decisions before submitting the first set. Avoid recording personal information.

Use the agreement tool to check coverage, Cohen's kappa and disagreements:

```sh
python -X utf8 -m bench.reviews candidates.jsonl judgments.jsonl
```

At least 20% of a future evaluation collection should have independent duplicate judgments. The review utility exports matching double judgments only and leaves single judgments and disagreements for additional review; its synthetic candidates are not a substitute for real user-written queries or held-out relevance judgments.
