use fidel_core::{normalize, normalize_numerals, segment, Language, Options};
use unicode_normalization::UnicodeNormalization;

fn check_invariants(text: &str) {
    let segments = segment(text);
    assert_eq!(
        segments.iter().map(|part| part.text).collect::<String>(),
        text
    );
    assert!(segments.iter().all(|part| !part.text.is_empty()));
    assert!(segments.windows(2).all(|pair| pair[0].kind != pair[1].kind));

    for language in [Language::Amharic, Language::Tigrinya] {
        for fold_homophones in [false, true] {
            let options = Options {
                language,
                fold_homophones,
            };
            let folded = normalize(text, options);
            assert_eq!(normalize(&folded, options), folded);
            if !text.chars().any(|c| ('\u{1200}'..='\u{137f}').contains(&c)) {
                assert_eq!(folded, text.nfc().collect::<String>());
            }
        }
    }
    let numbers = normalize_numerals(text);
    assert_eq!(normalize_numerals(&numbers), numbers);
}

#[test]
fn all_unicode_scalar_values_in_sequence() {
    let text: String = (0..=0x10ffff).filter_map(char::from_u32).collect();
    check_invariants(&text);
}

#[test]
fn deterministic_mixed_script_sequences() {
    let alphabet: Vec<char> = ('\u{1200}'..='\u{137f}')
        .chain('\u{0300}'..='\u{036f}')
        .chain("\0\n\t0١Ⅳ😀abcé\u{200d}".chars())
        .collect();
    let mut state = 2026u64;
    for length in 0..512 {
        let text: String = (0..length)
            .map(|_| {
                state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
                alphabet[((state >> 32) as usize) % alphabet.len()]
            })
            .collect();
        check_invariants(&text);
    }
}
