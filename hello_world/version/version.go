// Package version reports the version and source commit of this build.
//
// A release build (--config=release) sets both from git. Any other build
// reports "dev" and "unknown", so that it stays cacheable.
package version

// Version is the output of git describe, such as "v1.2.0-3-gabc1234".
var Version = "dev"

// Commit is the full git commit hash that the binary was built from.
var Commit = "unknown"
