import tempfile
import unittest
from pathlib import Path

from fidel_search.index import SearchIndex


class SearchIndexTests(unittest.TestCase):
    def test_reopen_preserves_original_text_and_exact_ranking(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "search.sqlite"
            with SearchIndex(path) as index:
                index.add([{"id": "a", "text": "ሐብታሙ"}, {"id": "b", "text": "ሀብታሙ"}])
            with SearchIndex(path) as index:
                results = index.search("ሀብታሙ")
                self.assertEqual([(item.id, item.text, item.match) for item in results], [("b", "ሀብታሙ", "exact"), ("a", "ሐብታሙ", "normalized")])
            with self.assertRaises(ValueError):
                SearchIndex(path, language="ti")

    def test_update_and_remove(self):
        with SearchIndex(":memory:") as index:
            index.add([{"id": "a", "text": "ሐብታሙ"}])
            index.add([{"id": "a", "text": "ምሳሌ"}])
            self.assertEqual(index.search("ሀብታሙ"), [])
            self.assertEqual(index.search("ምሳሌ")[0].id, "a")
            self.assertTrue(index.remove("a"))
            self.assertFalse(index.remove("a"))
            self.assertEqual(index.search("ምሳሌ"), [])

    def test_batch_rolls_back_on_invalid_document(self):
        with SearchIndex(":memory:") as index:
            with self.assertRaises(ValueError):
                index.add([{"id": "a", "text": "ሰላም"}, {"id": "", "text": "invalid"}])
            self.assertEqual(index.search("ሰላም"), [])

    def test_numeral_search_is_opt_in(self):
        with SearchIndex(":memory:", numerals=True) as index:
            index.add([{"id": "a", "text": "ዓመት ፳፻፲፮"}])
            self.assertEqual(index.search("2016")[0].text, "ዓመት ፳፻፲፮")
        with SearchIndex(":memory:") as index:
            index.add([{"id": "a", "text": "ዓመት ፳፻፲፮"}])
            self.assertEqual(index.search("2016"), [])

    def test_search_limit_and_input_syntax(self):
        with SearchIndex(":memory:") as index:
            index.add([{"id": "a", "text": "one"}, {"id": "b", "text": "one"}])
            self.assertEqual(len(index.search("one", limit=1)), 1)
            self.assertEqual(index.search('" OR *'), [])
            with self.assertRaises(ValueError):
                index.search("one", limit=0)
