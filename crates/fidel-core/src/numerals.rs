//! Bounded conversion of traditional Ethiopic numeral strings for search.

fn small(text: &str) -> Option<u32> {
    let mut chars = text.chars();
    let first = u32::from(chars.next()?);
    match (first, chars.next().map(u32::from), chars.next()) {
        (0x1369..=0x1371, None, None) => Some(first - 0x1368),
        (0x1372..=0x137a, None, None) => Some((first - 0x1371) * 10),
        (0x1372..=0x137a, Some(second @ 0x1369..=0x1371), None) => {
            Some((first - 0x1371) * 10 + second - 0x1368)
        }
        _ => None,
    }
}

fn hundreds(text: &str) -> Option<u32> {
    let Some((high, low)) = text.split_once('፻') else {
        return small(text);
    };
    let coefficient = if high.is_empty() { 1 } else { small(high)? };
    let remainder = if low.is_empty() { 0 } else { small(low)? };
    Some(coefficient * 100 + remainder)
}

/// Parses Ethiopic numeral strings up to 99,999,999.
/// Unsupported or malformed sequences return `None` without guessing.
pub fn parse_ethiopic_number(text: &str) -> Option<u32> {
    if text.is_empty() || text.len() > 33 {
        return None;
    }
    let Some((high, low)) = text.split_once('፼') else {
        return hundreds(text);
    };
    let coefficient = if high.is_empty() { 1 } else { hundreds(high)? };
    let remainder = if low.is_empty() { 0 } else { hundreds(low)? };
    Some(coefficient * 10000 + remainder)
}

fn is_ethiopic_number(c: char) -> bool {
    matches!(c, '\u{1369}'..='\u{137c}')
}

/// Converts recognized numeral runs to decimal, preserving unsupported runs
/// and runs adjacent to numeric characters from other scripts.
pub fn normalize_numerals(text: &str) -> String {
    let mut output = String::with_capacity(text.len());
    let mut chars = text.char_indices().peekable();
    let mut previous = None::<char>;
    while let Some((start, c)) = chars.next() {
        if !is_ethiopic_number(c) {
            output.push(c);
            previous = Some(c);
            continue;
        }
        let mut last = c;
        while let Some(&(_, next)) = chars.peek() {
            if !is_ethiopic_number(next) {
                break;
            }
            last = next;
            chars.next();
        }
        let end = chars.peek().map_or(text.len(), |&(index, _)| index);
        let run = &text[start..end];
        let mixed = previous.is_some_and(char::is_numeric)
            || chars.peek().is_some_and(|&(_, next)| next.is_numeric());
        if let Some(value) = (!mixed).then(|| parse_ethiopic_number(run)).flatten() {
            output.push_str(&value.to_string());
        } else {
            output.push_str(run);
        }
        previous = Some(last);
    }
    output
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shared_numeral_vectors() {
        for line in include_str!("../../../spec/vectors/numerals.tsv")
            .lines()
            .skip(1)
        {
            let (input, expected) = line.split_once('\t').expect("valid vector");
            assert_eq!(normalize_numerals(input), expected, "input: {input}");
        }
    }

    #[test]
    fn oversized_run_is_preserved() {
        let text = "፻".repeat(1000);
        assert_eq!(parse_ethiopic_number(&text), None);
        assert_eq!(normalize_numerals(&text), text);
    }
}
