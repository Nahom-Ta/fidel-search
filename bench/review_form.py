"""Generate an offline, blinded HTML form for relevance review."""

import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

from bench.reviews import load_jsonl


def sample_query_groups(candidates: list[dict], *, query_groups: int | None, seed: int = 2026) -> list[dict]:
    groups = defaultdict(list)
    seen = set()
    for candidate in candidates:
        if candidate.get("task") != "retrieval-relevance" or candidate.get("review_status") != "pending":
            raise ValueError("Expected pending retrieval relevance candidates")
        cid = candidate["candidate_id"]
        if cid in seen:
            raise ValueError("Duplicate candidate ID")
        seen.add(cid)
        groups[candidate["query"]].append(candidate)
    if not groups:
        raise ValueError("The review pool is empty")
    if query_groups is not None and not 1 <= query_groups <= len(groups):
        raise ValueError("Requested query-group count is outside the review pool")
    queries = sorted(groups)
    selected = queries if query_groups is None else random.Random(seed).sample(queries, query_groups)
    return [candidate for query in selected for candidate in sorted(groups[query], key=lambda row: row["candidate_id"])]


def render_review_form(candidates: list[dict]) -> str:
    """Embed data as inert JSON and scope browser drafts to this review batch."""
    payload = json.dumps(candidates, ensure_ascii=False, separators=(",", ":"))
    batch_id = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:20]
    escaped = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = Path(__file__).with_name("review_form.html").read_text(encoding="utf-8")
    return template.replace("__BATCH_ID__", batch_id).replace("__CANDIDATES_JSON__", escaped)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--query-groups", type=int)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    selected = sample_query_groups(load_jsonl(args.candidates), query_groups=args.query_groups, seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_review_form(selected), encoding="utf-8")
    print(f"Created {len(selected)} review pairs across {len({row['query'] for row in selected})} query groups")


if __name__ == "__main__":
    main()
