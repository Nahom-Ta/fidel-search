#![forbid(unsafe_code)]
//! Conservative Ethiopic normalization for offline lexical search experiments.

use unicode_normalization::UnicodeNormalization;

mod numerals;
pub use numerals::{normalize_numerals, parse_ethiopic_number};
mod romanization;
pub use romanization::{romanize, RomanizationStyle};
mod segmentation;
pub use segmentation::{segment, Segment, SegmentKind};

/// Selects a language-specific normalization profile.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Language {
    /// Proposed conservative Amharic spelling equivalences.
    Amharic,
    /// Preserves all Ethiopic letters pending linguistic review.
    Tigrinya,
}

/// Controls whether Amharic spelling variants are folded.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Options {
    /// Language profile to use.
    pub language: Language,
    /// Whether to fold the provisional Amharic homophone families.
    pub fold_homophones: bool,
}

impl Default for Options {
    fn default() -> Self {
        Self {
            language: Language::Amharic,
            fold_homophones: true,
        }
    }
}

/// Fold one character using the provisional Amharic homophone families.
///
/// Callers select the Amharic profile explicitly before applying this mapping.
/// All characters outside the documented families are returned unchanged.
pub fn fold_amharic_letter(c: char) -> char {
    let point = u32::from(c);
    let mapped = match point {
        0x1210..=0x1216 => point - 0x10,
        0x1280..=0x1286 => point - 0x80,
        0x1220..=0x1226 => point + 0x10,
        0x1340..=0x1346 => point - 8,
        _ => return c,
    };
    char::from_u32(mapped).unwrap_or(c)
}

/// Maps Ethiopic word spaces and optionally folds provisional Amharic variants.
///
/// Applies NFC normalization and preserves original punctuation and numerals.
/// The input may contain text in other scripts. Output is intended for search
/// indexes, while the original text should be retained for display.
pub fn normalize(input: &str, options: Options) -> String {
    input
        .nfc()
        .map(|c| {
            if c == '\u{1361}' {
                ' '
            } else if options.language == Language::Amharic && options.fold_homophones {
                fold_amharic_letter(c)
            } else {
                c
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shared_conformance_vectors() {
        for line in include_str!("../../../spec/vectors/normalization.tsv")
            .lines()
            .skip(1)
        {
            let columns: Vec<_> = line.split('\t').collect();
            assert_eq!(columns.len(), 4);
            let language = match columns[0] {
                "am" => Language::Amharic,
                "ti" => Language::Tigrinya,
                _ => panic!("unknown language"),
            };
            let options = Options {
                language,
                fold_homophones: columns[1] == "true",
            };
            let actual = normalize(columns[2], options);
            assert_eq!(actual, columns[3]);
            assert_eq!(normalize(&actual, options), actual);
        }
    }
}
