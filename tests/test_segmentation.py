import unittest
from pathlib import Path

from fidel_search.segmentation import segment


class SegmentationTests(unittest.TestCase):
    def test_shared_vectors_and_losslessness(self):
        vectors = Path(__file__).resolve().parents[1] / "spec/vectors/segmentation.tsv"
        for line in vectors.read_text(encoding="utf-8").splitlines()[1:]:
            text, expected = line.split("\t")
            parts = segment(text)
            self.assertEqual(",".join(f"{kind}:{len(part)}" for kind, part in parts), expected)
            self.assertEqual("".join(part for _, part in parts), text)

    def test_whitespace_and_combining_characters(self):
        text = "e\u0301\t\n፡ሐ\x1c"
        self.assertEqual(segment(text), [("text", "e\u0301"), ("separator", "\t\n፡"), ("text", "ሐ\x1c")])
        self.assertEqual(segment(""), [])
