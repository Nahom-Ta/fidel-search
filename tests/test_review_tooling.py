import unittest

from bench.reviews import merge_review_exports, review_summary
from bench.variants import generate_multi_variants, generate_variants, generate_word_candidates
from fidel_search.normalization import normalize


class VariantTests(unittest.TestCase):
    def test_variants_are_deterministic_and_traceable(self):
        variants = generate_variants("doc", "ሀ፡ሰ")
        self.assertEqual([item.query for item in variants], ["ሐ፡ሰ", "ኀ፡ሰ", "ሀ ሰ", "ሀ፡ሠ"])
        self.assertEqual(len({item.candidate_id for item in variants}), len(variants))
        self.assertEqual(variants, generate_variants("doc", "ሀ፡ሰ"))
        for variant in variants:
            self.assertEqual(normalize(variant.query), normalize(variant.original))
            self.assertEqual(variant.to_record()["review_status"], "pending")

    def test_language_and_limit(self):
        self.assertEqual([item.query for item in generate_variants("doc", "ሐ፡ሠ", "ti")], ["ሐ ሠ"])
        self.assertEqual(len(generate_variants("doc", "ሀ" * 1000, limit=3)), 3)
        self.assertEqual(generate_variants("doc", "ሀ", limit=0), [])

    def test_multi_variants_preserve_order_and_provenance(self):
        variants = generate_multi_variants("doc", "ሀ፡ሰጸ", limit=3)
        self.assertEqual(len(variants), 3)
        self.assertEqual(variants[0].positions, (0, 2))
        self.assertEqual(variants[0].rule_ids, ("AM-H", "AM-S"))
        self.assertEqual(len({item.candidate_id for item in variants}), 3)
        self.assertEqual(variants, generate_multi_variants("doc", "ሀ፡ሰጸ", limit=3))
        for item in variants:
            self.assertEqual(normalize(item.query), normalize(item.original))
            self.assertEqual(item.to_record()["review_status"], "pending")
            self.assertEqual(sum(a != b for a, b in zip(item.original, item.query)), 2)

    def test_multi_variants_are_bounded_and_language_specific(self):
        variants = generate_multi_variants("doc", "ሀ" * 1000, limit=2, changes=3)
        self.assertEqual(len(variants), 2)
        self.assertEqual(len(variants[0].positions), 3)
        self.assertEqual(generate_multi_variants("doc", "ሀሰጸ", "ti"), [])
        self.assertEqual(generate_multi_variants("doc", "ሀ", limit=2), [])

    def test_word_candidates_deduplicate_and_share_article_source(self):
        variants = generate_word_candidates("article", "ጸሐፊ፡ጸሐፊ። ሀሰጸ", limit=3)
        self.assertEqual(len(variants), 3)
        self.assertEqual([item.original for item in variants], ["ጸሐፊ", "ጸሐፊ", "ሀሰጸ"])
        self.assertTrue(all(item.source_id == "article" for item in variants))
        self.assertEqual(len({item.candidate_id for item in variants}), 3)


class ReviewTests(unittest.TestCase):
    def test_agreement_and_conflicts(self):
        candidates = [{"candidate_id": str(i)} for i in range(3)]
        judgments = [{"candidate_id": str(i), "reviewer_id": reviewer, "grade": grade} for i, pair in enumerate([(2, 2), (0, 0), (1, 2)]) for reviewer, grade in zip(("a", "b"), pair)]
        result = review_summary(candidates, judgments)
        self.assertEqual(result["agreed_gold"], {"0": 2, "1": 0})
        self.assertEqual(result["conflicts"], ["2"])
        self.assertAlmostEqual(result["cohens_kappa"], 0.5)
        self.assertEqual(result["double_review_coverage"], 1)

    def test_unreviewed_data_is_not_gold(self):
        candidates = [{"candidate_id": "x"}, {"candidate_id": "y"}]
        result = review_summary(candidates, [{"candidate_id": "x", "reviewer_id": "a", "grade": 2}])
        self.assertEqual(result["agreed_gold"], {})
        self.assertIsNone(result["cohens_kappa"])

    def test_same_reviewer_cannot_double_review(self):
        item = {"candidate_id": "x", "reviewer_id": "a", "grade": 2}
        with self.assertRaises(ValueError):
            review_summary([{"candidate_id": "x"}], [item, item])

    def test_merge_repeated_exports_without_duplicate_votes(self):
        candidates = [{"candidate_id": "x"}, {"candidate_id": "y"}]
        first = {"candidate_id": "x", "reviewer_id": "a", "grade": 2}
        second = {"candidate_id": "y", "reviewer_id": "a", "grade": 0}
        independent = {"candidate_id": "x", "reviewer_id": "b", "grade": 2}
        merged = merge_review_exports(candidates, [[first], [first, second], [independent]])
        self.assertEqual(merged, [first, independent, second])
        self.assertEqual(review_summary(candidates, merged)["agreed_gold"], {"x": 2})

    def test_merge_rejects_conflicting_updates_and_unknown_candidates(self):
        candidates = [{"candidate_id": "x"}]
        first = {"candidate_id": "x", "reviewer_id": "a", "grade": 2}
        with self.assertRaises(ValueError):
            merge_review_exports(candidates, [[first], [{**first, "grade": 1}]])
        with self.assertRaises(ValueError):
            merge_review_exports(candidates, [[{**first, "candidate_id": "unknown"}]])
