"""Experimental conversion of bounded traditional Ethiopic numeral runs."""

import re

_RUN = re.compile(r"[፩-፼]+")
_HUNDRED = "፻"
_MYRIAD = "፼"


def _small(text: str) -> int | None:
    if not text or len(text) > 2:
        return None
    first = ord(text[0])
    if len(text) == 1:
        if 0x1369 <= first <= 0x1371:
            return first - 0x1368
        if 0x1372 <= first <= 0x137A:
            return (first - 0x1371) * 10
    elif 0x1372 <= first <= 0x137A and 0x1369 <= ord(text[1]) <= 0x1371:
        return (first - 0x1371) * 10 + ord(text[1]) - 0x1368
    return None


def _hundreds(text: str) -> int | None:
    if _HUNDRED not in text:
        return _small(text)
    if text.count(_HUNDRED) != 1:
        return None
    high, low = text.split(_HUNDRED)
    coefficient = _small(high) if high else 1
    remainder = _small(low) if low else 0
    if coefficient is None or remainder is None:
        return None
    return coefficient * 100 + remainder


def parse_ethiopic_number(text: str) -> int | None:
    """Parse values through 99,999,999; leave unsupported sequences unresolved."""
    if not text or len(text) > 11:
        return None
    if _MYRIAD not in text:
        return _hundreds(text)
    if text.count(_MYRIAD) != 1:
        return None
    high, low = text.split(_MYRIAD)
    coefficient = _hundreds(high) if high else 1
    remainder = _hundreds(low) if low else 0
    if coefficient is None or remainder is None:
        return None
    return coefficient * 10_000 + remainder


def normalize_numerals(text: str) -> str:
    """Convert recognized runs, preserving invalid runs and mixed numeric tokens."""
    def convert(match: re.Match[str]) -> str:
        start, end = match.span()
        if (start and text[start - 1].isnumeric()) or (end < len(text) and text[end].isnumeric()):
            return match.group()
        value = parse_ethiopic_number(match.group())
        return str(value) if value is not None else match.group()

    return _RUN.sub(convert, text)
