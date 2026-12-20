"""Reproducible synthetic lexical-retrieval smoke experiment."""

import json
import math
import sqlite3
from pathlib import Path

from .normalization import normalize


def score(found: list[str], relevant: set[str]) -> dict[str, float]:
    """Compute binary relevance metrics with explicit cutoff denominators."""
    unique = list(dict.fromkeys(found))
    top_ten = unique[:10]
    dcg = sum(1 / math.log2(rank + 2) for rank, doc in enumerate(top_ten) if doc in relevant)
    ideal = sum(1 / math.log2(rank + 2) for rank in range(min(10, len(relevant))))
    return {
        "recall_at_100": len(relevant.intersection(unique[:100])) / len(relevant),
        "precision_at_10": len(relevant.intersection(top_ten)) / 10,
        "mrr_at_10": next((1 / (rank + 1) for rank, doc in enumerate(top_ten) if doc in relevant), 0.0),
        "ndcg_at_10": dcg / ideal,
    }


def phrase(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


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
            expected = set(item["relevant"])
            results.append({"query": item["query"], "kind": item["kind"], "found": found, "metrics": score(found, expected)})
    groups = {"all": results}
    for item in results:
        groups.setdefault(item["kind"], []).append(item)
    means = {group: {metric: sum(item["metrics"][metric] for item in rows) / len(rows) for metric in rows[0]["metrics"]} for group, rows in groups.items()}
    return {"metrics": means, "queries": results}


def main() -> None:
    fixture = json.loads((Path(__file__).parent.parent / "bench" / "smoke.json").read_text(encoding="utf-8"))
    print(json.dumps({mode: evaluate(fixture["documents"], fixture["queries"], mode=mode) for mode in ("raw", "folded", "exact_first")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
