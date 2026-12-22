"""Offline character n-gram BM25 baseline for the retrieval experiments."""

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from fidel_search.benchmark import relevance, score, validate_fixture
from fidel_search.normalization import normalize


def words(text: str) -> list[str]:
    return "".join(char if char.isalnum() else " " for char in text.casefold()).split()


def ngrams(text: str, *, length: int = 3) -> Counter[str]:
    if length < 1:
        raise ValueError("N-gram length must be positive")
    # Split at non-alphanumeric characters, including Ethiopic punctuation.
    # Boundary markers preserve short words and prevent cross-word grams.
    result = Counter()
    for word in words(text):
        bounded = "^" + word + "$"
        if len(bounded) < length:
            result[bounded] += 1
        else:
            result.update(bounded[index:index + length] for index in range(len(bounded) - length + 1))
    return result


def evaluate_ngram(fixture: dict, *, folded: bool = False, length: int = 3, exact_first: bool = False) -> list[dict]:
    """Rank by conventional BM25 over character grams, with stable ID ties."""
    if exact_first and not folded:
        raise ValueError("Exact-first ranking requires folded retrieval")
    transform = normalize if folded else lambda value: value
    documents = {doc["id"]: ngrams(transform(doc["text"]), length=length) for doc in fixture["documents"]}
    original_phrases = {doc["id"]: " " + " ".join(words(doc["text"])) + " " for doc in fixture["documents"]} if exact_first else {}
    if not documents:
        raise ValueError("At least one document is required")
    lengths = {doc: sum(counts.values()) for doc, counts in documents.items()}
    average = sum(lengths.values()) / len(documents)
    frequency = Counter(gram for counts in documents.values() for gram in counts)
    # Precompute BM25 contributions for each gram's posting list. The scoring
    # loop then visits only documents containing the query's grams.
    # Conventional BM25 parameters: k1=1.2 and b=0.75.
    idf = {gram: math.log1p((len(documents) - df + 0.5) / (df + 0.5)) for gram, df in frequency.items()}
    postings = defaultdict(list)
    for doc, counts in documents.items():
        if not counts:
            continue
        length_factor = 1.2 * (0.25 + 0.75 * lengths[doc] / average)
        for gram, tf in counts.items():
            weight = idf[gram] * tf * 2.2 / (tf + length_factor)
            postings[gram].append((doc, weight))
    del documents
    results = []
    for query in fixture["queries"]:
        terms = ngrams(transform(query["query"]), length=length)
        original_words = words(query["query"]) if exact_first else []
        phrase = " " + " ".join(original_words) + " "
        weights = defaultdict(float)
        for term in terms:
            for doc, contribution in postings.get(term, ()):
                weights[doc] += contribution
        ranked = [(doc, bool(original_words and phrase in original_phrases[doc]), weight) for doc, weight in weights.items()]
        ids = [doc for doc, _, _ in sorted(ranked, key=lambda item: (-item[1], -item[2], item[0]))[:100]]
        results.append({"query": query["query"], "kind": query["kind"], "source_id": query.get("source_id"), "ids": ids, "metrics": score(ids, relevance(query))})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--length", type=int, default=3)
    parser.add_argument("--exact-first", action="store_true", help="Include a folded run prioritizing original-spelling whole phrases")
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    modes = {mode: evaluate_ngram(fixture, folded=folded, length=args.length) for mode, folded in (("raw", False), ("folded", True))}
    if args.exact_first:
        modes["exact_first"] = evaluate_ngram(fixture, folded=True, length=args.length, exact_first=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(modes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
