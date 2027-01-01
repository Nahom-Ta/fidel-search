# Phase 0 validation progress

Status: **Phase 1 core implemented, Phase 2 experimental adapters tested, Phase 3 cross-script prototype underway**. All planned engine families have executed synthetic and article-source baselines. Independent relevance judgments and broader linguistic sign-off remain open for release validation. External upstream submission awaits approval.

## Repositories examined

| Repository | Observed root license | Findings / research status |
|---|---|---|
| meilisearch/charabia | MIT | Read contribution guide, Arabic character normalizer, registration pipeline. Separates lossless segmentation from lossy normalization. No Ethiopic normalizer appears in the registration list at `bc63b98`. |
| bikoendalew/amharic-normalizer | MIT | Read `normalizer.py` at `57453e6`. Basic homophone groups are explicit; additional ain folding is opt-in. |
| Dallol-AI/ALTK | Unverified | Read `altk/normalization.py` at `ae064b2`; aggressive vowel and letter substitutions differ from the conservative normalizer. Do not reuse code pending license verification. |
| rasyosef/amharic-neural-ir | MIT (code) | Read README at `5ee05f0`. Existing dense, sparse and late-interaction models; data and model licenses require separate verification. |
| nypava/Fidel | GNU GPL version 3 text | Cloned; review transliteration design and exact license grant before using. No code copied into the prototype. |
| IsaakAlemu/amharic-rag-assistant | MIT | Cloned; hybrid retrieval implementation review pending. |
| Beki-hck/amharic-llm-bench | MIT (root) | Cloned; evaluation data license and scoring review pending. |
| hhkbble/pg_charabia | MIT (original code) | Cloned; bundled third-party terms and integration review pending. |

Research clones are outside the project directory. No upstream PR or issue has been opened.

## First empirical result

SQLite FTS5, in-memory, with four synthetic documents and six manually specified test cases. Raw phrase retrieval found two of six expected documents (mean recall 0.3333); normalizing both indexed text and queries found six of six (1.0000). All four spelling-variant queries failed raw retrieval and matched after normalization. The separator and exact-query cases passed in both configurations.

These fixtures deliberately demonstrate the rule mechanism; there are too few cases and no negatively judged documents to infer population relevance, statistical significance, or precision. Five normalization unit tests pass.

## Validation gate status

| Requirement | Current evidence |
|---|---|
| Prior-art and upstream issue searches | Rechecked four mainline upstream repositories, including source tree paths and issue/PR searches. Reviewed Lucene normalization filters and token-stream test framework. Remaining recommended repositories and licenses require additional review. |
| Publication names | Initial registry checks completed. Development packages remain local and names require rechecking before release. |
| Engine baselines | SQLite, Meilisearch, PostgreSQL 15 simple, OpenSearch 3.0 standard and ICU, and PostgreSQL 18 `pg_charabia` have executed both synthetic and article-source baselines. |
| Core and robustness | Rust, Python, native Python binding, CLI analysis and lossless segmentation implemented. Cross-platform CI, shared vectors and one-hour fuzz test passed. |
| Native linguistic review | Eight spelling examples accepted by one fluent reviewer. Broader rule-level sign-off remains pending. |
| Human relevance data | Blinded review tooling and candidate batches prepared. Independent relevance grades and human-written held-out queries remain pending. |
| Data and model licenses | Verified declarations for eight retrieval models and their named sources. Four Amharic checkpoints list the noncommercial V2 collection as training data. The existing 2AIRTC human-judged benchmark lacks clear dataset terms in its mirror. Further provenance checks remain necessary. |
| Upstream proposal | Draft available in `docs/charabia-proposal.md`. Submission awaits Phase 0 approval. |

The current source-probe results support completing the validation collection. Human-judged ranking, precision and statistical comparisons remain necessary for a release and upstream integration decision.

## Follow-up experiments and prior art

- `amharic-rag-assistant/src/query_normalization.py` documents a 329-question holdout in which query-only normalization reduced Hit@1 by 14.29 percentage points. This is a reported upstream result, not independently reproduced. It motivates keeping dense retrieval input intact and evaluating lexical normalization on both documents and queries separately.
- `amharic-llm-bench/src/amharic_bench/normalize.py` uses Unicode family offsets, additional letter and punctuation folds, and Ethiopic numerals for answer grading. Search scoring is a different task; the aggressive rules remain disabled pending review.
- `Fidel/fidel/transliterate.py` uses a dictionary-based transliterator and optional SymSpell correction. The source has GPLv3 license text; this implementation is research only and not incorporated.
- `pg_charabia` exposes PostgreSQL 18 lexical dictionaries and parser routes. Its fixed language routing means an upstream Charabia normalizer alone may not automatically enable Amharic through the PostgreSQL extension.
- GitHub CLI searches for `Amharic OR Ethiopic OR Tigrinya` scoped to `meilisearch/charabia` and `apache/lucene` returned no matching issues. This is limited search evidence, not proof no equivalent work exists.
- Cloned `lucene-kmp` (Apache-2.0 root license); sparse analyzer checkout pending. Lucene and OpenSearch sparse clones have incomplete checkouts after network errors. They are not yet reviewed.

The updated Python benchmark reports Recall@100, MRR@10, nDCG@10 and Precision@10 for exact, separator and spelling-variant subsets. On the synthetic six-query fixture, raw recall remains 0.3333 and the normalized and exact-first conditions both reach 1.0. An extra artificial spelling collision test demonstrates that exact-first ranking preserves the exact result ahead of the folded match.

Rust 1.86 was found at the local Cargo installation. A Rust core and CLI now compile, and Rust and Python pass the same seven provisional conformance vectors. The core has no network calls or AI dependencies. Nine Python tests and the Rust conformance test pass. Native-language review and real engine validation remain pending.

GitHub searches scoped to Meilisearch and OpenSearch also returned no matching issues for the same terms. The proposed name was not found on Nahom-Ta's GitHub account, and registry API lookups returned HTTP 404 for `fidel-search` on crates.io, PyPI and npm and `fidel_search` on pub.dev. These checks do not reserve package names. The upstream proposal remains a draft in `docs/charabia-proposal.md`.

Rust formatting and Clippy (warnings denied) passed locally. CI is configured to repeat the checks on Linux, Windows, and macOS with immutable action revisions.

## Engine smoke test

The initial GitHub Actions matrix passed. Docker Desktop became available, but Docker Hub image pulls failed with a connection-refused error. PostgreSQL 15 was already cached, so a disposable local database was tested using its `simple` text search configuration. All six fixture queries were executed against original and normalized text. Raw retrieval found 2/6 targets and normalized retrieval found 6/6, independently reproducing the SQLite smoke finding. This uses matching with document ID ordering, not a production ranking configuration. PostgreSQL 18 with pg_charabia, Meilisearch and OpenSearch remain untested; their results must not be inferred from this experiment.

## Review infrastructure

Generated eight pending spelling and separator candidates from the existing synthetic fixture. Each candidate has a stable ID and references its rule and original text. Only single-character changes that preserve the current normalized form are generated; per-document limits bound the output. Tigrinya letter changes remain disabled. A separate review utility validates independent 0–2 relevance judgments, reports double-review coverage and Cohen's kappa, identifies conflicts, and exports matching judgments only. No generated candidate has been human-reviewed. Fourteen Python tests pass, including the new review and provenance checks.

The [data license inventory](data-licenses.md) confirms the 68,000-pair V2 retrieval benchmark is declared CC BY-NC-SA 4.0 and is unsuitable for our planned commercial-compatible corpus. Several reference models declare MIT, but underlying training sources still require review. No model weights or externally licensed documents have been imported.

An opt-in Ethiopic numeral converter now exists in both Rust and Python, guided by Unicode's Ethiopic description. Fifteen shared numeral cases cover ordinary values, mixed scripts, malformed runs and the supported maximum. Rust's three unit tests, sixteen Python tests and Clippy pass. Higher-order traditional notation is intentionally left unchanged pending review. This feature has not yet been measured in real engine retrieval.

## Statistical evaluation tooling

Ranked evaluation now supports graded relevance, validates fixture document references, and accepts external fixtures in the SQLite and Docker engine runners. The paired comparison groups related variants by source, produces percentile bootstrap intervals, and computes a paired sign-flip p-value. On the existing six synthetic queries (four independent source groups), exact-first versus raw SQLite has a mean group nDCG@10 delta of +0.625 and p = 0.25. This is insufficient statistical evidence for a general improvement claim. Twenty-two Python tests pass, including metric, pairing and fixture validation cases.

## Offline user-facing index prototype

Added a persistent SQLite FTS5 index and CLI for importing JSONL documents with stable IDs, replacing or removing records, exact-first phrase search, and opt-in numeral search. The stored original text is returned unchanged. Updates to originals and both FTS indexes are atomic, and persisted language settings prevent accidental mismatches across sessions. Tests cover persistence, exact ranking, replacement and removal, invalid batch rollback, numeral opt-in behavior, and query limits. This is a standalone experimental interface and does not substitute for the planned upstream engine integration.

The development Python wheel (`0.1.0.dev0`) builds successfully without runtime dependencies. Installed into an isolated workspace directory, it imports and locates the original Amharic document using a variant query. The artifact is local only; no package has been published to PyPI. CI now includes a wheel-build step on Linux.

## Meilisearch validation: material finding

Downloaded the official [Meilisearch v1.15.2 Windows release](https://github.com/meilisearch/meilisearch/releases/tag/v1.15.2), verified its 119,152,128-byte binary against the release SHA-256 `a38b2c2a1f035b3adb0774af501c90571a883d8e5d8adfc23f3c5f2d7061f22c`, and ran it locally with disposable indexes.

| Condition | Basic fixture targets found | Multi-variant artificial target |
|---|---:|---|
| Meilisearch default, raw | 6/6 | Missed; returned only the near-decoy |
| Meilisearch default, folded | 6/6 | Retrieved at rank 1, near-decoy at rank 2 |
| Meilisearch typo tolerance disabled, raw | 2/6 | Not measured |
| Meilisearch typo tolerance disabled, folded | 6/6 | Not measured |

The default engine already handles one-character variant queries in the basic fixture; therefore the original SQLite/PostgreSQL result alone is insufficient to claim a competitive advantage in Meilisearch. The artificial multi-variant fixture (`bench/adversarial-smoke.json`) isolates a failure when several substitutions exceed the generic typo budget. These sequences are constructed probes, not confirmed natural words or human-judged relevance data. A meaningful upstream proposal now requires a real corpus with multi-variant, exact-query and decoy cases, evaluated against default Meilisearch (not just typo tolerance disabled). No upstream issue has been submitted.

The [prior-art inventory](prior-art.md) now includes the Kotlin Lucene port's actual Amharic analyzer, inspected at revision `712f415`, and the standard OpenSearch analysis plugin registration interface. The Kotlin analyzer's existing normalization and stemming are meaningful prior art; any later JVM module must be compared with it. Apache Lucene's targeted local checkout remains incomplete due to partial-clone fetch errors. HornMorpho is another existing morphology baseline whose current license and data provenance must be verified before using it.

## First native-language review

One self-identified fluent Amharic reviewer confirmed the eight displayed spelling-equivalence pairs all preserve the intended meaning. The judgments are recorded under an anonymous reviewer identifier in [the spelling review pilot](../bench/review-data/README.md). This supports the eight individual examples only. Independent review coverage remains zero and inter-reviewer agreement is unavailable. No claim of real-world search accuracy or complete rule sign-off follows from the pilot.

The candidate generator now supports exactly two or three simultaneous Amharic letter substitutions, retaining the original source ID, individual rule IDs and offsets. The output is bounded and deterministic. Existing single-change candidate IDs are preserved. On the current fixture, two additional pairs are generated from `ጸሐፊ` and await review. All 29 Python tests pass. This prepares the multi-variant dataset needed to examine Meilisearch's generic typo tolerance on actual words.

## Real article source retrieval pilot

The Wikimedia importer retrieved five Amharic Wikipedia articles at pinned revisions 396225, 385640, 395176, 395302 and 359914, with article attribution, CC BY-SA 4.0 metadata and disclosure of extraction changes. Retrieving revision 396225 independently produced the same document. The local pool contains 2,124 characters and generated 21 two-letter variants from ten distinct words across five article groups. Corpus files remain local under ignored `bench/results/`.

| Engine | Raw source found | Normalized source found | Raw first rank | Normalized first rank |
|---|---:|---:|---:|---:|
| SQLite FTS5 | 0/21 | 21/21 | Not recorded | Not recorded |
| Meilisearch v1.15.2, default typo tolerance | 6/21 | 21/21 | 4/21 | 17/21 |

This diagnostic measures retrieval of the known source article for generated variants. It leaves semantic equivalence and the relevance of other articles unjudged. The results motivate the next native review round and broader independent relevance collection. They do not establish a population-level improvement. The [review protocol](../bench/REVIEW.md) includes reproducible commands.

## Expanded source probes with original-spelling controls

Retrieved up to ten paragraphs from the same five pinned revisions (12,098 characters). The generated pool contains 79 two-letter variants and 47 distinct original-word controls, plus two three-letter variants and one original-word control in a separate fixture. All results below use the real Meilisearch default configuration and the existing provisional rules.

| Query set | Raw source found | Folded source found | Raw source first | Folded source first |
|---|---:|---:|---:|---:|
| Two substitutions (79) | 26 | 79 | 17 | 60 |
| Original controls (47) | 47 | 47 | 37 | 37 |
| Three substitutions (2) | 0 | 2 | 0 | 2 |
| Original control for three substitutions (1) | 1 | 1 | 1 | 1 |

For all 47 original controls, individual source ranks were identical. Five controls changed their returned result lists, with 129 total returned hits before normalization and 134 afterward. Those other hits need relevance judgments to determine precision. SQLite likewise retrieved 0/79 raw variants and 79/79 normalized variants, with 47/47 original controls retrieved in either mode. Only five article groups contribute to this constructed source diagnostic. The three-substitution set is especially small and should be expanded before drawing conclusions. All 35 Python tests pass.

## Blinded relevance review pool

The new pooling tool combines top-ten results from the raw and normalized Meilisearch conditions, adds the known source, and deduplicates query-document pairs. Stable ID ordering removes system and rank information from the review view while document provenance remains available. The expanded experiment yielded 256 pending judgment pairs across 97 distinct query strings and five articles. The local review file is ready under ignored `bench/results/relevance-review.jsonl`. Independent human relevance grades are still required before interpreting these results as relevance or precision evidence. All 37 Python tests pass, including alignment and deduplication checks.

The graded fixture exporter is now connected to the independent review utility. Each exported query requires agreed judgments for every pair in its pool. Source documents and candidate IDs are checked, and duplicate queries connecting multiple article groups are counted once and grouped together. On the actual 256-pair unjudged pool, zero of 97 query groups qualify for export. All 40 Python tests pass, including complete and incomplete review cases and stale-document rejection. Independent judgments remain the material dependency for graded relevance validation.

## PostgreSQL expanded article comparison

The five-article, 126-query expanded fixture was also executed against PostgreSQL 15, using its `simple` text search configuration and both document-ID ordering and native cover-density ranking (`ts_rank_cd`). Both configurations produced the same aggregate source results. For 79 two-letter variants, the raw configuration retrieved 0 sources and the folded configuration retrieved 79, including 60 at first rank. For the 47 original controls, both conditions retrieved all 47 sources and ranked 37 first. Combining the ranked PostgreSQL results with the Meilisearch review pool produced the same 256 distinct query-document pairs. Native ranking is opt-in in the engine runner, preserving previous ID-order experiments. These are source-occurrence diagnostics with five article groups. All 41 Python tests pass.

## Offline reviewer form

The review-form generator creates a self-contained HTML page for a deterministic sample of complete query groups. It embeds article attribution, hides retrieval-system and rank fields, stores browser drafts by pseudonym and batch, and exports only explicitly graded pairs in the existing JSONL format. The first local batch contains 23 pairs across eight query groups. All 43 Python tests and one JavaScript behavior test pass. The browser preview could not be opened because its local-file URL was blocked by the browser security policy, so visual rendering remains unverified. No human labels have been generated by the form itself.

## Character-trigram BM25 comparison

An offline character-trigram BM25 baseline uses word-boundary markers, Unicode case folding, stable document-ID tie-breaking and conventional BM25 parameters (k1 = 1.2, b = 0.75). On the same five-article expanded source fixture, raw trigram retrieval found 23 of 79 two-letter variants, with 15 sources at first rank. The normalized condition retrieved 79 of 79, including 60 first-ranked sources. Both conditions retrieved all 47 original controls, with 37 sources first and identical individual source ranks. Other returned results increased from 158 to 167 across those controls and require relevance review.

Pooling both trigram conditions with the Meilisearch results expands the local review collection from 256 to 386 pairs across 97 query strings. All existing candidate IDs and contents were verified against the expanded pool. The first review batch remains usable. These measurements are source-occurrence probes, and the expanded candidate set remains unjudged. Reproduction commands are in the [review protocol](../bench/REVIEW.md). All 46 Python tests pass.

### Sensitivity to character n-gram length

On the same 79 generated two-letter variants, changing the gram length substantially affects the raw baseline. The raw bigram condition already retrieves every known source, with first-rank improvements after folding. Returned hits count all documents across the 79 queries (395 maximum across five articles).

| Gram length | Raw source found | Folded source found | Raw source first | Folded source first | Raw hits | Folded hits |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 79 | 79 | 32 | 58 | 382 | 392 |
| 3 | 23 | 79 | 15 | 60 | 80 | 284 |
| 4 | 10 | 79 | 10 | 60 | 20 | 166 |

All six conditions retrieve every original control. Raw and folded bigrams each rank 36 of 47 control sources first, while trigrams and four-character grams each rank 37 first. Near-exhaustive raw bigram matching establishes a stronger source-recall baseline. Human relevance grades are needed to compare precision and ranking across these settings. The union of all six n-gram runs and the Meilisearch conditions contains 480 candidate pairs across 97 queries, with all 386 previous candidate records preserved exactly. These results come from five articles and use the same exploratory queries for each gram length. A held-out judged dataset is necessary before selecting a preferred configuration.

### Supplemental article source probes

Eleven additional Amharic Wikipedia article revisions (11,755 extracted characters) were fetched with attribution and CC BY-SA 4.0 metadata. The overlapping Addis Ababa article was excluded and a title without Ethiopic paragraphs was skipped. The resulting diagnostic contains 92 two-letter variants and 58 original controls across 124 distinct query strings. Each article revision is pinned in the review protocol.

| Gram length | Raw variant source found | Folded variant source found | Raw variant source first | Folded variant source first | Raw control source first | Folded control source first |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 92 | 92 | 27 | 69 | 48 | 45 |
| 3 | 32 | 92 | 25 | 74 | 49 | 48 |
| 4 | 12 | 92 | 10 | 74 | 49 | 48 |

Every original control source was retrieved by all six conditions, but folding reduced first-rank counts by one to three controls. Raw bigrams again retrieved all variant sources, returning 935 of a possible 1,012 hits, compared with 989 folded hits. The supplemental review pool contains 1,257 query-document pairs and remains local and unjudged. These article-disjoint source probes replicate the earlier broad pattern, while exposing a regression in aggregate original-spelling source ranking. Semantic relevance and precision still require independent human grades.

### Exact-spelling priority in character n-gram ranking

The optional exact-first condition ranks folded BM25 hits containing the whole original query phrase ahead of other hits. Phrase matching uses case-folded alphanumeric tokens with punctuation as boundaries. BM25 scores and document IDs determine ranking within each priority group.

| Source controls | Gram length | Folded first rank | Exact-first first rank | Individual rank improvements | Individual rank regressions |
|---|---:|---:|---:|---:|---:|
| Initial 47 | 2 | 36 | 37 | 3 | 0 |
| Initial 47 | 3 / 4 | 37 | 37 | 0 | 0 |
| Supplemental 58 | 2 | 45 | 49 | 5 | 0 |
| Supplemental 58 | 3 / 4 | 48 | 49 | 1 | 0 |

All 171 generated variant source ranks were identical to folded-only ranking at each tested length. All 105 original control sources were retrieved. The existing review pools cover every top-ten query-document pair from the new condition. Exact-first therefore recovers the observed aggregate original-control first-rank losses on these exploratory fixtures. Human relevance judgments remain necessary to evaluate whether prioritization improves actual search results. All 48 Python tests pass.

### Supplemental Meilisearch comparison

The verified Meilisearch v1.15.2 Windows binary was run with default typo tolerance on the eleven supplemental article revisions, using disposable indexes and a loopback listener. The source diagnostic reproduced the improvement observed in the original five-article experiment.

| Query set | Raw source found | Folded source found | Raw source first | Folded source first | Raw hits | Folded hits |
|---|---:|---:|---:|---:|---:|---:|
| Two substitutions (92) | 56 | 92 | 35 | 73 | 209 | 449 |
| Original controls (58) | 58 | 58 | 49 | 48 | 230 | 264 |

One original control source fell in rank after normalization and the other 57 source ranks were identical. Pooling the Meilisearch top-ten results with the six supplemental n-gram conditions adds three candidate pairs for a total of 1,260. These remain local, awaiting independent relevance judgments. The Meilisearch process was stopped after the run.

### Offline benchmark scoring performance

The character n-gram runner now precomputes BM25 weights in inverted posting lists. All 18 runs on the two article collections (three gram lengths and three ranking modes per collection) produced identical result lists and metric records to the previous implementation. An artificial throughput check repeated the eleven supplemental documents under distinct IDs to reach 1,100 documents and repeated the 150 queries ten times. Folded trigram exact-first evaluation took 10.34 seconds before the change and 7.87 seconds afterward, including index construction and metric computation on the same machine. The repeated corpus is a timing workload. All 1,500 query results matched exactly and all 48 Python tests passed.

### Persistent index reference validation

The persistent SQLite index was populated, closed, reopened and queried on both article collections. The search API returned the same ranked document IDs as the in-memory exact-first reference implementation for all 276 query instances. The initial and supplemental fixtures retrieved all 171 generated variant sources, with 134 at first rank. All 105 original control sources were retrieved, with 86 at first rank. The reproducible persistent-index check also compares every returned document against its original text. Independent relevance grades remain pending.

## Phase 1 core implementation

The lossless segmentation API now exists in Rust and Python, covering source text, Unicode whitespace, Ethiopic word separators and Ethiopic punctuation. Shared vectors verify identical segment boundaries and complete input reconstruction. Fifty Python tests and four Rust tests pass, and Rust formatting and Clippy pass with the installed stable toolchain. This extends the core ahead of adapter development. Phase 2 still depends on the Phase 0 linguistic and relevance validation gate.

Both implementations now run deterministic Unicode property checks on a sequence of all 1,112,064 Unicode scalar values and 512 generated mixed-script sequences. The checks cover complete segmentation reconstruction, nonempty segments and distinct adjacent segment types, normalization idempotence in both language profiles, NFC behavior outside the Ethiopic block, and numeral normalization idempotence. All 52 Python tests and six Rust tests pass. Continuous fuzzing and linguistic review remain outstanding.

The Rust CLI now exposes a JSON analysis mode with original and normalized text, lossless segment types and UTF-8 byte offsets. The integration test verifies exact source reconstruction, numeric conversion and JSON escaping of mixed-script input containing control characters. The CLI uses `serde_json` 1.0.157 (MIT OR Apache-2.0, verified in its downloaded package metadata and license files). All seven Rust tests and 52 Python tests pass on the local toolchain. Rust Clippy passes, and the core remains offline.

An optional PyO3 Python binding now exposes the Rust normalizer, numeral converter and lossless segmenter. PyO3 0.24.0 declares MIT OR Apache-2.0 in its source package and includes both license texts. Maturin 1.17.3 built a Windows `cp311-abi3` development wheel offline after the locked dependencies were fetched. The wheel was installed into an isolated local directory, then passed three native conformance tests against the Python implementation. All 52 standalone Python tests passed. CI is configured to build and test the native wheel on Linux. Package publication and human relevance validation remain pending.

The native binding's [CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52509591306) succeeded. A locally built optimized Windows wheel also matched the standalone Python implementation on all 292 document and query instances from the two article collections, including both language profiles with folding enabled and disabled. The timing check processed 25,052 characters per repetition, repeated 100 times per run, with five runs per function. Median times in seconds were 0.740 Python versus 0.279 native for normalization, 0.265 versus 0.127 for numeral conversion and 3.359 versus 1.127 for segmentation. These are measurements of the native text operations on one machine. All three installed-wheel conformance tests passed again.

A dedicated `cargo-fuzz` target now checks the Rust text APIs, including lossless segmentation, normalization idempotence, numeric conversion and bounded parsing with input transformed into Ethiopic numeral sequences. The harness follows the [Rust Fuzz Book](https://rust-fuzz.github.io/book/cargo-fuzz/tutorial.html). The downloaded `libfuzzer-sys` 0.4.13 manifest declares `(MIT OR Apache-2.0) AND NCSA`; it is isolated from the runtime packages. Local Windows type-checking succeeded, while direct executable linking failed with MSVC LNK1561. Linux nightly CI is configured for a 60-second smoke run on changes and an hour-long scheduled or manually triggered run.

The first [Linux fuzz smoke run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52608473708) completed 249,064 executions in 61 seconds with zero detected failures. The [one-hour validation](https://github.com/Nahom-Ta/fidel-search/actions/runs/52609033464) completed successfully, with 2,541,411 executions over 3,601 seconds and zero detected failures.

### Persistent search latency and storage

The persistent index benchmark now optionally records build time, database file size, median query latency and nearest-rank p95 query latency. These measurements use the existing 100-result limit and include query normalization and result construction. On the local Windows machine, the initial five-article collection occupied 200,704 bytes and built in 0.031 seconds. Across 126 query instances, p50 latency was 0.331 ms and p95 was 0.673 ms. The eleven-article collection occupied 217,088 bytes and built in 0.033 seconds. Across 150 query instances, p50 was 0.397 ms and p95 was 0.802 ms. Both result reports matched the previous persistent-index runs exactly. The measurements describe two small collections and a single local run. All 52 Python tests passed.

### OpenSearch baseline infrastructure

The engine runner supports an optional custom analyzer using ICU tokenization and folding alongside the standard analyzer. The CI job builds a disposable OpenSearch 3.0.0 image with the official `analysis-icu` plugin and executes both conditions against the six-case synthetic fixture. The environment follows the [OpenSearch Docker setup](https://docs.opensearch.org/3.0/install-and-configure/install-opensearch/docker/) and [ICU plugin documentation](https://docs.opensearch.org/latest/analyzers/language-analyzers/icu/). The [first actual CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52715674074) succeeded. Both analyzers found 2/6 source targets in the raw condition and 6/6 after folding. All four variants missed their raw source with either analyzer, while both exact and word-separator controls passed.

The follow-up synthetic fixture `bench/script-probes.json` exercises Ethiopic word spaces, commas, full stops, Ethiopic numerals, decimal equivalents and one romanized query. Its source targets are constructed diagnostics. The [follow-up CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52735146646) reproduced the six-case result. Both standard and ICU analysis retrieved the three punctuation controls and the exact control. Both missed the original Ethiopic numeral, its decimal equivalent and the romanized query in raw and default folded modes. In the [numeral conversion CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52754140623), enabling `--numerals` retrieved both numeral forms on both analyzers. The romanized query still returned no hits.

The same seven probes were executed locally on verified Meilisearch v1.15.2. Both raw and default folded configurations retrieved the original Ethiopic numeral as well as all punctuation and exact controls. Enabling numeral conversion also retrieved the decimal equivalent `2016`, while preserving the original numeral query results. The romanized query returned no hits in all modes. The process was stopped after the experiment. All 52 Python tests passed.

The engine runner now emits optional aggregate source-occurrence statistics without query text. The summary was checked against the previously saved supplemental Meilisearch reports and reproduced its documented counts. The [article and PostgreSQL CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/52780615740) completed successfully. PostgreSQL 15 simple retrieved the three punctuation controls and exact control, and missed both numeral forms without conversion. With conversion, both numeral forms retrieved their source. The romanized control returned no results.

On the five pinned article revisions, both OpenSearch analyzers returned identical aggregate results in the following source-probe experiment.

| Query set | Raw source found | Folded source found | Raw source first | Folded source first | Raw hits | Folded hits |
|---|---:|---:|---:|---:|---:|---:|
| Two substitutions (79) | 0 | 79 | 0 | 60 | 0 | 137 |
| Original controls (47) | 47 | 47 | 37 | 37 | 77 | 77 |

The runner retrieved the pinned revisions, generated the source probes locally in its disposable workspace and printed only aggregate statistics. The five-article OpenSearch result is consistent with SQLite and PostgreSQL exact token retrieval. Independent relevance judgments remain necessary for comparing precision and ranking.

### Specialized PostgreSQL baseline infrastructure

The `pg_charabia` v0.4.2 release documentation specifies Linux AMD64, PostgreSQL 18 and UTF-8. Its original code and documentation use MIT, while embedded third-party resources retain their separate notices. The release asset `pg_charabia-0.4.2-pg18-linux-amd64-e035e7d775f9.tar.gz` was identified through GitHub release metadata with SHA-256 `e42a13b2216db6eb6aa9a520435746608ea7f537c2595b23c67eb8e71cc3fcd8`. The disposable CI baseline pins the upstream PostgreSQL 18.6 image digest, verifies the archive and its internal manifest checksums, installs the released extension, and runs native FTS with `public.charabia`. [Upstream release](https://github.com/hhkbble/pg_charabia/releases/tag/v0.4.2).

The [first execution](https://github.com/Nahom-Ta/fidel-search/actions/runs/52939050495) succeeded. Raw `pg_charabia` retrieved 2/6 targets in the synthetic spelling fixture, while normalization retrieved all six. The original Ethiopic numeral was retrievable in both raw and default folded conditions. Opt-in numeral conversion retrieved both the original numeral and its decimal equivalent. Punctuation and exact controls passed in all modes, and the romanized query returned no hits.

The [five-article comparison](https://github.com/Nahom-Ta/fidel-search/actions/runs/52955671382) also succeeded. Raw `pg_charabia` retrieved 0/79 generated variant source targets, compared with 79/79 after normalization, including 60 at first rank. Both modes retrieved all 47 original controls and ranked 37 sources first. The raw condition returned zero hits for variants and 77 for original controls. The folded condition returned 137 and 77 respectively. The aggregate results match both OpenSearch analyzers on this source-occurrence fixture. Human relevance review remains pending.

### Additional retrieval research and license review

Cloned the Apache-2.0 Amharic IR Benchmarks repository at `c70c9b577de6742f23dc2c8af81afccfd3ba32ea` and confirmed its use of 2AIRTC, a pre-existing human-judged Amharic retrieval collection. The mirrored 2AIRTC dataset has no license declaration or license file, and its original download site was inaccessible during review. The project therefore retains the local article-based review pool, with the existing collection documented as potential prior-art evaluation data. The [research inventory](prior-art.md) also records the empty ALTK license, the incomplete amharicNLP license file, HornMorpho's GPLv3 license text and the absent root licenses of Amharic-ASR and the legal RAG repository.

Hugging Face metadata confirms the four reviewed Amharic embedding, ColBERT, SPLADE and reranker checkpoints declare MIT and identify the CC BY-NC-SA 4.0 V2 retrieval dataset as training data. Their common base model has no declared model-card license. The Harrier fine-tuned model declares MIT while its named fine-tuning dataset has no declared license. The [expanded license inventory](data-licenses.md) records pinned revisions and the remaining provenance questions. No model weights or additional dataset contents were imported.

The review tooling now combines multiple batch exports and repeated partial submissions into a validated JSONL file. Repeated identical votes are deduplicated, conflicting updates from a single reviewer are rejected, and disagreements between independent reviewers remain available for adjudication. The CLI was verified using temporary synthetic records, and all 54 Python tests pass. The actual relevance review collection still awaits human judgments.

## Phase 2 experimental Charabia integration

A new local `fidel-charabia` adapter crate uses the published Charabia 0.10.0 tokenizer and the existing Rust homophone mapping. The upstream project declares MIT. Default optional linguistic dictionaries are disabled in this adapter's dependency configuration. The application supplies an explicit language profile, and additional folding occurs only for Ethiopic tokens when Amharic is selected and lossy normalization is enabled. The original source offsets and token classification are preserved, and upstream character-map handling creates or updates byte mappings as needed. All three adapter tests passed offline, including the shared six-query synthetic retrieval fixture with two raw matches and six folded matches. Upstream integration submission and human linguistic validation remain outstanding.

An experimental OpenSearch 3.0.0 plugin now provides an explicitly configured `fidel_normalization` token filter. The Java port passed all seven shared normalization vectors locally with JDK 17. The registration and factory signatures were checked against the version 3.0.0 upstream Java source. The [live CI run](https://github.com/Nahom-Ta/fidel-search/actions/runs/53010682202) built and installed the plugin, then passed checks of token offsets, language selection, opt-out behavior and retrieval in OpenSearch. The Charabia adapter also passed [cross-platform CI](https://github.com/Nahom-Ta/fidel-search/actions/runs/52968943918).

The [native plugin benchmark](https://github.com/Nahom-Ta/fidel-search/actions/runs/53011009750) succeeded using original document and query inputs. On the synthetic fixture, original analysis retrieved zero of four variant sources and native folding retrieved four. Both controls passed in both conditions. On five pinned articles, standard analysis retrieved zero of 79 generated variant sources, while native folding retrieved 79, including 60 in first place, with 137 total hits. Both conditions retrieved all 47 original controls, ranked 37 first and returned 77 total hits. These are source-occurrence diagnostics and independent relevance review is pending.

## Phase 3 experimental offline cross-script search

Rust, standalone Python and the native Python extension share basic-series Amharic romanization vectors. A disambiguation-free ALA-LC-derived style and provisional informal key support an opt-in SQLite index, with original-script matches prioritized. Tests cover both query directions, persistence, replacement, deletion, disabled mode and language rejection. The 58 Python tests, four native binding tests and Rust workspace tests passed locally. The informal keys and retrieval quality remain subject to independent review.

The next client integration adds a dependency-free, loopback-only read-only HTTP search endpoint and browser interface for an existing SQLite index. The interface displays original document text and match types. Local HTTP tests exercise Unicode results, romanized retrieval, read-only opening, configuration checks, invalid inputs, origin restrictions and packaged assets. A macOS CI startup timeout led to eliminating the standard server's reverse DNS lookup for the fixed loopback address. All 63 Python tests passed locally, including a regression test for DNS-free startup.

The WebAssembly binding compiles the shared Rust implementation with wasm-bindgen 0.2.129 (MIT or Apache-2.0). Both generated Node and browser-target modules passed the shared normalization, numeral, romanization and segmentation vectors in Node.js 22 on Windows. Tests also cover JavaScript UTF-16 offsets across supplementary-plane characters, original-string reconstruction and invalid profile selection. Release-tool archive checksums are pinned in the build instructions and CI. No network access is needed for the text operations after initialization.

The standalone Lucene adapter uses the same Java normalization and token filter as the OpenSearch plugin. The Lucene core 9.12.3 JAR was fetched from Maven Central, verified against its SHA-512, and its embedded Apache-2.0 license and notices inspected. On JDK 17, the adapter passed all seven shared Java vectors and actual index tests for phrase and prefix retrieval, language selection, opt-out, original offsets and positions. The new build creates a separately usable Fidel adapter JAR. Independent relevance validation remains pending.
