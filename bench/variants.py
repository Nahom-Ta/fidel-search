"""Generate bounded and reproducible search-query review candidates."""

import argparse
import hashlib
import json
import re
from itertools import combinations, product
from dataclasses import asdict, dataclass
from pathlib import Path

from fidel_search.normalization import normalize


@dataclass(frozen=True)
class Variant:
    source_id: str
    original: str
    query: str
    rule_id: str
    position: int

    @property
    def candidate_id(self) -> str:
        payload = json.dumps(asdict(self), ensure_ascii=False, sort_keys=True).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()[:24]

    def to_record(self) -> dict:
        return {"candidate_id": self.candidate_id, **asdict(self), "review_status": "pending"}


@dataclass(frozen=True)
class MultiVariant:
    source_id: str
    original: str
    query: str
    rule_ids: tuple[str, ...]
    positions: tuple[int, ...]

    @property
    def candidate_id(self) -> str:
        payload = json.dumps(asdict(self), ensure_ascii=False, sort_keys=True).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()[:24]

    def to_record(self) -> dict:
        return {"candidate_id": self.candidate_id, **asdict(self), "review_status": "pending"}


_FAMILY_RULES = (
    ("AM-H", ("ሀ", "ሐ", "ኀ")),
    ("AM-S", ("ሰ", "ሠ")),
    ("AM-T", ("ጸ", "ፀ")),
)


def _make_alternatives() -> dict[str, tuple[str, tuple[str, ...]]]:
    rules = {}
    for rule_id, bases in _FAMILY_RULES:
        for order in range(7):
            forms = tuple(chr(ord(base) + order) for base in bases)
            for form in forms:
                rules[form] = (rule_id, tuple(other for other in forms if other != form))
    return rules


_ALTERNATIVES = _make_alternatives()


def generate_variants(source_id: str, text: str, language: str = "am", limit: int = 100) -> list[Variant]:
    """Produce single-character changes with provenance and a strict bound.

    These candidates are unjudged and must never be used as training or gold data.
    Tigrinya candidates are limited to word-space changes pending review.
    """
    if language not in {"am", "ti"}:
        raise ValueError("Unsupported language")
    if limit < 0:
        raise ValueError("Limit must be nonnegative")
    variants = []
    normalized = normalize(text, language=language)
    for position, char in enumerate(text):
        if char in {" ", "፡"}:
            rule_id, replacements = "WORD-SPACE", ("፡" if char == " " else " ",)
        elif language == "am" and char in _ALTERNATIVES:
            rule_id, replacements = _ALTERNATIVES[char]
        else:
            continue
        for replacement in replacements:
            if len(variants) == limit:
                return variants
            candidate = text[:position] + replacement + text[position + 1:]
            if normalize(candidate, language=language) == normalized:
                variants.append(Variant(source_id, text, candidate, rule_id, position))
    return variants


def generate_multi_variants(source_id: str, text: str, language: str = "am", limit: int = 100, *, changes: int = 2) -> list[MultiVariant]:
    """Generate exactly two or three independent, letter-family substitutions.

    The candidate cap bounds output and the original source is retained for
    grouped evaluation. Word-space changes belong to the single-change set.
    """
    if language not in {"am", "ti"}:
        raise ValueError("Unsupported language")
    if limit < 0 or changes not in (2, 3):
        raise ValueError("Expected a nonnegative limit and two or three changes")
    if language != "am" or limit == 0:
        return []
    eligible = [(position, *_ALTERNATIVES[char]) for position, char in enumerate(text) if char in _ALTERNATIVES]
    normalized = normalize(text, language=language)
    variants = []
    for selected in combinations(eligible, changes):
        positions = tuple(item[0] for item in selected)
        rules = tuple(item[1] for item in selected)
        for replacements in product(*(item[2] for item in selected)):
            letters = list(text)
            for position, replacement in zip(positions, replacements):
                letters[position] = replacement
            candidate = "".join(letters)
            if normalize(candidate, language=language) == normalized:
                variants.append(MultiVariant(source_id, text, candidate, rules, positions))
            if len(variants) >= limit:
                return variants
    return variants


def generate_word_candidates(source_id: str, text: str, language: str = "am", limit: int = 100, *, changes: int = 2) -> list[MultiVariant]:
    """Extract distinct article words and generate reviewable short queries."""
    if language not in {"am", "ti"} or limit < 0 or changes not in (2, 3):
        raise ValueError("Invalid language, limit or change count")
    words = dict.fromkeys(re.findall(r"[\u1200-\u135a]{3,}", text))
    results = []
    for word in words:
        results.extend(generate_multi_variants(source_id, word, language, limit - len(results), changes=changes))
        if len(results) >= limit:
            break
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--language", choices=("am", "ti"), default="am")
    parser.add_argument("--limit-per-document", type=int, default=100)
    parser.add_argument("--changes", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--word-candidates", action="store_true", help="Use distinct Ethiopic words within article text, with two or three changes")
    args = parser.parse_args()
    if args.word_candidates and args.changes == 1:
        parser.error("--word-candidates requires --changes 2 or 3")
    fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
    for document in fixture["documents"]:
        if args.word_candidates:
            candidates = generate_word_candidates(document["id"], document["text"], args.language, args.limit_per_document, changes=args.changes)
        elif args.changes == 1:
            candidates = generate_variants(document["id"], document["text"], args.language, args.limit_per_document)
        else:
            candidates = generate_multi_variants(document["id"], document["text"], args.language, args.limit_per_document, changes=args.changes)
        for candidate in candidates:
            print(json.dumps(candidate.to_record(), ensure_ascii=False))


if __name__ == "__main__":
    main()
