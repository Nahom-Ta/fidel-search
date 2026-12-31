# Draft upstream proposal: Amharic-specific normalization

Status: draft for review. Not yet posted upstream.

## Motivation

Ethiopic text in Amharic contains several spelling variants that can refer to the same word. A query using `ሐብታሙ` may fail to match an indexed spelling `ሀብታሙ` under exact lexical matching. The Charabia normalizer pipeline appears to have no dedicated Ethiopic normalization implementation at the revision reviewed.

Meilisearch's default typo tolerance matches this single-character smoke example already. A five-article source-occurrence diagnostic found 26/79 known source articles for generated two-letter variants with default typo tolerance and 79/79 after normalization. Eleven additional articles reproduced the improvement from 56/92 to 92/92. Standard and ICU OpenSearch analyzers retrieved 0/79 raw variant sources and 79/79 folded sources in the initial five-article collection. Raw character-bigram BM25 already retrieved all variant sources, making relevance and rank comparisons important. The current evidence supports further validation, and the blinded human relevance collection remains pending. [Phase 0 validation report](phase0-report.md).

## Proposed scope

Introduce a narrowly scoped, opt-in or language-gated normalizer that folds documented Amharic letter families, preserving the original token offsets and respecting the lossy normalization setting. Do not enable Amharic-specific folding for unknown-language or Tigrinya tokens. Normalization should not remove or reorder original segments.

## Validation before submission

Confirm language detection and user configuration behavior, native-speaker review of rule tables, existing maintainers' preferences, exact query behavior, and a benchmark against the default pipeline. Include token-map tests and representative Amharic benchmark texts. Seek maintainer feedback before implementing or publishing an upstream PR.

Charabia's `Language::Amh` and `Script::Ethiopic` already exist, while Tigrinya is absent from the language enumeration at the reviewed revision. The proposal therefore requires explicit Amharic language selection or validated disambiguation before enabling any shared-script letter folding. [Detection source](https://github.com/meilisearch/charabia/blob/bc63b9860434f06cf78b51bb0eab00aaefb69f15/charabia/src/detection/script_language.rs).
