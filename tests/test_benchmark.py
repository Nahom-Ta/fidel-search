import unittest

from fidel_search.benchmark import evaluate, score


class BenchmarkTests(unittest.TestCase):
    def test_metrics_penalize_wrong_first_result(self):
        metrics = score(["irrelevant", "relevant"], {"relevant"})
        self.assertEqual(metrics["recall_at_100"], 1.0)
        self.assertEqual(metrics["mrr_at_10"], 0.5)
        self.assertLess(metrics["ndcg_at_10"], 1.0)

    def test_exact_first_preserves_exact_spelling(self):
        # Artificial collision: the two spellings identify different records.
        docs = [{"id": "1", "text": "ሐብታሙ"}, {"id": "2", "text": "ሀብታሙ"}]
        queries = [{"query": "ሀብታሙ", "kind": "exact", "relevant": ["2"]}]
        folded = evaluate(docs, queries, mode="folded")
        exact_first = evaluate(docs, queries, mode="exact_first")
        self.assertEqual(folded["queries"][0]["found"], ["1", "2"])
        self.assertEqual(exact_first["queries"][0]["found"], ["2", "1"])

    def test_normalized_fallback_finds_variant(self):
        docs = [{"id": "1", "text": "ሀብታሙ"}]
        queries = [{"query": "ሐብታሙ", "kind": "variant", "relevant": ["1"]}]
        self.assertEqual(evaluate(docs, queries, mode="raw")["metrics"]["all"]["recall_at_100"], 0)
        self.assertEqual(evaluate(docs, queries, mode="exact_first")["metrics"]["all"]["recall_at_100"], 1)
