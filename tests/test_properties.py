import unittest
from unicodedata import normalize as unicode_normalize

from fidel_search.normalization import normalize
from fidel_search.numerals import normalize_numerals
from fidel_search.segmentation import segment


class UnicodePropertiesTests(unittest.TestCase):
    def check_invariants(self, text):
        slices = segment(text)
        self.assertEqual("".join(part for _, part in slices), text)
        self.assertTrue(all(part for _, part in slices))
        self.assertTrue(all(left[0] != right[0] for left, right in zip(slices, slices[1:])))
        for language in ("am", "ti"):
            for fold_homophones in (False, True):
                options = dict(language=language, fold_homophones=fold_homophones)
                folded = normalize(text, **options)
                self.assertEqual(normalize(folded, **options), folded)
                if not any("\u1200" <= c <= "\u137f" for c in text):
                    self.assertEqual(folded, unicode_normalize("NFC", text))
        numbers = normalize_numerals(text)
        self.assertEqual(normalize_numerals(numbers), numbers)

    def test_all_unicode_scalar_values_in_sequence(self):
        text = "".join(chr(point) for point in range(0x110000) if not 0xD800 <= point <= 0xDFFF)
        self.check_invariants(text)

    def test_deterministic_mixed_script_sequences(self):
        alphabet = "".join(chr(point) for point in range(0x1200, 0x1380))
        alphabet += "".join(chr(point) for point in range(0x300, 0x370))
        alphabet += "\0\n\t0١Ⅳ😀abcé\u200d"
        state = 2026
        for length in range(512):
            characters = []
            for _ in range(length):
                state = (state * 6364136223846793005 + 1) % (1 << 64)
                characters.append(alphabet[(state >> 32) % len(alphabet)])
            self.check_invariants("".join(characters))
