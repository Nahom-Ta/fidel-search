# Draft upstream proposal: Amharic-specific normalization

Status: draft for review. Not yet posted upstream.

## Motivation

Ethiopic text in Amharic contains several spelling variants that can refer to the same word. A query using `ሐብታሙ` may fail to match an indexed spelling `ሀብታሙ` under exact lexical matching. The Charabia normalizer pipeline appears to have no dedicated Ethiopic normalization implementation at the revision reviewed.

Meilisearch's default typo tolerance matches this single-character smoke example already. Artificial sequences with multiple equivalence changes exposed a difference from generic typo matching, but meaningful relevance improvements still require a native-reviewed corpus and default-engine comparison before submitting this proposal.

## Proposed scope

Introduce a narrowly scoped, opt-in or language-gated normalizer that folds documented Amharic letter families, preserving the original token offsets and respecting the lossy normalization setting. Do not enable Amharic-specific folding for unknown-language or Tigrinya tokens. Normalization should not remove or reorder original segments.

## Validation before submission

Confirm language detection and user configuration behavior, native-speaker review of rule tables, existing maintainers' preferences, exact query behavior, and a benchmark against the default pipeline. Include token-map tests and representative Amharic benchmark texts. Seek maintainer feedback before implementing or publishing an upstream PR.
