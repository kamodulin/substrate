//! Builds hello messages.

use std::fmt;

/// The error returned when a name is blank.
#[derive(Debug, PartialEq, Eq)]
pub struct BlankNameError;

impl fmt::Display for BlankNameError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("name is blank")
    }
}

impl std::error::Error for BlankNameError {}

/// Returns "Hello, <name>!" for `name`, ignoring surrounding whitespace.
pub fn message(name: &str) -> Result<String, BlankNameError> {
    let name = name.trim();
    if name.is_empty() {
        return Err(BlankNameError);
    }
    Ok(format!("Hello, {name}!"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn message_includes_name() {
        assert_eq!(message("Ada"), Ok("Hello, Ada!".to_string()));
    }

    #[test]
    fn message_trims_surrounding_whitespace() {
        assert_eq!(message("  Ada  "), Ok("Hello, Ada!".to_string()));
    }

    #[test]
    fn message_rejects_blank_name() {
        assert_eq!(message("   "), Err(BlankNameError));
    }
}
