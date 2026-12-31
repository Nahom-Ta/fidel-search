# Provisional normalization specification

These are experimental Amharic rules, pending native-language review. No Tigrinya homophone equivalences are assumed.

| Rule | Behavior | Reference | Review |
|---|---|---|---|
| NFC | Unicode canonical composition | [UAX #15](https://unicode.org/reports/tr15/) | Pending |
| WORD-SPACE | Map U+1361 to ASCII space | [Unicode Ethiopic chart](https://www.unicode.org/charts/PDF/U1200.pdf) | One example accepted |
| AM-H | Map the seven basic orders of ሐ and ኀ to ሀ | [amharic-normalizer](https://github.com/bikoendalew/amharic-normalizer) | Four examples accepted |
| AM-S | Map the seven basic orders of ሠ to ሰ | Same reference | Two examples accepted |
| AM-T | Map the seven basic orders of ፀ to ጸ | Same reference | One example accepted |
| NUM-BOUND | Opt-in decimal conversion of supported traditional Ethiopic numeral runs | [Unicode Standard 17, §19.1](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-19/) | Pending |

The numeral experiment accepts up to one hundred marker within each coefficient and a single myriad marker, covering values through 99,999,999. Unsupported, malformed, oversized or mixed numeric runs are retained. It is explicitly opt-in, and does not handle higher-order notation or written words denoting units. Extended syllable folding, አ/ዐ folding, and stemming remain disabled pending validation. Existing normalizers disagree on more aggressive transformations.

## Experimental romanization

The `ala_lc` style uses the basic seven-order series from the [2011 ALA-LC Amharic Romanization Table](https://www.loc.gov/catdir/cpso/romanization/amharic.pdf), selecting `e` for the sixth order without contextual disambiguation. Extended and labialized syllables and other unsupported characters are retained. This is partial, mechanical coverage of the table. The `informal` style is an unreviewed ASCII-oriented search key. Its simplified consonants and vowels can collide across unrelated words. Neither style performs morphological analysis or phonetic inference.

The SQLite index supports these two keys in an optional Amharic-only romanized search field. Exact and normalized matches appear before romanized matches. Original text is retained, and the option is stored with the database configuration. Relevance and coverage require independent human review.

The first [spelling review round](../bench/review-data/README.md) contains eight positive judgments from one fluent reviewer. The labels apply only to the displayed examples; each rule remains provisional until broader and independent review is complete.

## Lossless segmentation

The Rust and Python segmenters group consecutive characters into text, separators and Ethiopic punctuation. Separators include Unicode whitespace and U+1361. Ethiopic punctuation includes U+1360 through U+1368 excluding U+1361. All other code points, including Ethiopic numerals and non-Ethiopic characters, belong to text runs. Every slice retains its source spelling and combining characters. Concatenating the slices gives the original input exactly. Shared [segmentation vectors](vectors/segmentation.tsv) describe each segment type and length in Unicode code points.
