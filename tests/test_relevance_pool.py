import unittest

from bench.relevance_pool import build_relevance_pool


class RelevancePoolTests(unittest.TestCase):
    def test_pool_is_deduplicated_blind_and_includes_source(self):
        query = {"query": "word", "kind": "source-probe", "source_id": "a"}
        fixture = {"documents": [{"id": name, "text": name} for name in ("a", "b", "c")], "queries": [query]}
        runs = {"raw": [{**query, "ids": ["b", "c"]}], "folded": [{**query, "ids": ["b"]}]}
        pool = build_relevance_pool(fixture, runs, depth=1)
        self.assertEqual({row["document_id"] for row in pool}, {"a", "b"})
        self.assertTrue(all(row["review_status"] == "pending" and "grade" not in row and "source_id" not in row for row in pool))
        self.assertEqual(pool, build_relevance_pool(fixture, dict(reversed(list(runs.items()))), depth=1))

    def test_misaligned_runs_are_rejected(self):
        fixture = {"documents": [{"id": "a", "text": "a"}], "queries": [{"query": "x", "kind": "source-probe", "source_id": "a"}]}
        with self.assertRaisesRegex(ValueError, "align"):
            build_relevance_pool(fixture, {"raw": [{"query": "y", "kind": "source-probe", "source_id": "a", "ids": []}]})
