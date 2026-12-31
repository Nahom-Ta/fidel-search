#![forbid(unsafe_code)]

use fidel_core::{Language, Options, RomanizationStyle, SegmentKind};
use serde_json::json;
use wasm_bindgen::prelude::*;

/// Normalize text according to an explicit language and folding profile.
#[wasm_bindgen]
pub fn normalize(text: &str, language: &str, fold_homophones: bool) -> Result<String, JsError> {
    let language = match language {
        "am" => Language::Amharic,
        "ti" => Language::Tigrinya,
        _ => return Err(JsError::new("Unsupported language")),
    };
    Ok(fidel_core::normalize(
        text,
        Options {
            language,
            fold_homophones,
        },
    ))
}

/// Convert supported Ethiopic numeral runs to decimal representations.
#[wasm_bindgen(js_name = normalizeNumerals)]
pub fn normalize_numerals(text: &str) -> String {
    fidel_core::normalize_numerals(text)
}

/// Generate the explicitly selected experimental Amharic romanization style.
#[wasm_bindgen]
pub fn romanize(text: &str, style: &str) -> Result<String, JsError> {
    let style = match style {
        "ala_lc" => RomanizationStyle::AlaLc,
        "informal" => RomanizationStyle::Informal,
        _ => return Err(JsError::new("Unsupported romanization style")),
    };
    Ok(fidel_core::romanize(text, style))
}

/// Return lossless segments as JSON, with UTF-16 offsets for JavaScript slicing.
#[wasm_bindgen(js_name = segmentJson)]
pub fn segment_json(text: &str) -> String {
    let mut start = 0;
    let segments: Vec<_> = fidel_core::segment(text)
        .into_iter()
        .map(|part| {
            let end = start + part.text.encode_utf16().count();
            let kind = match part.kind {
                SegmentKind::Text => "text",
                SegmentKind::Separator => "separator",
                SegmentKind::EthiopicPunctuation => "punctuation",
            };
            let value = json!({
                "kind": kind,
                "text": part.text,
                "startUtf16": start,
                "endUtf16": end,
            });
            start = end;
            value
        })
        .collect();
    serde_json::Value::Array(segments).to_string()
}
