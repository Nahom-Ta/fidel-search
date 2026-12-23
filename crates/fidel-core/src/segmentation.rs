//! Lossless grouping of text, whitespace and Ethiopic punctuation.

/// Classification of a contiguous segment of source text.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum SegmentKind {
    /// Ordinary text, including letters, numbers and non-Ethiopic symbols.
    Text,
    /// Unicode whitespace or the Ethiopic word separator U+1361.
    Separator,
    /// Ethiopic punctuation in U+1360–U+1368, excluding U+1361.
    EthiopicPunctuation,
}

/// A borrowed, unmodified slice of the input.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Segment<'a> {
    /// Segment classification.
    pub kind: SegmentKind,
    /// Original text, without any normalization.
    pub text: &'a str,
}

fn classify(character: char) -> SegmentKind {
    if character.is_whitespace() || character == '\u{1361}' {
        SegmentKind::Separator
    } else if ('\u{1360}'..='\u{1368}').contains(&character) {
        SegmentKind::EthiopicPunctuation
    } else {
        SegmentKind::Text
    }
}

/// Split into consecutive runs of the same classification.
///
/// Concatenating the returned text slices reproduces the input byte for byte.
/// This operation does not apply spelling folds or infer linguistic word boundaries.
pub fn segment(input: &str) -> Vec<Segment<'_>> {
    let mut segments = Vec::new();
    let mut start = 0;
    let mut current = None;
    for (offset, character) in input.char_indices() {
        let kind = classify(character);
        if let Some(previous) = current {
            if previous != kind {
                segments.push(Segment {
                    kind: previous,
                    text: &input[start..offset],
                });
                start = offset;
            }
        }
        current = Some(kind);
    }
    if let Some(kind) = current {
        segments.push(Segment {
            kind,
            text: &input[start..],
        });
    }
    segments
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shared_vectors_preserve_input() {
        for line in include_str!("../../../spec/vectors/segmentation.tsv")
            .lines()
            .skip(1)
        {
            let (input, expected) = line.split_once('\t').unwrap();
            let segments = segment(input);
            let actual = segments
                .iter()
                .map(|part| {
                    let kind = match part.kind {
                        SegmentKind::Text => "text",
                        SegmentKind::Separator => "separator",
                        SegmentKind::EthiopicPunctuation => "punctuation",
                    };
                    format!("{}:{}", kind, part.text.chars().count())
                })
                .collect::<Vec<_>>()
                .join(",");
            assert_eq!(actual, expected);
            assert_eq!(
                segments.iter().map(|part| part.text).collect::<String>(),
                input
            );
        }
        assert!(segment("").is_empty());
    }
}
