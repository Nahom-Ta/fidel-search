use serde_json::Value;
use std::io::Write;
use std::process::{Command, Stdio};

#[test]
fn analyze_preserves_input_and_reports_original_byte_offsets() {
    let text = "ሐ፡፪።\n\"🙂\"\0";
    let mut child = Command::new(env!("CARGO_BIN_EXE_fidel-cli"))
        .args(["--analyze", "--numerals"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child
        .stdin
        .take()
        .unwrap()
        .write_all(text.as_bytes())
        .unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    let value: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(value["original"], text);
    assert_eq!(value["normalized"], "ሀ 2።\n\"🙂\"\0");
    let mut offset = 0;
    for segment in value["segments"].as_array().unwrap() {
        let start = segment["start_byte"].as_u64().unwrap() as usize;
        let end = segment["end_byte"].as_u64().unwrap() as usize;
        assert_eq!(start, offset);
        assert_eq!(segment["text"], &text[start..end]);
        offset = end;
    }
    assert_eq!(offset, text.len());
}
