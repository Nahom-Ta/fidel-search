import unittest
from unittest.mock import patch
import io
import json

from bench.wikipedia_corpus import fetch_page
from bench.source_probe import build_probe_fixture


class WikipediaCorpusTests(unittest.TestCase):
    def test_revision_attribution_and_plain_text(self):
        response = {"parse": {"pageid": 7, "revid": 18, "title": "ሰላም", "text": "<p>ሰላም <sup>[1]</sup>ዓለም</p><p>English only</p><p>ሁለተኛ</p>"}}
        with patch("bench.wikipedia_corpus.urlopen") as opener:
            opener.return_value.__enter__.return_value = io.BytesIO(json.dumps(response).encode())
            doc = fetch_page("ሰላም", paragraph_limit=1)
        self.assertEqual(doc["id"], "amwiki-7-18")
        self.assertEqual(doc["text"], "ሰላም ዓለም")
        self.assertEqual(doc["source_url"], "https://am.wikipedia.org/w/index.php?oldid=18")
        self.assertEqual(doc["license"], "CC-BY-SA-4.0")

    def test_api_failure_is_explicit(self):
        with patch("bench.wikipedia_corpus.urlopen") as opener:
            opener.return_value.__enter__.return_value = io.BytesIO(b'{"error":{"code":"missingtitle"}}')
            with self.assertRaisesRegex(ValueError, "missingtitle"):
                fetch_page("invalid")

    def test_pinned_revision_mismatch_is_rejected(self):
        response = {"parse": {"pageid": 7, "revid": 18}}
        with patch("bench.wikipedia_corpus.urlopen") as opener:
            opener.return_value.__enter__.return_value = io.BytesIO(json.dumps(response).encode())
            with self.assertRaisesRegex(ValueError, "Requested revision 19"):
                fetch_page(revision=19)
        self.assertIn("oldid=19", opener.call_args.args[0].full_url)

    def test_source_probe_preserves_provenance_and_pending_status(self):
        pool = {"documents": [{"id": "doc", "text": "ጸሐፊ", "license": "CC-BY-SA-4.0"}], "queries": []}
        fixture = build_probe_fixture(pool)
        self.assertEqual(fixture["documents"], pool["documents"])
        self.assertEqual(fixture["review_status"], "unjudged source occurrence diagnostic")
        self.assertEqual(len(fixture["queries"]), 2)
        self.assertTrue(all(item["relevant"] == ["doc"] for item in fixture["queries"]))

    def test_original_controls_are_deduplicated(self):
        pool = {"documents": [{"id": "doc", "text": "ጸሐፊ ጸሐፊ"}], "queries": []}
        fixture = build_probe_fixture(pool, with_originals=True)
        controls = [item for item in fixture["queries"] if item["kind"] == "original-source-probe"]
        self.assertEqual(controls, [{"query": "ጸሐፊ", "source_id": "doc", "kind": "original-source-probe", "relevant": ["doc"]}])
