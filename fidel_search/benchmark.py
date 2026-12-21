"""Reproducible synthetic lexical-retrieval smoke experiment."""

import argparse
import json
import math
import sqlite3
from pathlib import Path

from .normalization import normalize


def score(found: list[str], relevant: set[str] | dict[str, int]) -> dict[str, float]:
    """Compute ranked metrics; grade zero and unjudged items receive no gain."""
    grades = {doc: 1 for doc in relevant} if isinstance(relevant, set) else relevant
    if any(type(grade) is not int or grade not in (0, 1, 2) for grade in grades.values()):
        raise ValueError("Relevance grades must be integers 0, 1 or 2")
    positive = {doc for doc, grade in grades.items() if grade > 0}
    unique = list(dict.fromkeys(found))
    top_ten = unique[:10]
    judged = sum(doc in grades for doc in top_ten)
    dcg = sum((2 ** grades.get(doc, 0) - 1) / math.log2(rank + 2) for rank, doc in enumerate(top_ten))
    ideal = sum((2 ** grade - 1) / math.log2(rank + 2) for rank, grade in enumerate(sorted(grades.values(), reverse=True)[:10]))
    return {
        "recall_at_100": len(positive.intersection(unique[:100])) / len(positive) if positive else 0.0,
        "precision_at_10": len(positive.intersection(top_ten)) / 10,
        "mrr_at_10": next((1 / (rank + 1) for rank, doc in enumerate(top_ten) if doc in positive), 0.0),
        "ndcg_at_10": dcg / ideal if ideal else 0.0,
        "returned_count_at_10": len(top_ten),
        "unjudged_count_at_10": len(top_ten) - judged,
        "judged_fraction_at_10": judged / len(top_ten) if top_ten else 0.0,
    }


def phrase(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def validate_fixture(fixture: dict) -> dict:
    """Reject ambiguous references before comparing retrieval systems."""
    documents, queries = fixture["documents"], fixture["queries"]
    if not documents or not queries:
        raise ValueError("Fixture needs documents and queries")
    ids = set()
    for doc in documents:
        if not isinstance(doc["id"], str) or not doc["id"] or doc["id"] in ids:
            raise ValueError("Document IDs must be unique nonempty strings")
        if not isinstance(doc["text"], str) or not doc["text"].strip():
            raise ValueError("Document text must be nonempty")
        ids.add(doc["id"])
    for query in queries:
        if not isinstance(query["query"], str) or not query["query"].strip() or not isinstance(query["kind"], str) or not query["kind"].strip():
            raise ValueError("Queries must include nonempty text and kind")
        if ("grades" in query) == ("relevant" in query):
            raise ValueError("Supply exactly one relevance representation per query")
        if "grades" in query:
            grades = query["grades"]
            if not isinstance(grades, dict):
                raise ValueError("Grades must map document IDs to integers")
            score([], grades)
        else:
            relevant = query["relevant"]
            if not isinstance(relevant, list) or len(set(relevant)) != len(relevant):
                raise ValueError("Relevant document IDs must be a unique list")
            grades = {doc: 1 for doc in relevant}
        if set(grades) - ids:
            raise ValueError("Unknown document in relevance judgments")
        if query.get("source_id") is not None and not isinstance(query["source_id"], str):
            raise ValueError("Source ID must be a string")
    return fixture


def relevance(query: dict) -> set[str] | dict[str, int]:
    return query["grades"] if "grades" in query else set(query["relevant"])


def evaluate(documents: list[dict], queries: list[dict], *, mode: str) -> dict:
    if mode not in {"raw", "folded", "exact_first"}:
        raise ValueError(f"Unknown evaluation mode: {mode}")
    with sqlite3.connect(":memory:") as connection:
        connection.execute("CREATE VIRTUAL TABLE raw_docs USING fts5(doc_id UNINDEXED, text)")
        connection.execute("CREATE VIRTUAL TABLE folded_docs USING fts5(doc_id UNINDEXED, text)")
        connection.executemany("INSERT INTO raw_docs VALUES (?, ?)", [(doc["id"], doc["text"]) for doc in documents])
        connection.executemany("INSERT INTO folded_docs VALUES (?, ?)", [(doc["id"], normalize(doc["text"])) for doc in documents])
        results = []
        for item in queries:
            raw = [row[0] for row in connection.execute("SELECT doc_id FROM raw_docs WHERE raw_docs MATCH ? ORDER BY rank, doc_id", (phrase(item["query"]),))]
            folded = [row[0] for row in connection.execute("SELECT doc_id FROM folded_docs WHERE folded_docs MATCH ? ORDER BY rank, doc_id", (phrase(normalize(item["query"])),))]
            if mode == "raw":
                found = raw
            elif mode == "folded":
                found = folded
            else:
                found = list(dict.fromkeys(raw + folded))
            expected = relevance(item)
            results.append({"query": item["query"], "kind": item["kind"], "source_id": item.get("source_id"), "found": found, "metrics": score(found, expected)})
    groups = {"all": results}
    for item in results:
        groups.setdefault(item["kind"], []).append(item)
    means = {group: {metric: sum(item["metrics"][metric] for item in rows) / len(rows) for metric in rows[0]["metrics"]} for group, rows in groups.items()}
    return {"metrics": means, "queries": results}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=Path(__file__).parent.parent / "bench" / "smoke.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    report = json.dumps({mode: evaluate(fixture["documents"], fixture["queries"], mode=mode) for mode in ("raw", "folded", "exact_first")}, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + "\n", encoding="utf-8")
    else:
        print(report)


if __name__ == "__main__":
    main()
