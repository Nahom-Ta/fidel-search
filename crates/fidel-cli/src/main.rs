use fidel_core::{normalize, normalize_numerals, Language, Options};
use std::io::{self, Read};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let mut options = Options::default();
    let mut numerals = false;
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
            "--help" | "-h" => {
                println!("fidel-cli [--language am|ti] [--no-fold] [--numerals] [text...]\nReads stdin when text is omitted.");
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
    let text = normalize(&text, options);
    if numerals {
        print!("{}", normalize_numerals(&text));
    } else {
        print!("{text}");
    }
    Ok(())
}
