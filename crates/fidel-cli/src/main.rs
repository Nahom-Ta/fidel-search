use fidel_core::{normalize, normalize_numerals, segment, Language, Options, SegmentKind};
use serde_json::json;
use std::io::{self, Read};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let mut options = Options::default();
    let mut numerals = false;
    let mut analyze = false;
    let mut input = Vec::new();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--language" => {
                options.language = match args.next().as_deref() {
                    Some("am") => Language::Amharic,
                    Some("ti") => Language::Tigrinya,
                    _ => return Err("--language requires am or ti".into()),
                };
            }
            "--no-fold" => options.fold_homophones = false,
            "--numerals" => numerals = true,
            "--analyze" => analyze = true,
            "--help" | "-h" => {
                println!("fidel-cli [--language am|ti] [--no-fold] [--numerals] [--analyze] [text...]\nReads stdin when text is omitted. --analyze emits JSON with original and normalized text and lossless segments.");
                return Ok(());
            }
            "--" => {
                input.extend(args);
                break;
            }
            _ if arg.starts_with('-') => return Err(format!("unknown option: {arg}").into()),
            _ => input.push(arg),
        }
    }
    let text = if input.is_empty() {
        let mut buffer = String::new();
        io::stdin().read_to_string(&mut buffer)?;
        buffer
    } else {
        input.join(" ")
    };
    let mut normalized = normalize(&text, options);
    if numerals {
        normalized = normalize_numerals(&normalized);
    }
    if analyze {
        let mut start = 0;
        let segments: Vec<_> = segment(&text)
            .into_iter()
            .map(|part| {
                let end = start + part.text.len();
                let kind = match part.kind {
                    SegmentKind::Text => "text",
                    SegmentKind::Separator => "separator",
                    SegmentKind::EthiopicPunctuation => "punctuation",
                };
                let value =
                    json!({"kind": kind, "text": part.text, "start_byte": start, "end_byte": end});
                start = end;
                value
            })
            .collect();
        println!(
            "{}",
            json!({"original": text, "normalized": normalized, "segments": segments})
        );
    } else {
        print!("{normalized}");
    }
    Ok(())
}
