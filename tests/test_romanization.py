import unittest
from pathlib import Path

from fidel_search.romanization import romanize


class RomanizationTests(unittest.TestCase):
    def test_shared_vectors(self):
        path = Path(__file__).resolve().parents[1] / "spec/vectors/romanization.tsv"
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            text, scholarly, informal = line.split("\t")
            self.assertEqual(romanize(text), scholarly)
            self.assertEqual(romanize(text, style="informal"), informal)

    def test_invalid_style(self):
        with self.assertRaises(ValueError):
            romanize("ሰላም", style="unknown")
