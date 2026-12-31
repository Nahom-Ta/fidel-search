# Search benchmark review protocol

Run the candidate generator from the repository root:

```sh
python -X utf8 -m bench.variants bench/smoke.json
```

The emitted JSONL records identify the original string, proposed spelling, transformation rule, Unicode character position and stable candidate ID. These are unjudged review candidates, not an evaluation dataset.

For the multi-character spelling probes required by Meilisearch validation, pass `--changes 2` or `--changes 3` and `--limit-per-document 20`. These records include each changed position and its rule ID. They retain the same source ID for statistical grouping. Single-change candidate IDs are unchanged.

Prepare a real article pool and short word candidates with:

```sh
python -X utf8 -m bench.wikipedia_corpus --output bench/results/amwiki-review-pool.json --paragraphs 2 "ኢትዮጵያ" "አማርኛ" "ቡና"
python -X utf8 -m bench.variants bench/results/amwiki-review-pool.json --word-candidates --changes 2 --limit-per-document 20
```

If Python cannot establish TLS and the system curl client works, pass `--curl` to the corpus importer. The importer records original article revisions, source URLs, modifications and CC BY-SA 4.0 attribution. The output is a local document pool with no relevance judgments. Retain the metadata and applicable license if distributing an article-derived corpus. Review candidates group by article, deduplicate repeated words and remain pending for language and relevance review.

Reproduce the initial five-article pool and measure whether generated queries retrieve the article from which they originated:

```sh
python -X utf8 -m bench.wikipedia_corpus --curl --output bench/results/amwiki-review-pool.json --paragraphs 2 --revision 396225 --revision 385640 --revision 395176 --revision 395302 --revision 359914
python -X utf8 -m bench.source_probe bench/results/amwiki-review-pool.json --output bench/results/amwiki-source-probe.json
python -X utf8 -m fidel_search.benchmark --fixture bench/results/amwiki-source-probe.json
python -X utf8 -m bench.engine_smoke meili --fixture bench/results/amwiki-source-probe.json
```

The source probe uses known article occurrences as mechanical targets. The results measure source retrieval and rank. Human judgments of spelling equivalence and the relevance of other retrieved articles remain necessary for a relevance benchmark.

For a larger control experiment, retrieve ten paragraphs per pinned revision and pass `--with-originals` to `bench.source_probe`. This includes every distinct original word once per article alongside its generated variants. To examine three-letter changes, use `--changes 3`. An empty candidate pool produces a clear error. Compare source ranks and returned result counts for original queries as well as variants.

With the disposable PostgreSQL service running, use `python -X utf8 -m bench.engine_smoke postgres --postgres-rank --fixture bench/results/amwiki-expanded-controls.json` for a native ranking comparison. The flag uses PostgreSQL 15's [cover-density ranking](https://www.postgresql.org/docs/15/textsearch-controls.html) with stable ID tie-breaking.

Create an ungraded relevance pool from a saved Meilisearch result JSON and the corresponding fixture:

```sh
python -X utf8 -m bench.relevance_pool bench/results/amwiki-expanded-controls.json bench/results/amwiki-expanded-controls-meili.json --output bench/results/relevance-review.jsonl
```

This deduplicates query-document pairs, pools the top ten hits across conditions, includes the known source article, retains attribution and orders candidates by stable ID. Reviewers see only each query, document text and its provenance. Grade these rows independently using `bench.reviews` and retain unresolved rows for further review.

To include the offline character-trigram BM25 baseline in the same experiment:

```sh
python -X utf8 -m bench.ngram bench/results/amwiki-expanded-controls.json --output bench/results/amwiki-expanded-ngram.json
python -X utf8 -m bench.relevance_pool bench/results/amwiki-expanded-controls.json bench/results/amwiki-expanded-controls-meili.json bench/results/amwiki-expanded-ngram.json --output bench/results/relevance-review-ngram.jsonl
```

The expanded pool contains 386 pairs across the same 97 queries. Existing candidate IDs and content are preserved. Keep previously issued review batches available so reviewers can finish them, then collect judgments on any additional pairs before exporting complete query groups from the expanded pool.

For the n-gram sensitivity comparison, rerun with `--length 2` and `--length 4` and separate output paths. Include both results alongside the trigram and Meilisearch results in the pooling command. This yields 480 pairs across the same 97 queries on the five-article fixture. Review the additional candidates before comparing judged metrics across all lengths.

The supplemental, article-disjoint source diagnostic can be reproduced with the following pinned revisions and the same n-gram settings:

```sh
python -X utf8 -m bench.wikipedia_corpus --curl --paragraphs 6 --revision 384159 --revision 374683 --revision 378215 --revision 385134 --revision 367641 --revision 391486 --revision 390113 --revision 377718 --revision 391336 --revision 385564 --revision 305256 --output bench/results/amwiki-supplemental-pinned.json
python -X utf8 -m bench.source_probe bench/results/amwiki-supplemental-pinned.json --with-originals --output bench/results/amwiki-supplemental-controls.json
```

Run `bench.ngram` for lengths 2, 3 and 4 on the supplemental controls fixture and pool all three reports. Retain the supplemental judgments as a separate collection from the initial five-article pool.

Pass `--exact-first` to include a third condition in each n-gram report. It prioritizes complete original-spelling token phrases among the folded BM25 hits. Compare this condition with folded-only and raw ranking for the original controls and generated variants.

With Meilisearch v1.15.2 running on the benchmark loopback port, run `python -X utf8 -m bench.engine_smoke meili --fixture bench/results/amwiki-supplemental-controls.json` and save its JSON result. Include it with the three supplemental n-gram reports to reproduce the 1,260-pair review pool.

For the synthetic punctuation and numeral controls, run `python -X utf8 -m bench.engine_smoke meili --fixture bench/script-probes.json --numerals`. The flag enables numeral conversion in the folded experiment. It is also supported for PostgreSQL and OpenSearch. OpenSearch's ICU analyzer comparison requires its `analysis-icu` plugin and the flag `--opensearch-analyzer icu`.

The engine runner's `--summary` flag reports source-found counts, source-first counts and total returned hits by probe kind without including query text. The OpenSearch baseline workflow can optionally fetch the five pinned article revisions on a disposable runner and print these aggregate statistics. Article content remains in the runner's temporary workspace.

The `pg_charabia` baseline workflow verifies and installs its pinned v0.4.2 release into a disposable PostgreSQL 18.6 service. The runner flag `--postgres-charabia` selects this service and the native `public.charabia` text configuration. It requires the extension to be installed and created in the benchmark database.

Check the actual persistent offline search index against the in-memory reference runner after closing and reopening its database:

```sh
python -X utf8 -m bench.index_smoke bench/results/amwiki-expanded-controls.json --output bench/results/amwiki-expanded-persistent.json
python -X utf8 -m bench.index_smoke bench/results/amwiki-supplemental-controls.json --output bench/results/amwiki-supplemental-persistent.json
```

These commands verify ranked result IDs and original document text, and emit the same query-record format as the engine benchmark for pooling.

Pass `--timings bench/results/index-timings.json` to record database size, initial index build time, median query latency and nearest-rank p95 query latency in a separate report. The timed interval covers the persistent search API with a 100-result limit, including query normalization and result construction.

With an optimized native Python wheel installed, compare the Rust extension against the standalone Python implementation on the article fixtures:

```sh
python -X utf8 -m bench.native_parity bench/results/amwiki-expanded-controls.json bench/results/amwiki-supplemental-controls.json --repeats 100
```

The comparison first checks equality of normalization, numeral conversion and segmentation outputs, then reports median timings for five runs of each operation.

For a manageable offline review session, generate a deterministic sample of complete query groups:

```sh
python -X utf8 -m bench.review_form bench/results/relevance-review.jsonl --query-groups 8 --output bench/results/review-batch-01.html
```

Open the HTML file locally in a browser. Each reviewer enters their own pseudonym, reads the query and article excerpt, selects a relevance grade and exports a JSONL file. The page keeps local drafts scoped to the reviewer and batch where browser storage is available. Use the same batch for both independent reviewers, and combine their exported JSONL records into the judgments file for the fixture exporter. The first sample contains 23 pairs across eight query groups. Article attribution is embedded in the form and the generated form remains in the local results directory.

For subsequent batches from that same pool, keep the seed and `--query-groups` fixed and specify `--batch-number 2`, `--batch-number 3`, and so on with separate output files. The batches cover every query group once, including a smaller final batch. When switching to an expanded pool, use a separate batch series and retain previous judgments by candidate ID.

After receiving independent judgments for the relevance pool, create a benchmark fixture:

```sh
python -X utf8 -m bench.judged_fixture bench/results/amwiki-expanded-controls.json bench/results/relevance-review.jsonl bench/results/relevance-judgments.jsonl --output bench/results/judged-relevance.json
python -X utf8 -m fidel_search.benchmark --fixture bench/results/judged-relevance.json
```

The exporter requires matching grades from two reviewers for every pair in an exported query's pool, rejects stale document text and mismatched candidate IDs, and reports unresolved queries. It exports all-zero cases as explicit grades so outcomes remain visible. Shared query text across source articles is counted once, and connected source groups use one statistical group. Metrics on this fixture describe the judged pool, with unjudged documents receiving zero gain under the existing metric convention.

Two fluent reviewers independently grade a candidate against its intended document: 0 = irrelevant, 1 = partially relevant, 2 = relevant. Each records one JSON object per line with `candidate_id`, `reviewer_id` (an agreed pseudonym) and integer `grade`. Do not inspect the second reviewer's decisions before submitting the first set. Avoid recording personal information.

Use the agreement tool to check coverage, Cohen's kappa and disagreements:

```sh
python -X utf8 -m bench.reviews candidates.jsonl judgments.jsonl
```

To combine multiple saved review batches or repeated partial exports, provide each JSONL file and a merged output path:

```sh
python -X utf8 -m bench.reviews candidates.jsonl reviewer-a-batch-01.jsonl reviewer-a-batch-02.jsonl reviewer-b-batch-01.jsonl --merged-output judgments.jsonl
```

Identical repeated grades are counted once. Conflicting grades from the same reviewer and candidate require resolution before merging. The command validates the selected candidate pool and pair of reviewer identifiers before writing the output. Two reviewers can disagree with each other and their conflicting judgments remain visible in the agreement report.

At least 20% of a future evaluation collection should have independent duplicate judgments. The review utility exports matching double judgments only and leaves single judgments and disagreements for additional review; its synthetic candidates are not a substitute for real user-written queries or held-out relevance judgments.
