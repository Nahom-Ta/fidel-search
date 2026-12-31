use fidel_core::{Language, Options, RomanizationStyle, SegmentKind};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

#[pyfunction(signature = (text, *, language = "am", fold_homophones = true))]
fn normalize(text: &str, language: &str, fold_homophones: bool) -> PyResult<String> {
    let language = match language {
        "am" => Language::Amharic,
        "ti" => Language::Tigrinya,
        _ => return Err(PyValueError::new_err("Unsupported language")),
    };
    Ok(fidel_core::normalize(
        text,
        Options {
            language,
            fold_homophones,
        },
    ))
}

#[pyfunction]
fn normalize_numerals(text: &str) -> String {
    fidel_core::normalize_numerals(text)
}

#[pyfunction(signature = (text, *, style = "ala_lc"))]
fn romanize(text: &str, style: &str) -> PyResult<String> {
    let style = match style {
        "ala_lc" => RomanizationStyle::AlaLc,
        "informal" => RomanizationStyle::Informal,
        _ => return Err(PyValueError::new_err("Unsupported romanization style")),
    };
    Ok(fidel_core::romanize(text, style))
}

#[pyfunction]
fn segment(text: &str) -> Vec<(&'static str, String)> {
    fidel_core::segment(text)
        .into_iter()
        .map(|part| {
            let kind = match part.kind {
                SegmentKind::Text => "text",
                SegmentKind::Separator => "separator",
                SegmentKind::EthiopicPunctuation => "punctuation",
            };
            (kind, part.text.to_owned())
        })
        .collect()
}

#[pymodule]
fn fidel_search_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(normalize, module)?)?;
    module.add_function(wrap_pyfunction!(normalize_numerals, module)?)?;
    module.add_function(wrap_pyfunction!(romanize, module)?)?;
    module.add_function(wrap_pyfunction!(segment, module)?)?;
    Ok(())
}
