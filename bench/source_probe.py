"""Build occurrence-based retrieval probes from an unjudged article pool."""

import argparse
import json
from pathlib import Path

from bench.variants import generate_word_candidates


def build_probe_fixture(pool: dict, *, changes: int = 2, limit: int = 20, with_originals: bool = False) -> dict:
    """Treat an article solely as the known source of a generated query."""
    if pool.get("queries"):
        raise ValueError("Expected an article pool without existing judgments")
    queries = []
    for document in pool["documents"]:
        candidates = generate_word_candidates(document["id"], document["text"], limit=limit, changes=changes)
        if with_originals:
            for original in dict.fromkeys(candidate.original for candidate in candidates):
                queries.append({"query": original, "source_id": document["id"], "kind": "original-source-probe", "relevant": [document["id"]]})
        for candidate in candidates:
            queries.append({
                "query": candidate.query,
                "source_id": candidate.source_id,
                "kind": "source-probe",
                "relevant": [candidate.source_id],
                "candidate_id": candidate.candidate_id,
            })
    return {**pool, "queries": queries, "review_status": "unjudged source occurrence diagnostic"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pool", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--changes", type=int, choices=(2, 3), default=2)
    parser.add_argument("--limit-per-document", type=int, default=20)
    parser.add_argument("--with-originals", action="store_true", help="Include distinct unmodified word queries as controls")
    args = parser.parse_args()
    pool = json.loads(args.pool.read_text(encoding="utf-8"))
    fixture = build_probe_fixture(pool, changes=args.changes, limit=args.limit_per_document, with_originals=args.with_originals)
    if not fixture["queries"]:
        parser.error("No eligible spelling probes in this pool; use more articles or fewer changes")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(fixture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
