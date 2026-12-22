"""Check the persistent search index against the in-memory reference runner."""

import argparse
import json
import tempfile
from pathlib import Path

from fidel_search.benchmark import evaluate, relevance, score, validate_fixture
from fidel_search.index import SearchIndex


def evaluate_index(fixture: dict) -> list[dict]:
    documents = fixture["documents"]
    queries = fixture["queries"]
    originals = {doc["id"]: doc["text"] for doc in documents}
    reference = evaluate(documents, queries, mode="exact_first")["queries"]
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "index.sqlite"
        with SearchIndex(path) as index:
            index.add(documents)
        with SearchIndex(path) as index:
            for query, expected in zip(queries, reference):
                hits = index.search(query["query"], limit=100)
                ids = [hit.id for hit in hits]
                if ids != expected["found"][:100]:
                    raise RuntimeError(f"Persistent index ranking differs for {query['query']!r}")
                if any(hit.text != originals[hit.id] for hit in hits):
                    raise RuntimeError("Persistent index returned modified original text")
                rows.append({
                    "query": query["query"],
                    "kind": query["kind"],
                    "source_id": query.get("source_id"),
                    "ids": ids,
                    "metrics": score(ids, relevance(query)),
                })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    rows = evaluate_index(fixture)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"persistent_exact_first": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
