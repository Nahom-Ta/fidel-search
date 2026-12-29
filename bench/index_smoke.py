"""Check the persistent search index against the in-memory reference runner."""

import argparse
import json
import math
import statistics
import tempfile
import time
from pathlib import Path

from fidel_search.benchmark import evaluate, relevance, score, validate_fixture
from fidel_search.index import SearchIndex


def evaluate_index(fixture: dict, *, timings: dict | None = None) -> list[dict]:
    documents = fixture["documents"]
    queries = fixture["queries"]
    originals = {doc["id"]: doc["text"] for doc in documents}
    reference = evaluate(documents, queries, mode="exact_first")["queries"]
    rows = []
    query_times = []
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "index.sqlite"
        started = time.perf_counter_ns()
        with SearchIndex(path) as index:
            index.add(documents)
        build_seconds = (time.perf_counter_ns() - started) / 1e9
        index_bytes = path.stat().st_size
        with SearchIndex(path) as index:
            for query, expected in zip(queries, reference):
                started = time.perf_counter_ns()
                hits = index.search(query["query"], limit=100)
                query_times.append((time.perf_counter_ns() - started) / 1e6)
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
    if timings is not None:
        ordered = sorted(query_times)
        timings.update({
            "documents": len(documents),
            "queries": len(queries),
            "source_characters": sum(len(doc["text"]) for doc in documents),
            "index_bytes": index_bytes,
            "build_seconds": build_seconds,
            "query_p50_ms": statistics.median(ordered),
            "query_p95_ms": ordered[math.ceil(0.95 * len(ordered)) - 1],
            "query_limit": 100,
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timings", type=Path, help="Write index size and query latency to a separate JSON file")
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    timings = {} if args.timings else None
    rows = evaluate_index(fixture, timings=timings)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"persistent_exact_first": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.timings:
        args.timings.parent.mkdir(parents=True, exist_ok=True)
        args.timings.write_text(json.dumps(timings, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
