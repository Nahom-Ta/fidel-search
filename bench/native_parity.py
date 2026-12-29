"""Compare the optional Rust extension with the standalone Python implementation."""

import argparse
import json
import statistics
import time
from pathlib import Path

from fidel_search.normalization import normalize
from fidel_search.numerals import normalize_numerals
from fidel_search.segmentation import segment


def measure(function, texts: list[str], repeats: int) -> float:
    elapsed = []
    for _ in range(5):
        start = time.perf_counter()
        for _ in range(repeats):
            for text in texts:
                function(text)
        elapsed.append(time.perf_counter() - start)
    return statistics.median(elapsed)


def compare_native(texts: list[str], *, repeats: int = 100) -> dict:
    import fidel_search_native as native

    if not texts or repeats < 1:
        raise ValueError("Provide text and a positive repeat count")
    for text in texts:
        for language in ("am", "ti"):
            for fold in (True, False):
                options = dict(language=language, fold_homophones=fold)
                if native.normalize(text, **options) != normalize(text, **options):
                    raise ValueError("Native normalization differs")
        if native.normalize_numerals(text) != normalize_numerals(text):
            raise ValueError("Native numeral conversion differs")
        if native.segment(text) != segment(text):
            raise ValueError("Native segmentation differs")
    timings = {}
    for name, python_function, native_function in (
        ("normalize", normalize, native.normalize),
        ("numerals", normalize_numerals, native.normalize_numerals),
        ("segment", segment, native.segment),
    ):
        timings[name] = {
            "python_seconds": measure(python_function, texts, repeats),
            "native_seconds": measure(native_function, texts, repeats),
        }
    return {"texts": len(texts), "characters": sum(map(len, texts)), "repeats": repeats, "median_of_runs": 5, "timings": timings}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", nargs="+", type=Path)
    parser.add_argument("--repeats", type=int, default=100)
    args = parser.parse_args()
    texts = []
    for path in args.fixtures:
        fixture = json.loads(path.read_text(encoding="utf-8"))
        texts.extend(doc["text"] for doc in fixture["documents"])
        texts.extend(query["query"] for query in fixture.get("queries", []))
    print(json.dumps(compare_native(texts, repeats=args.repeats), indent=2))


if __name__ == "__main__":
    main()
