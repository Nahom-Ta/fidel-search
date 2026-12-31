#![forbid(unsafe_code)]
//! Experimental, explicitly enabled Amharic folding for Charabia token streams.

use charabia::normalizer::{CharNormalizer, CharOrStr, Normalizer, NormalizerOption};
use charabia::{Script, Token, TokenizerBuilder};
use fidel_core::{fold_amharic_letter, Language};

struct AmharicNormalizer;

impl CharNormalizer for AmharicNormalizer {
    fn normalize_char(&self, character: char) -> Option<CharOrStr> {
        Some(fold_amharic_letter(character).into())
    }

    fn should_normalize(&self, token: &Token<'_>) -> bool {
        token.script == Script::Ethiopic
    }
}

/// Tokenize input with Charabia and optionally apply Amharic letter folding.
///
/// The caller supplies a known language for the text. `None` selects Charabia's
/// regular behavior. The additional folds apply only to Ethiopic tokens when
/// the language is explicitly Amharic and lossy normalization is enabled.
/// Returned token offsets and character maps refer to the original input.
pub fn tokenize(text: &str, language: Option<Language>, lossy: bool) -> Vec<Token<'_>> {
    let mut builder = TokenizerBuilder::default();
    builder.create_char_map(true).lossy_normalization(lossy);
    let tokenizer = builder.build();
    let options = NormalizerOption {
        create_char_map: true,
        lossy,
        ..Default::default()
    };
    let normalizer = AmharicNormalizer;
    tokenizer
        .tokenize(text)
        .map(|token| {
            if lossy
                && language == Some(Language::Amharic)
                && CharNormalizer::should_normalize(&normalizer, &token)
            {
                Normalizer::normalize(&normalizer, token, &options)
            } else {
                token
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn explicit_amharic_folds_and_preserves_offsets() {
        let text = "ሐብታሙ፡ሠላም English";
        let raw = tokenize(text, None, true);
        let folded = tokenize(text, Some(Language::Amharic), true);
        assert_eq!(raw.len(), folded.len());
        assert!(folded.iter().any(|token| token.lemma() == "ሀብታሙ"));
        assert!(folded.iter().any(|token| token.lemma() == "ሰላም"));
        for (before, after) in raw.iter().zip(&folded) {
            assert_eq!(
                (before.byte_start, before.byte_end),
                (after.byte_start, after.byte_end)
            );
            assert_eq!(
                (before.char_start, before.char_end),
                (after.char_start, after.char_end)
            );
            assert_eq!(before.kind, after.kind);
            if let Some(map) = &before.char_map {
                assert_eq!(Some(map), after.char_map.as_ref());
            } else if let Some(map) = &after.char_map {
                assert!(map
                    .iter()
                    .all(|(original, normalized)| original == normalized));
                assert_eq!(
                    map.iter()
                        .map(|(length, _)| usize::from(*length))
                        .sum::<usize>(),
                    after.original_byte_len()
                );
            }
            if before.script != Script::Ethiopic {
                assert_eq!(before.lemma(), after.lemma());
            }
        }
        assert_eq!(
            folded
                .iter()
                .map(|token| &text[token.byte_start..token.byte_end])
                .collect::<String>(),
            text
        );
    }

    #[test]
    fn unknown_tigrinya_and_lossless_modes_preserve_letter_distinctions() {
        let text = "ሓደ፡ሐፀ";
        assert_eq!(
            tokenize(text, None, true),
            tokenize(text, Some(Language::Tigrinya), true)
        );
        assert_eq!(
            tokenize(text, None, false),
            tokenize(text, Some(Language::Amharic), false)
        );
    }
}
