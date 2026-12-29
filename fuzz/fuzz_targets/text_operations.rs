#![no_main]

use fidel_core::{
    normalize, normalize_numerals, parse_ethiopic_number, segment, Language, Options,
};
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let text = String::from_utf8_lossy(data);
    let parts = segment(&text);
    assert_eq!(parts.iter().map(|part| part.text).collect::<String>(), text);
    assert!(parts.iter().all(|part| !part.text.is_empty()));
    assert!(parts.windows(2).all(|pair| pair[0].kind != pair[1].kind));
    for language in [Language::Amharic, Language::Tigrinya] {
        for fold_homophones in [false, true] {
            let options = Options {
                language,
                fold_homophones,
            };
            let result = normalize(&text, options);
            assert_eq!(normalize(&result, options), result);
        }
    }
    let result = normalize_numerals(&text);
    assert_eq!(normalize_numerals(&result), result);
    // Map the input bytes into Ethiopic numeric characters to exercise valid
    // and malformed numeral syntax even when arbitrary bytes are not UTF-8.
    let numeric: String = data
        .iter()
        .map(|byte| char::from_u32(0x1369 + u32::from(byte % 20)).unwrap())
        .collect();
    if let Some(number) = parse_ethiopic_number(&numeric) {
        assert!((1..=99_999_999).contains(&number));
        assert_eq!(normalize_numerals(&numeric), number.to_string());
    } else {
        assert_eq!(normalize_numerals(&numeric), numeric);
    }
});
