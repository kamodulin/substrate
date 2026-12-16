//! Reports the version and source commit of this build.
//!
//! A release build (`--config=release`) sets both from git. Any other build
//! reports "dev" and "unknown", so that it stays cacheable.

/// Returns the output of `git describe`, such as "v1.2.0-3-gabc1234".
#[must_use]
pub fn version() -> &'static str {
    stamped(env!("BUILD_VERSION"), "dev")
}

/// Returns the full git commit hash that the binary was built from.
#[must_use]
pub fn commit() -> &'static str {
    stamped(env!("BUILD_COMMIT"), "unknown")
}

// An unstamped build leaves the `{KEY}` placeholder from `rustc_env` as is.
fn stamped(value: &'static str, unstamped: &'static str) -> &'static str {
    if value.starts_with('{') {
        unstamped
    } else {
        value
    }
}
