"""Paired, source-grouped retrieval comparisons with reproducible uncertainty."""

import argparse
import itertools
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean


def paired_comparison(baseline: list[dict], candidate: list[dict], metric: str = "ndcg_at_10", *, seed: int = 2026, samples: int = 5000) -> dict:
    """Use source-cluster bootstrap confidence intervals and paired sign flips.

    Variants derived from one source are correlated, so each source contributes
    one independent mean difference. Missing sources are treated as individual
    queries; those results must not be called a population estimate for synthetic data.
    """
    if len(baseline) != len(candidate) or not baseline:
        raise ValueError("Comparison requires equal, nonempty paired query results")
    if samples < 100:
        raise ValueError("At least 100 resamples are required")
    grouped = defaultdict(list)
    for index, (before, after) in enumerate(zip(baseline, candidate)):
        identity = (before["query"], before["kind"], before.get("source_id"))
        if identity != (after["query"], after["kind"], after.get("source_id")):
            raise ValueError("Results must have matching queries and source groups in the same order")
        left, right = before["metrics"][metric], after["metrics"][metric]
        if not math.isfinite(left) or not math.isfinite(right):
            raise ValueError("Metrics must be finite")
        source = before.get("source_id")
        group = ("source", source) if source is not None else ("query", index)
        grouped[group].append(right - left)
    deltas = [mean(group) for group in grouped.values()]
    effect = mean(deltas)
    rng = random.Random(seed)
    boot = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(samples))
    lower = boot[int((samples - 1) * 0.025)]
    upper = boot[math.ceil((samples - 1) * 0.975)]
    # Under the paired null, either system label is equally plausible per cluster.
    if len(deltas) <= 16:
        signs = itertools.product((-1, 1), repeat=len(deltas))
        extreme = sum(abs(mean(sign * delta for sign, delta in zip(pattern, deltas))) >= abs(effect) - 1e-12 for pattern in signs)
        p_value = extreme / (2 ** len(deltas))
        method = "exact paired sign-flip"
    else:
        extreme = sum(abs(mean(rng.choice((-1, 1)) * delta for delta in deltas)) >= abs(effect) - 1e-12 for _ in range(samples))
        p_value = (extreme + 1) / (samples + 1)
        method = "Monte Carlo paired sign-flip"
    return {"metric": metric, "queries": len(baseline), "independent_groups": len(deltas), "mean_group_delta": effect, "bootstrap_ci_95": [lower, upper], "p_value": p_value, "method": method, "seed": seed, "samples": samples}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--baseline", default="raw")
    parser.add_argument("--candidate", default="exact_first")
    parser.add_argument("--metric", default="ndcg_at_10")
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    before, after = report[args.baseline], report[args.candidate]
    result = paired_comparison(before["queries"] if isinstance(before, dict) else before, after["queries"] if isinstance(after, dict) else after, args.metric)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
