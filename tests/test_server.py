import http.client
import json
import queue
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

from fidel_search.index import SearchIndex
from fidel_search.server import SearchServer


class LocalServerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "documents.sqlite"
        with SearchIndex(self.path, romanized=True) as index:
            index.add([{"id": "greeting", "text": "ሰላም <script>alert(1)</script>"}])
        ready = queue.Queue()

        def run_server():
            try:
                with SearchIndex(self.path, romanized=True, read_only=True) as index:
                    with SearchServer(index, 0) as server:
                        ready.put(server)
                        server.serve_forever(poll_interval=0.02)
            except Exception as error:
                ready.put(error)

        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()
        self.server = ready.get(timeout=10)
        if isinstance(self.server, Exception):
            raise self.server
        self.addCleanup(thread.join, 5)
        self.addCleanup(self.server.shutdown)

    def request(self, path, *, headers=None, method="GET"):
        with_connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            with_connection.request(method, path, headers=headers or {})
            response = with_connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            with_connection.close()

    def test_search_preserves_original_and_match_type(self):
        for query, match in [("ሰላም", "exact"), ("selam", "romanized")]:
            code, headers, body = self.request("/api/search?" + urlencode({"q": query}))
            self.assertEqual(code, 200)
            self.assertEqual(headers["Cache-Control"], "no-store")
            self.assertEqual(json.loads(body)["results"], [{"id": "greeting", "text": "ሰላም <script>alert(1)</script>", "match": match}])

    def test_validation_and_local_origin(self):
        for path in ["/api/search", "/api/search?q=hi&limit=101", "/api/search?q=a&q=b", "/api/search?q=%FF", "/api/search?q=x&unexpected=y"]:
            self.assertEqual(self.request(path)[0], 400, path)
        self.assertEqual(self.request("/api/search?q=selam", headers={"Host": "external.example"})[0], 403)
        self.assertEqual(self.request("/api/search?q=selam", headers={"Origin": "https://external.example"})[0], 403)
        self.assertEqual(self.request("/api/search?q=selam", headers={"Sec-Fetch-Site": "cross-site"})[0], 403)
        self.assertEqual(self.request("/api/search", method="POST")[0], 501)
        self.assertEqual(self.request("/../index.py")[0], 404)

    def test_client_assets(self):
        for path, content_type in [("/", "text/html"), ("/client.js", "text/javascript"), ("/client.css", "text/css")]:
            code, headers, body = self.request(path)
            self.assertEqual(code, 200)
            self.assertTrue(headers["Content-Type"].startswith(content_type))
            self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
            self.assertTrue(body)

    def test_existing_database_is_read_only(self):
        with SearchIndex(self.path, romanized=True, read_only=True) as index:
            with self.assertRaises(sqlite3.OperationalError):
                index.remove("greeting")
            self.assertEqual(index.search("selam")[0].id, "greeting")
        with self.assertRaises(ValueError):
            SearchIndex(self.path, read_only=True)
        missing = self.path.with_name("missing.sqlite")
        with self.assertRaises(sqlite3.OperationalError):
            SearchIndex(missing, read_only=True)
        self.assertFalse(missing.exists())

    def test_server_startup_avoids_dns_lookup(self):
        with SearchIndex(self.path, romanized=True, read_only=True) as index:
            with patch("socket.getfqdn", side_effect=AssertionError("Unexpected DNS lookup")):
                with SearchServer(index, 0) as server:
                    self.assertEqual(server.server_name, "127.0.0.1")
                    self.assertGreater(server.server_port, 0)
