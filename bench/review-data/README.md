# Spelling-equivalence pilot review

`spelling-round-01.jsonl` records eight grade-2 (same meaning) judgments supplied by one self-identified fluent Amharic reviewer. The reviewer is represented by a pseudonym. All eight displayed pairs were explicitly accepted. The third candidate was shown as the individual word pair rather than the longer generated phrase, so the actual displayed text is included for transparency.

These are preliminary spelling-equivalence judgments concerning specific examples. They are not independently double-reviewed relevance judgments, do not certify all vowel orders or language profiles, and do not establish retrieval performance on natural queries. They must not be used as a gold benchmark or training set.

To reproduce the candidate IDs, run `python -X utf8 -m bench.variants bench/smoke.json`. A second independent reviewer and a broader range of real words, including non-equivalent forms, are still needed.
