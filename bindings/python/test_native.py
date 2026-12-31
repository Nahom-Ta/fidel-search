"""Conformance checks for the installed optional native extension."""

import csv
import unittest
from pathlib import Path

import fidel_search_native as native
from fidel_search.normalization import normalize
from fidel_search.numerals import normalize_numerals
from fidel_search.romanization import romanize
from fidel_search.segmentation import segment


VECTORS = Path(__file__).resolve().parents[2] / "spec" / "vectors"


class NativeTests(unittest.TestCase):
    def test_normalization_vectors(self):
        with (VECTORS / "normalization.tsv").open(encoding="utf-8") as source:
            for case in csv.DictReader(source, delimiter="\t"):
                options = dict(language=case["language"], fold_homophones=case["fold"] == "true")
                self.assertEqual(native.normalize(case["input"], **options), case["expected"])
                self.assertEqual(native.normalize(case["input"], **options), normalize(case["input"], **options))

    def test_numerals_and_segmentation(self):
        for filename, native_function, python_function in (
            ("numerals.tsv", native.normalize_numerals, normalize_numerals),
            ("segmentation.tsv", native.segment, segment),
        ):
            for line in (VECTORS / filename).read_text(encoding="utf-8").splitlines()[1:]:
                text, _ = line.split("\t")
                self.assertEqual(native_function(text), python_function(text))

    def test_mixed_input_and_invalid_language(self):
        text = "e\u0301\0፡ሐ፣፩\n🙂"
        self.assertEqual(native.normalize(text), normalize(text))
        self.assertEqual(native.segment(text), segment(text))
        with self.assertRaises(ValueError):
            native.normalize(text, language="en")

    def test_romanization_vectors(self):
        for line in (VECTORS / "romanization.tsv").read_text(encoding="utf-8").splitlines()[1:]:
            text, scholarly, informal = line.split("\t")
            self.assertEqual(native.romanize(text), scholarly)
            self.assertEqual(native.romanize(text, style="informal"), informal)
            self.assertEqual(native.romanize(text), romanize(text))
        with self.assertRaises(ValueError):
            native.romanize("ሰላም", style="unknown")
