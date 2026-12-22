import unittest

from bench.ngram import evaluate_ngram, ngrams


class NgramTests(unittest.TestCase):
    def test_word_boundaries_and_short_words(self):
        self.assertEqual(ngrams("ሀ፡ሰ"), {"^ሀ$": 1, "^ሰ$": 1})
        self.assertEqual(ngrams("a b", length=5), {"^a$": 1, "^b$": 1})
        self.assertEqual(ngrams("፡"), {})

    def test_folded_match_and_stable_ties(self):
        fixture = {"documents": [{"id": "b", "text": "ጸሐፊ"}, {"id": "a", "text": "ጸሐፊ"}, {"id": "c", "text": "ቡና"}], "queries": [{"query": "ፀሀፊ", "kind": "variant", "relevant": ["a", "b"]}]}
        self.assertEqual(evaluate_ngram(fixture, folded=True)[0]["ids"], ["a", "b"])
        self.assertEqual(evaluate_ngram(fixture, folded=False)[0]["ids"], [])

    def test_no_overlap_or_empty_grams_returns_no_results(self):
        fixture = {"documents": [{"id": "a", "text": "፡"}], "queries": [{"query": "hello", "kind": "exact", "relevant": ["a"]}]}
        self.assertEqual(evaluate_ngram(fixture)[0]["ids"], [])

    def test_exact_first_prioritizes_whole_original_phrase(self):
        fixture = {"documents": [{"id": "a", "text": "ሐብታሙ"}, {"id": "b", "text": "ሀብታሙ"}, {"id": "c", "text": "ሀብታሙን"}], "queries": [{"query": "ሀብታሙ", "kind": "exact", "relevant": ["b"]}]}
        self.assertEqual(evaluate_ngram(fixture, folded=True)[0]["ids"][:2], ["a", "b"])
        self.assertEqual(evaluate_ngram(fixture, folded=True, exact_first=True)[0]["ids"][0], "b")
