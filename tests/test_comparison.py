import unittest

from bench.compare import paired_comparison
from fidel_search.benchmark import score, validate_fixture


def row(query, source, value):
    return {"query": query, "kind": "variant", "source_id": source, "metrics": {"ndcg_at_10": value}}


class GradedMetricTests(unittest.TestCase):
    def test_more_relevant_document_should_rank_first(self):
        grades = {"a": 1, "b": 2, "c": 0}
        self.assertEqual(score(["b", "a"], grades)["ndcg_at_10"], 1)
        self.assertLess(score(["a", "b"], grades)["ndcg_at_10"], 1)
        self.assertEqual(score(["c"], grades)["recall_at_100"], 0)

    def test_no_positive_judgments(self):
        self.assertEqual(score(["a"], {"a": 0})["ndcg_at_10"], 0)
        with self.assertRaises(ValueError):
            score(["a"], {"a": True})

    def test_judgment_coverage_distinguishes_zero_grade_and_unknown(self):
        result = score(["positive", "negative", "unknown", "positive"], {"positive": 2, "negative": 0})
        self.assertEqual(result["returned_count_at_10"], 3)
        self.assertEqual(result["unjudged_count_at_10"], 1)
        self.assertAlmostEqual(result["judged_fraction_at_10"], 2 / 3)
        self.assertEqual(score([], {})["judged_fraction_at_10"], 0)

    def test_fixture_rejects_unrecognized_document(self):
        fixture = {"documents": [{"id": "a", "text": "text"}], "queries": [{"query": "text", "kind": "exact", "grades": {"missing": 2}}]}
        with self.assertRaises(ValueError):
            validate_fixture(fixture)
        fixture["queries"][0]["grades"] = {"a": 2}
        self.assertEqual(validate_fixture(fixture), fixture)


class ComparisonTests(unittest.TestCase):
    def test_variants_are_grouped(self):
        baseline = [row("x", "doc1", 0), row("y", "doc1", 0), row("z", "doc2", 1)]
        improved = [row("x", "doc1", 1), row("y", "doc1", 1), row("z", "doc2", 1)]
        result = paired_comparison(baseline, improved, samples=100)
        self.assertEqual(result["independent_groups"], 2)
        self.assertEqual(result["mean_group_delta"], 0.5)
        self.assertEqual(result["p_value"], 1.0)

    def test_unchanged_results_have_no_effect(self):
        baseline = [row("x", "doc1", 1), row("y", "doc2", 0)]
        result = paired_comparison(baseline, baseline, samples=100)
        self.assertEqual(result["bootstrap_ci_95"], [0, 0])
        self.assertEqual(result["p_value"], 1)

    def test_misaligned_queries_rejected(self):
        with self.assertRaises(ValueError):
            paired_comparison([row("x", "doc", 0)], [row("y", "doc", 1)], samples=100)
