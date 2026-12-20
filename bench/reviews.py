"""Validate independent reviewer judgments and report inter-reviewer agreement."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def review_summary(candidates: list[dict], judgments: list[dict]) -> dict:
    """Summarize two-reviewer coverage and unweighted Cohen's kappa.

    Judges assign relevance 0 (irrelevant), 1 (partially relevant), or 2 (relevant).
    Only matching independent judgments can become agreed gold entries here.
    Single judgments and conflicting judgments require further review.
    """
    ids = {candidate["candidate_id"] for candidate in candidates}
    if len(ids) != len(candidates):
        raise ValueError("Duplicate candidate ID")
    by_candidate = defaultdict(dict)
    reviewer_ids = set()
    for judgment in judgments:
        cid, reviewer, grade = judgment["candidate_id"], judgment["reviewer_id"], judgment["grade"]
        if cid not in ids or not isinstance(reviewer, str) or not reviewer.strip():
            raise ValueError("Unknown candidate or missing reviewer")
        if type(grade) is not int or grade not in (0, 1, 2):
            raise ValueError("Review grades must be integers 0, 1 or 2")
        if reviewer in by_candidate[cid]:
            raise ValueError("Duplicate judgment by the same reviewer")
        by_candidate[cid][reviewer] = grade
        reviewer_ids.add(reviewer)
    if len(reviewer_ids) > 2:
        raise ValueError("Agreement requires a defined pair of reviewers")

    pairs = [tuple(answers[reviewer] for reviewer in sorted(answers)) for answers in by_candidate.values() if len(answers) == 2]
    agreement = sum(left == right for left, right in pairs) / len(pairs) if pairs else None
    kappa = None
    if pairs:
        counts_a, counts_b = Counter(left for left, _ in pairs), Counter(right for _, right in pairs)
        expected = sum(counts_a[grade] * counts_b[grade] for grade in (0, 1, 2)) / len(pairs) ** 2
        if expected != 1:
            kappa = (agreement - expected) / (1 - expected)
    gold = {cid: next(iter(answers.values())) for cid, answers in by_candidate.items() if len(answers) == 2 and len(set(answers.values())) == 1}
    return {
        "candidates": len(ids),
        "reviewed": len(by_candidate),
        "double_reviewed": len(pairs),
        "double_review_coverage": len(pairs) / len(ids) if ids else 0.0,
        "agreement": agreement,
        "cohens_kappa": kappa,
        "conflicts": sorted(cid for cid, answers in by_candidate.items() if len(answers) == 2 and len(set(answers.values())) > 1),
        "agreed_gold": gold,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("judgments", type=Path)
    args = parser.parse_args()
    print(json.dumps(review_summary(load_jsonl(args.candidates), load_jsonl(args.judgments)), indent=2))


if __name__ == "__main__":
    main()
