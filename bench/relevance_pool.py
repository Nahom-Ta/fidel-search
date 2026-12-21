"""Build blinded, ungraded query-document review candidates from retrieval runs."""

import argparse
import hashlib
import json
from pathlib import Path


def relevance_candidate_id(query: str, document_id: str) -> str:
    payload = json.dumps([query, document_id], ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


def build_relevance_pool(fixture: dict, runs: dict, *, depth: int = 10) -> list[dict]:
    """Pool unique documents across systems and retain the known source for review."""
    if depth < 1:
        raise ValueError("Review depth must be positive")
    documents = {doc["id"]: doc for doc in fixture["documents"]}
    queries = fixture["queries"]
    if len(documents) != len(fixture["documents"]):
        raise ValueError("Duplicate document ID")
    if not runs:
        raise ValueError("At least one retrieval run is required")
    for rows in runs.values():
        if len(rows) != len(queries):
            raise ValueError("Run and fixture query counts differ")
        for query, row in zip(queries, rows):
            if any(row.get(key) != query.get(key) for key in ("query", "kind", "source_id")):
                raise ValueError("Run and fixture queries do not align")

    candidates = {}
    for index, query in enumerate(queries):
        document_ids = {query["source_id"]}
        for rows in runs.values():
            row = rows[index]
            document_ids.update(row.get("ids", row.get("found", []))[:depth])
        for doc_id in document_ids:
            if doc_id not in documents:
                raise ValueError(f"Unknown document ID: {doc_id}")
            doc = documents[doc_id]
            candidate_id = relevance_candidate_id(query["query"], doc_id)
            candidates[candidate_id] = {
                "candidate_id": candidate_id,
                "query": query["query"],
                "document_id": doc_id,
                "document_text": doc["text"],
                "document_provenance": {key: doc[key] for key in ("title", "source_url", "revision", "license", "license_url", "attribution", "modifications") if key in doc},
                "task": "retrieval-relevance",
                "review_status": "pending",
            }
    # Deterministic hash order hides systems, ranks and source-target status.
    return [candidates[key] for key in sorted(candidates)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("runs", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--depth", type=int, default=10)
    args = parser.parse_args()
    fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
    runs = {}
    for index, path in enumerate(args.runs):
        for mode, rows in json.loads(path.read_text(encoding="utf-8")).items():
            runs[f"{index}:{mode}"] = rows
    rows = build_relevance_pool(fixture, runs, depth=args.depth)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


if __name__ == "__main__":
    main()
