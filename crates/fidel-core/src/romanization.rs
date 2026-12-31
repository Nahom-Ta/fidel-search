//! Experimental Amharic romanization for basic Ethiopic syllable series.

/// Selects the output style for the basic-series romanizer.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum RomanizationStyle {
    /// ALA-LC syllable forms, choosing the written e alternative for sixth order.
    AlaLc,
    /// Provisional ASCII search spelling with first-order e and bare sixth order.
    Informal,
}

// Each seven-character series has a scholarly and experimental informal stem.
// The ALA-LC source is the 2011 Library of Congress Amharic romanization table.
const SERIES: &[(u32, &str, &str)] = &[
    (0x1200, "h", "h"),
    (0x1208, "l", "l"),
    (0x1210, "ḥ", "h"),
    (0x1218, "m", "m"),
    (0x1220, "ś", "s"),
    (0x1228, "r", "r"),
    (0x1230, "s", "s"),
    (0x1238, "š", "sh"),
    (0x1240, "q", "q"),
    (0x1260, "b", "b"),
    (0x1268, "v", "v"),
    (0x1270, "t", "t"),
    (0x1278, "č", "ch"),
    (0x1280, "h", "h"),
    (0x1290, "n", "n"),
    (0x1298, "ñ", "ny"),
    (0x12a0, "ʼ", ""),
    (0x12a8, "k", "k"),
    (0x12b8, "x", "x"),
    (0x12c8, "w", "w"),
    (0x12d0, "ʻ", ""),
    (0x12d8, "z", "z"),
    (0x12e0, "ž", "zh"),
    (0x12e8, "y", "y"),
    (0x12f0, "d", "d"),
    (0x1300, "ǧ", "j"),
    (0x1308, "g", "g"),
    (0x1320, "ṭ", "t"),
    (0x1328, "ċ", "ch"),
    (0x1330, "p̣", "p"),
    (0x1338, "ṣ", "ts"),
    (0x1340, "ṡ", "ts"),
    (0x1348, "f", "f"),
    (0x1350, "p", "p"),
];

/// Romanize the seven basic orders of the explicitly supported Amharic series.
///
/// Unsupported syllables and characters are preserved. The informal style is
/// a deterministic search-key experiment and does not infer pronunciation.
pub fn romanize(text: &str, style: RomanizationStyle) -> String {
    let mut result = String::with_capacity(text.len());
    for character in text.chars() {
        let point = u32::from(character);
        let base = point & !7;
        let order = (point - base) as usize;
        if order == 7 {
            result.push(character);
            continue;
        }
        let Ok(index) = SERIES.binary_search_by_key(&base, |entry| entry.0) else {
            result.push(character);
            continue;
        };
        let (_, scholarly, informal) = SERIES[index];
        let (stem, vowel) = match style {
            RomanizationStyle::AlaLc => (scholarly, ["a", "u", "i", "ā", "é", "e", "o"][order]),
            RomanizationStyle::Informal => {
                let vowels = if informal.is_empty() {
                    ["a", "u", "i", "a", "e", "e", "o"]
                } else {
                    ["e", "u", "i", "a", "e", "", "o"]
                };
                (informal, vowels[order])
            }
        };
        result.push_str(stem);
        result.push_str(vowel);
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shared_romanization_examples() {
        for line in include_str!("../../../spec/vectors/romanization.tsv")
            .lines()
            .skip(1)
        {
            let columns: Vec<_> = line.split('\t').collect();
            assert_eq!(columns.len(), 3);
            assert_eq!(romanize(columns[0], RomanizationStyle::AlaLc), columns[1]);
            assert_eq!(
                romanize(columns[0], RomanizationStyle::Informal),
                columns[2]
            );
        }
    }
}
