import csv
import unittest
from pathlib import Path

from fidel_search.numerals import normalize_numerals, parse_ethiopic_number


class NumeralTests(unittest.TestCase):
    def test_shared_vectors(self):
        path = Path(__file__).parent.parent / "spec" / "vectors" / "numerals.tsv"
        with path.open(encoding="utf-8", newline="") as vectors:
            for case in csv.DictReader(vectors, delimiter="\t"):
                with self.subTest(case=case):
                    self.assertEqual(normalize_numerals(case["input"]), case["expected"])

    def test_invalid_and_oversized(self):
        for text in ("", "123", "፩፩", "፻" * 1000, "፼፼"):
            self.assertIsNone(parse_ethiopic_number(text))
