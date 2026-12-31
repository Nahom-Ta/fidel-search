use fidel_charabia::tokenize;
use fidel_core::Language;
use serde_json::Value;

fn words(text: &str, language: Option<Language>) -> Vec<String> {
    tokenize(text, language, true)
        .into_iter()
        .filter(|token| token.is_word())
        .map(|token| token.lemma.into_owned())
        .collect()
}

#[test]
fn shared_smoke_fixture_retrieves_variant_sources() {
    let fixture: Value = serde_json::from_str(include_str!("../../../bench/smoke.json")).unwrap();
    let docs = fixture["documents"].as_array().unwrap();
    let queries = fixture["queries"].as_array().unwrap();
    for (language, expected_matches) in [(None, 2), (Some(Language::Amharic), 6)] {
        let mut matches = 0;
        for query in queries {
            let terms = words(query["query"].as_str().unwrap(), language);
            assert!(!terms.is_empty());
            let target = query["source_id"].as_str().unwrap();
            let doc = docs.iter().find(|doc| doc["id"] == target).unwrap();
            let document = words(doc["text"].as_str().unwrap(), language);
            if document.windows(terms.len()).any(|window| window == terms) {
                matches += 1;
            }
        }
        assert_eq!(matches, expected_matches);
    }
}
