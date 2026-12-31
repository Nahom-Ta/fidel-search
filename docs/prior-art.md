# Prior art and integration design notes

Sources are used for research and comparison. Research checkouts are maintained outside this repository, and no upstream implementation files have been copied into Fidel Search.

| Project | Revision/source | Findings | License status |
|---|---|---|---|
| [Charabia](https://github.com/meilisearch/charabia) | `bc63b98` | Character normalizers register in a centralized pipeline; language detection and preservation of token offsets matter for any future integration. | MIT root observed |
| [amharic-normalizer](https://github.com/bikoendalew/amharic-normalizer) | `57453e6` | Vowel-order-preserving mapping of three proposed consonant families, with optional extra folds. | MIT root observed |
| [ALTK](https://github.com/Dallol-AI/ALTK) | `ae064b2` | More aggressive substitutions and regex-based processing; these increase the need for explicit relevance tests. | Unverified |
| [lucene-kmp Horn analysis](https://github.com/nehemiaharchives/lucene-kmp/tree/main/analysis/horn) | `712f415` | Complete experimental Amharic analyzer in Kotlin: standard tokenization, lowercase, decimal digit filtering, letter normalization, stopwords, keyword exclusions and light stemming. | Apache-2.0 root observed; bundled lexicon provenance requires separate checking |
| [HornMorpho](https://github.com/hltdi/HornMorpho) | Repository README and [research paper](https://www.aflat.org/files/gasser.pdf) | Existing finite-state morphological analysis for Amharic, Tigrinya, Oromo and Tigre. Evaluate as an external baseline before developing any new stemmer. | Current license not verified; no reuse |
| [OpenSearch Nori plugin](https://github.com/opensearch-project/OpenSearch/blob/main/plugins/analysis-nori/src/main/java/org/opensearch/plugin/analysis/nori/AnalysisNoriPlugin.java) | Public source reviewed | Registers analyzer providers, tokenizer factories and token filters using `AnalysisPlugin`. A future standalone Ethiopic plugin could use this standard interface. | Apache-2.0 source header observed |
| [pg_charabia](https://github.com/hhkbble/pg_charabia) | Local README and architecture notes | Extension has explicit language and dictionary routing on top of Charabia, requiring separate configuration support. | MIT root, third-party notices pending |
| [Amharic neural IR](https://github.com/rasyosef/amharic-neural-ir) | `5ee05f0` | Existing open model evaluation workflows; do not train a new embedding model before comparing the existing ones. | MIT code, see [data license inventory](data-licenses.md) |

## Implications of the existing Kotlin analyzer

An Amharic analyzer is already implemented in the Kotlin port. Its normalization collapses some vowel-order distinctions and the አ/ዐ family, and it uses a compact lexicon and prefix/suffix stemming. Fidel's current prototype intentionally uses a narrower profile and preserves original exact matches. These implementation differences are hypotheses to evaluate, not evidence that one analyzer is more accurate.

Our work would add an independently reviewed relevance benchmark, a portable Rust/Python core, explicit language profiles, and integration with mainstream engines that do not already expose the Kotlin implementation. A standalone JVM analyzer should be compared against lucene-kmp behavior before considering an upstream contribution. No code from its stemmer or bundled lexicon is incorporated.

## Mainline upstream recheck

GitHub repository tree queries returned complete, untruncated trees for Charabia (`bc63b9860434f06cf78b51bb0eab00aaefb69f15`), Lucene (`68c69414a1adeea4fe9e781bf4bee0ea9f563493`), OpenSearch (`6754f09268edd0225a3ef11f1da1d88bd1bb8e56`) and Meilisearch (`e324d79e79413bb557f30c66eecb127ae028a6a0`). None contained paths matching `amharic`, `ethiopic`, `tigrinya` or `geez`. GitHub issue and PR searches for `Amharic OR Ethiopic OR Tigrinya OR "Ge'ez"` scoped to each repository returned zero results. These searches provide limited evidence about existing work because implementations and discussions can use other names.

Charabia's existing language enumeration includes `Amh`, and its script enumeration includes `Ethiopic`. The inspected language enumeration lacks a Tigrinya entry. Detection is delegated to `whatlang` 0.18.0 and can use a singleton language allowlist. An Amharic-specific upstream normalizer needs explicit language configuration or validated disambiguation of Ethiopic-script input. The existing code uses a lossy normalizer registration list and a `should_normalize` predicate to select the appropriate script and language. [Charabia source](https://github.com/meilisearch/charabia/blob/bc63b9860434f06cf78b51bb0eab00aaefb69f15/charabia/src/detection/script_language.rs).

The mainline Lucene Arabic and Persian normalization filters both extend `TokenFilter` and update token text through `CharTermAttribute`. Their source blobs are `8ac1b0deadcbb216a319001f93695539164130e1` and `23b3dd8ded86309d5742a95485086945f740ae77`. The ICU normalization filter uses ICU `Normalizer2`, with default NFKC case folding, at blob `0635edf015ca187be98a56dfde5c2a467141bce4`. The token stream test framework provides assertions for stream contents and attributes at blob `b21f9222dfb89718727552bcd9038e4ab2206945`. All four inspected source files contain Apache-2.0 licensing headers. These patterns inform a future separate adapter and its token-offset tests. [Lucene analysis sources](https://github.com/apache/lucene/tree/main/lucene/analysis).

## Preliminary engine findings

Default Meilisearch already retrieves the single-character synthetic spelling examples through typo tolerance. Strict lexical retrieval in SQLite, PostgreSQL and Meilisearch misses those examples. The synthetic multi-variant Meilisearch fixture shows an additional candidate behavior to test in real text. This evidence supports continued validation, but does not yet establish demand or a statistically significant advantage on a human-judged collection.
