"""Persistent offline lexical search over original and normalized documents."""

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from .benchmark import phrase
from .normalization import normalize
from .numerals import normalize_numerals
from .romanization import romanize


@dataclass(frozen=True)
class SearchResult:
    """The original document and the strongest matching search path."""

    id: str
    text: str
    match: str


class SearchIndex:
    """SQLite-backed document index with conservative exact-first ranking.

    A single transaction updates both FTS indexes and the original text.
    Index configuration is persisted so reopened databases cannot silently
    normalize documents and queries using different options.
    """

    def __init__(self, path: Path | str, *, language: str = "am", numerals: bool = False, romanized: bool = False, read_only: bool = False):
        if language not in {"am", "ti"}:
            raise ValueError("Unsupported language")
        if romanized and language != "am":
            raise ValueError("Romanized search requires the Amharic profile")
        self.language = language
        self.numerals = numerals
        self.romanized = romanized
        location = Path(path).resolve().as_uri() + "?mode=ro" if read_only else path
        self.connection = sqlite3.connect(location, timeout=10, uri=read_only)
        try:
            if read_only:
                self._check_configuration()
            else:
                self._initialize()
        except Exception:
            self.connection.close()
            raise

    def _expected_configuration(self) -> dict[str, str]:
        expected = {"schema": "1", "language": self.language, "numerals": str(self.numerals)}
        if self.romanized:
            expected["romanized"] = "True"
        return expected

    def _check_configuration(self) -> None:
        existing = dict(self.connection.execute("SELECT key, value FROM config"))
        if existing != self._expected_configuration():
            raise ValueError(f"Index configuration does not match: {existing}")

    def _initialize(self) -> None:
        with self.connection:
            self.connection.execute("BEGIN IMMEDIATE")
            self.connection.execute("CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            expected = self._expected_configuration()
            existing = dict(self.connection.execute("SELECT key, value FROM config"))
            if existing and existing != expected:
                raise ValueError(f"Index configuration does not match: {existing}")
            if not existing:
                self.connection.executemany("INSERT INTO config VALUES (?, ?)", expected.items())
            self.connection.execute("CREATE TABLE IF NOT EXISTS docs (rowid INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, text TEXT NOT NULL)")
            self.connection.execute("CREATE VIRTUAL TABLE IF NOT EXISTS raw_docs USING fts5(text)")
            self.connection.execute("CREATE VIRTUAL TABLE IF NOT EXISTS folded_docs USING fts5(text)")
            if self.romanized:
                self.connection.execute("CREATE VIRTUAL TABLE IF NOT EXISTS romanized_docs USING fts5(scholarly, informal)")

    def _normalize(self, text: str) -> str:
        folded = normalize(text, language=self.language)
        return normalize_numerals(folded) if self.numerals else folded

    @staticmethod
    def _romanized_forms(text: str) -> tuple[str, str]:
        separated = text.replace("፡", " ")
        return romanize(separated), romanize(separated, style="informal")

    def add(self, documents) -> int:
        """Atomically insert or replace documents by their stable string ID."""
        count = 0
        with self.connection:
            self.connection.execute("BEGIN IMMEDIATE")
            for document in documents:
                doc_id, text = document["id"], document["text"]
                if not isinstance(doc_id, str) or not doc_id.strip():
                    raise ValueError("Document ID must be a nonempty string")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError("Document text must be nonempty")
                self.connection.execute("INSERT INTO docs(id, text) VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET text=excluded.text", (doc_id, text))
                rowid = self.connection.execute("SELECT rowid FROM docs WHERE id=?", (doc_id,)).fetchone()[0]
                self.connection.execute("DELETE FROM raw_docs WHERE rowid=?", (rowid,))
                self.connection.execute("DELETE FROM folded_docs WHERE rowid=?", (rowid,))
                self.connection.execute("INSERT INTO raw_docs(rowid, text) VALUES (?, ?)", (rowid, text))
                self.connection.execute("INSERT INTO folded_docs(rowid, text) VALUES (?, ?)", (rowid, self._normalize(text)))
                if self.romanized:
                    self.connection.execute("DELETE FROM romanized_docs WHERE rowid=?", (rowid,))
                    self.connection.execute("INSERT INTO romanized_docs(rowid, scholarly, informal) VALUES (?, ?, ?)", (rowid, *self._romanized_forms(text)))
                count += 1
        return count

    def remove(self, doc_id: str) -> bool:
        """Remove a document and its index entries within one transaction."""
        with self.connection:
            self.connection.execute("BEGIN IMMEDIATE")
            row = self.connection.execute("SELECT rowid FROM docs WHERE id=?", (doc_id,)).fetchone()
            if row is None:
                return False
            self.connection.execute("DELETE FROM raw_docs WHERE rowid=?", row)
            self.connection.execute("DELETE FROM folded_docs WHERE rowid=?", row)
            if self.romanized:
                self.connection.execute("DELETE FROM romanized_docs WHERE rowid=?", row)
            self.connection.execute("DELETE FROM docs WHERE rowid=?", row)
        return True

    def search(self, query: str, *, limit: int = 10) -> list[SearchResult]:
        """Search exact phrases, normalized phrases and optional romanized forms."""
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be nonempty")
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")
        original = phrase(query)
        normalized = phrase(self._normalize(query))
        results = []
        seen = set()
        # Keep both reads in one SQLite snapshot so concurrent changes cannot
        # produce an inconsistent result across the two ranking paths.
        with self.connection:
            self.connection.execute("BEGIN")
            sources = (
                ("exact", "SELECT d.id, d.text FROM raw_docs JOIN docs d ON d.rowid=raw_docs.rowid WHERE raw_docs MATCH ? ORDER BY rank, d.id LIMIT ?", original),
                ("normalized", "SELECT d.id, d.text FROM folded_docs JOIN docs d ON d.rowid=folded_docs.rowid WHERE folded_docs MATCH ? ORDER BY rank, d.id LIMIT ?", normalized),
            )
            if self.romanized:
                value = " OR ".join(dict.fromkeys(phrase(form) for form in self._romanized_forms(query)))
                sources += (("romanized", "SELECT d.id, d.text FROM romanized_docs JOIN docs d ON d.rowid=romanized_docs.rowid WHERE romanized_docs MATCH ? ORDER BY rank, d.id LIMIT ?", value),)
            for match, sql, value in sources:
                for doc_id, text in self.connection.execute(sql, (value, limit)):
                    if doc_id in seen:
                        continue
                    results.append(SearchResult(doc_id, text, match))
                    seen.add(doc_id)
                    if len(results) == limit:
                        return results
        return results

    def close(self) -> None:
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
