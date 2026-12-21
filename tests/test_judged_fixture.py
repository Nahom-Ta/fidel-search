import unittest

from bench.judged_fixture import build_judged_fixture
from bench.relevance_pool import build_relevance_pool
from fidel_search.benchmark import validate_fixture


class JudgedFixtureTests(unittest.TestCase):
    def setUp(self):
        self.source = {"documents": [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}], "queries": [
            {"query": "x", "kind": "source-probe", "source_id": "a"},
            {"query": "x", "kind": "source-probe", "source_id": "b"},
            {"query": "y", "kind": "original-source-probe", "source_id": "b"},
        ]}
        self.candidates = build_relevance_pool(self.source, {"raw": [{**q, "ids": ["a", "b"]} for q in self.source["queries"]]})

    def judgments(self):
        return [{"candidate_id": row["candidate_id"], "reviewer_id": reviewer, "grade": 2 if row["document_id"] == "a" else 0} for row in self.candidates for reviewer in ("r1", "r2")]

    def test_complete_pairs_export_once_and_group_correlated_queries(self):
        fixture, report = build_judged_fixture(self.source, self.candidates, self.judgments())
        self.assertEqual(report["queries_exported"], 2)
        self.assertEqual([q["source_id"] for q in fixture["queries"]], ["a", "a"])
        self.assertEqual(fixture["queries"][0]["grades"], {"a": 2, "b": 0})
        validate_fixture(fixture)

    def test_incomplete_pairs_are_excluded_without_losing_other_queries(self):
        judgments = self.judgments()
        missing = next(row for row in self.candidates if row["query"] == "x")
        judgments = [row for row in judgments if not (row["candidate_id"] == missing["candidate_id"] and row["reviewer_id"] == "r2")]
        fixture, report = build_judged_fixture(self.source, self.candidates, judgments)
        self.assertEqual([q["query"] for q in fixture["queries"]], ["y"])
        self.assertEqual(report["queries_unresolved"], ["x"])

    def test_stale_document_is_rejected(self):
        self.candidates[0]["document_text"] = "Changed"
        with self.assertRaisesRegex(ValueError, "differs"):
            build_judged_fixture(self.source, self.candidates, [])
