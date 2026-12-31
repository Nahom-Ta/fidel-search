"""Read-only HTTP client interface for an existing local index."""

import json
import sqlite3
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.resources import files
from socketserver import TCPServer
from urllib.parse import parse_qs, urlsplit

from .index import SearchIndex


class SearchServer(HTTPServer):
    def __init__(self, index: SearchIndex, port: int):
        self.index = index
        super().__init__(("127.0.0.1", port), SearchHandler)

    def server_bind(self):
        # HTTPServer.server_bind performs a reverse DNS lookup. The service
        # already has a fixed loopback address and can start without DNS.
        TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address


class SearchHandler(BaseHTTPRequestHandler):
    server: SearchServer

    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def log_message(self, *_):
        # Query strings can contain private document searches.
        pass

    def _send(self, status: int, content_type: str, body: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, body):
        self._send(status, "application/json; charset=utf-8", json.dumps(body, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        expected_host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get_all("Host") != [expected_host]:
            self._json(403, {"error": "Use the local server address"})
            return
        if self.headers.get("Sec-Fetch-Site") == "cross-site" or self.headers.get("Origin", f"http://{expected_host}") != f"http://{expected_host}":
            self._json(403, {"error": "Cross-origin requests are disabled"})
            return
        try:
            url = urlsplit(self.path)
        except ValueError:
            self._json(400, {"error": "Invalid request URL"})
            return
        assets = {
            "/": ("index.html", "text/html"),
            "/client.js": ("client.js", "text/javascript"),
            "/client.css": ("client.css", "text/css"),
        }
        if not url.netloc and not url.scheme and url.path in assets:
            name, content_type = assets[url.path]
            body = files("fidel_search").joinpath("web", name).read_bytes()
            self._send(200, f"{content_type}; charset=utf-8", body)
        elif not url.netloc and not url.scheme and url.path == "/api/search":
            self._search(url.query)
        else:
            self._json(404, {"error": "Unknown endpoint"})

    def _search(self, query_string: str):
        try:
            parameters = parse_qs(query_string, keep_blank_values=True, max_num_fields=2, errors="strict")
            if set(parameters) - {"q", "limit"} or any(len(values) != 1 for values in parameters.values()):
                raise ValueError("Use one q and optional limit parameter")
            query = parameters.get("q", [""])[0]
            if len(query) > 1024:
                raise ValueError("Query is limited to 1024 characters")
            limit = int(parameters.get("limit", ["10"])[0])
            results = self.server.index.search(query, limit=limit)
        except ValueError as error:
            self._json(400, {"error": str(error)})
            return
        except sqlite3.Error:
            self._json(503, {"error": "Search index is unavailable"})
            return
        self._json(200, {"results": [asdict(result) for result in results]})


def serve_index(index: SearchIndex, port: int = 8765):
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535")
    with SearchServer(index, port) as server:
        print(f"Fidel Search: http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
