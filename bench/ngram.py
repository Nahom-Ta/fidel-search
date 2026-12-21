"""Offline character n-gram BM25 baseline for the retrieval experiments."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path

from fidel_search.benchmark import relevance, score, validate_fixture
from fidel_search.normalization import normalize


def ngrams(text: str, *, length: int = 3) -> Counter[str]:
    if length < 1:
        raise ValueError("N-gram length must be positive")
    # Split at non-alphanumeric characters, including Ethiopic punctuation.
    # Boundary markers preserve short words and prevent cross-word grams.
    words = "".join(char if char.isalnum() else " " for char in text.casefold()).split()
    result = Counter()
    for word in words:
        bounded = "^" + word + "$"
        if len(bounded) < length:
            result[bounded] += 1
        else:
            result.update(bounded[index:index + length] for index in range(len(bounded) - length + 1))
    return result


def evaluate_ngram(fixture: dict, *, folded: bool = False, length: int = 3) -> list[dict]:
    """Rank by conventional BM25 over character grams, with stable ID ties."""
    transform = normalize if folded else lambda value: value
    documents = {doc["id"]: ngrams(transform(doc["text"]), length=length) for doc in fixture["documents"]}
    if not documents:
        raise ValueError("At least one document is required")
    lengths = {doc: sum(counts.values()) for doc, counts in documents.items()}
    average = sum(lengths.values()) / len(documents)
    frequency = Counter(gram for counts in documents.values() for gram in counts)
    results = []
    for query in fixture["queries"]:
        terms = ngrams(transform(query["query"]), length=length)
        ranked = []
        for doc, counts in documents.items():
            weight = 0.0
            for term in terms:
                tf = counts.get(term, 0)
                if not tf:
                    continue
                df = frequency[term]
                idf = math.log1p((len(documents) - df + 0.5) / (df + 0.5))
                # Conventional BM25 parameters, k1=1.2 and b=0.75.
                denominator = tf + 1.2 * (0.25 + 0.75 * lengths[doc] / average)
                weight += idf * tf * 2.2 / denominator
            if weight > 0:
                ranked.append((doc, weight))
        ids = [doc for doc, _ in sorted(ranked, key=lambda item: (-item[1], item[0]))[:100]]
        results.append({"query": query["query"], "kind": query["kind"], "source_id": query.get("source_id"), "ids": ids, "metrics": score(ids, relevance(query))})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--length", type=int, default=3)
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    modes = {mode: evaluate_ngram(fixture, folded=folded, length=args.length) for mode, folded in (("raw", False), ("folded", True))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(modes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
