import unittest
import csv
from pathlib import Path

from fidel_search.normalization import normalize


class NormalizationTests(unittest.TestCase):
    def test_shared_conformance_vectors(self):
        path = Path(__file__).parent.parent / "spec" / "vectors" / "normalization.tsv"
        with path.open(encoding="utf-8", newline="") as vectors:
            for case in csv.DictReader(vectors, delimiter="\t"):
                with self.subTest(case=case):
                    options = {"language": case["language"], "fold_homophones": case["fold"] == "true"}
                    actual = normalize(case["input"], **options)
                    self.assertEqual(actual, case["expected"])
                    self.assertEqual(normalize(actual, **options), actual)

    def test_amharic_variants(self):
        self.assertEqual(normalize("ሐብታሙ ኀብታሙ ሠላም ፀሐፊ"), "ሀብታሙ ሀብታሙ ሰላም ጸሀፊ")

    def test_tigrinya_preserves_distinctions(self):
        self.assertEqual(normalize("ሓደ፡ሐ", language="ti"), "ሓደ ሐ")

    def test_idempotence_and_mixed_text(self):
        source = "hello ሐ፡፩ ዐ café"
        result = normalize(source)
        self.assertEqual(result, "hello ሀ ፩ ዐ café")
        self.assertEqual(normalize(result), result)

    def test_opt_out(self):
        self.assertEqual(normalize("ሐ፡ሠ", fold_homophones=False), "ሐ ሠ")

    def test_invalid_language(self):
        with self.assertRaises(ValueError):
            normalize("hello", language="en")
