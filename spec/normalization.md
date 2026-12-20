# Provisional normalization specification

These are experimental Amharic rules, pending native-language review. No Tigrinya homophone equivalences are assumed.

| Rule | Behavior | Reference | Review |
|---|---|---|---|
| NFC | Unicode canonical composition | [UAX #15](https://unicode.org/reports/tr15/) | Pending |
| WORD-SPACE | Map U+1361 to ASCII space | [Unicode Ethiopic chart](https://www.unicode.org/charts/PDF/U1200.pdf) | Pending |
| AM-H | Map the seven basic orders of ሐ and ኀ to ሀ | [amharic-normalizer](https://github.com/bikoendalew/amharic-normalizer) | Pending |
| AM-S | Map the seven basic orders of ሠ to ሰ | Same reference | Pending |
| AM-T | Map the seven basic orders of ፀ to ጸ | Same reference | Pending |

Numerals, extended syllables, አ/ዐ, stemming, and romanization require separate validation. Existing normalizers disagree on more aggressive transformations; the prototype keeps them disabled.
