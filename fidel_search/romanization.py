"""Experimental basic-series Amharic romanization and informal search spelling."""

# ALA-LC 2011 Amharic table, with a separate provisional informal stem.
_SERIES = {
    0x1200: ("h", "h"), 0x1208: ("l", "l"), 0x1210: ("ḥ", "h"),
    0x1218: ("m", "m"), 0x1220: ("ś", "s"), 0x1228: ("r", "r"),
    0x1230: ("s", "s"), 0x1238: ("š", "sh"), 0x1240: ("q", "q"),
    0x1260: ("b", "b"), 0x1268: ("v", "v"), 0x1270: ("t", "t"),
    0x1278: ("č", "ch"), 0x1280: ("h", "h"), 0x1290: ("n", "n"),
    0x1298: ("ñ", "ny"), 0x12A0: ("ʼ", ""), 0x12A8: ("k", "k"),
    0x12B8: ("x", "x"), 0x12C8: ("w", "w"), 0x12D0: ("ʻ", ""),
    0x12D8: ("z", "z"), 0x12E0: ("ž", "zh"), 0x12E8: ("y", "y"),
    0x12F0: ("d", "d"), 0x1300: ("ǧ", "j"), 0x1308: ("g", "g"),
    0x1320: ("ṭ", "t"), 0x1328: ("ċ", "ch"), 0x1330: ("p̣", "p"),
    0x1338: ("ṣ", "ts"), 0x1340: ("ṡ", "ts"), 0x1348: ("f", "f"),
    0x1350: ("p", "p"),
}


def romanize(text: str, *, style: str = "ala_lc") -> str:
    """Return basic-series romanization, retaining unsupported characters."""
    if style not in {"ala_lc", "informal"}:
        raise ValueError("Unsupported romanization style")
    result = []
    for character in text:
        base, order = ord(character) & ~7, ord(character) & 7
        if base not in _SERIES or order == 7:
            result.append(character)
            continue
        scholarly, informal = _SERIES[base]
        if style == "ala_lc":
            result.append(scholarly + ("a", "u", "i", "ā", "é", "e", "o")[order])
        else:
            vowels = ("e", "u", "i", "a", "e", "", "o") if informal else ("a", "u", "i", "a", "e", "e", "o")
            result.append(informal + vowels[order])
    return "".join(result)
