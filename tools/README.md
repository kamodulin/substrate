# tools

Build tooling. Every tool is a Bazel target.

| Target or file | What it does |
| --- | --- |
| `//tools/lint` | The linters that `.bazelrc` runs in every build, the Go `nogo` analyzers, and the lint tests in `docs/standards/checks.md`. |
| `lint/sandbox.bzl` | The aspect that fails a build that reaches a target which leaves the sandbox without an entry in its `_ALLOWED`. |
| `//tools/agents:check_bash_command` | The Claude Code hook in `.claude/settings.json` that refuses shell commands which run tests outside `bazel test` or turn a check off. |
| `//tools:check_experimental_deps` | Fails if code outside `experimental/` depends on it. |
| `//tools:print_workspace_status` | Prints the version and git commit that `--config=release` stamps into binaries. |
