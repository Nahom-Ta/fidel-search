import unittest

from bench.review_form import render_review_form, sample_query_groups


class ReviewFormTests(unittest.TestCase):
    def test_sampling_is_deterministic_and_preserves_complete_groups(self):
        rows = [{"candidate_id": f"{q}-{doc}", "query": q, "task": "retrieval-relevance", "review_status": "pending"} for q in ("a", "b", "c") for doc in ("1", "2")]
        selected = sample_query_groups(rows, query_groups=2, seed=5)
        self.assertEqual(len(selected), 4)
        self.assertEqual(selected, sample_query_groups(list(reversed(rows)), query_groups=2, seed=5))
        self.assertEqual(len({row["query"] for row in selected}), 2)

    def test_html_escapes_article_text_in_json_script(self):
        html = render_review_form([{"candidate_id": "x", "document_text": "</script><script>alert(1)</script>&"}])
        self.assertIn(r"\u003c/script\u003e", html)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertNotIn("__CANDIDATES_JSON__", html)
