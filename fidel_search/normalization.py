"""Conservative, provisional normalization for search experiments."""

from unicodedata import normalize as unicode_normalize

# Corresponding vowel orders in the proposed Amharic homophone families.
_FAMILIES = ((0x1210, 0x1200), (0x1280, 0x1200), (0x1220, 0x1230), (0x1340, 0x1338))
_AMHARIC = {source + order: target + order for source, target in _FAMILIES for order in range(7)}
_WORD_SPACE = {0x1361: 0x20}


def normalize(text: str, *, language: str = "am", fold_homophones: bool = True) -> str:
    """Normalize Ethiopic word spaces and, optionally, Amharic homophones.

    Tigrinya preserves all letters until its rules have been independently reviewed.
    Other characters, including punctuation and numerals, remain unchanged.
    """
    if language not in {"am", "ti"}:
        raise ValueError(f"Unsupported language: {language}")
    result = unicode_normalize("NFC", text).translate(_WORD_SPACE)
    if language == "am" and fold_homophones:
        result = result.translate(_AMHARIC)
    return result
