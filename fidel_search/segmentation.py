"""Lossless grouping of text, whitespace and Ethiopic punctuation."""

from itertools import groupby


def _classify(character: str) -> str:
    # Python's isspace also includes four C0 separators outside Unicode White_Space.
    if character == "፡" or (character.isspace() and not "\x1c" <= character <= "\x1f"):
        return "separator"
    if "\u1360" <= character <= "\u1368":
        return "punctuation"
    return "text"


def segment(text: str) -> list[tuple[str, str]]:
    """Return classified contiguous slices whose concatenation equals the input."""
    return [(kind, "".join(characters)) for kind, characters in groupby(text, key=_classify)]
