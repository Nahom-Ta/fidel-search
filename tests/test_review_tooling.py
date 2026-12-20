import unittest

from bench.reviews import review_summary
from bench.variants import generate_variants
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
