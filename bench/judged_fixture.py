"""Export fully agreed, pooled relevance judgments into a benchmark fixture."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from bench.reviews import load_jsonl, review_summary
from bench.relevance_pool import relevance_candidate_id


def build_judged_fixture(source: dict, candidates: list[dict], judgments: list[dict]) -> tuple[dict, dict]:
    """Keep complete agreed query pools and report unresolved or all-zero queries."""
    documents = {doc["id"]: doc for doc in source["documents"]}
    if len(documents) != len(source["documents"]):
        raise ValueError("Duplicate document ID")
    query_sources = defaultdict(set)
    query_kinds = defaultdict(set)
    for query in source["queries"]:
        query_sources[query["query"]].add(query["source_id"])
        query_kinds[query["query"]].add(query["kind"])

    by_query = defaultdict(dict)
    for row in candidates:
        query, doc_id = row["query"], row["document_id"]
        if row.get("task") != "retrieval-relevance" or query not in query_sources or doc_id not in documents:
            raise ValueError("Candidate is not a matching retrieval relevance pair")
        if row["document_text"] != documents[doc_id]["text"]:
            raise ValueError("Candidate document text differs from the source fixture")
        if row["candidate_id"] != relevance_candidate_id(query, doc_id):
            raise ValueError("Candidate ID does not match query and document")
        if doc_id in by_query[query]:
            raise ValueError("Duplicate query-document pair")
        by_query[query][doc_id] = row["candidate_id"]

    summary = review_summary(candidates, judgments)
    agreed = summary["agreed_gold"]
    # Merge source groups connected by shared query text so the paired comparison
    # cannot count a duplicated query as independent evidence from two articles.
    groups = []
    for source_ids in query_sources.values():
        merged = set(source_ids)
        disjoint = []
        for group in groups:
            if merged & group:
                merged.update(group)
            else:
                disjoint.append(group)
        groups = disjoint + [merged]
    group_for_source = {source_id: min(group) for group in groups for source_id in group}

    result = []
    unresolved, all_zero = [], []
    for query, sources in query_sources.items():
        pool = by_query[query]
        if not pool or not sources.issubset(pool) or any(cid not in agreed for cid in pool.values()):
            unresolved.append(query)
            continue
        grades = {doc_id: agreed[cid] for doc_id, cid in pool.items()}
        if not any(grades.values()):
            all_zero.append(query)
        result.append({
            "query": query,
            "source_id": group_for_source[min(sources)],
            "kind": "+".join(sorted(query_kinds[query])),
            "grades": grades,
        })
    fixture = {**source, "queries": result, "review_status": "double-reviewed pooled relevance"}
    report = {
        "queries_total": len(query_sources),
        "queries_exported": len(result),
        "queries_unresolved": unresolved,
        "queries_all_zero": all_zero,
        "review_summary": summary,
    }
    return fixture, report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("judgments", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    fixture, report = build_judged_fixture(source, load_jsonl(args.candidates), load_jsonl(args.judgments))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not fixture["queries"]:
        parser.exit(1, "No fully agreed query pools are ready for export.\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(fixture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
