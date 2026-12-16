# Automated checks

Every rule that a tool can check is checked by a tool, and a violation fails
`bazel test //...`.

## The checks

| Check | Covers | Runs in | Configured in | Fails |
| --- | --- | --- | --- | --- |
| `//:format_test` | Formatting of C, C++, Go, Protocol Buffers, Python, Rust, shell, Starlark | `bazel test` | `.clang-format`, `pyproject.toml`, `rustfmt.toml`, `.editorconfig` | Any file the formatter would change |
| clang-tidy | C and C++ bugs and Google style | Every build | `.clang-tidy` | Any finding |
| Compiler warnings | C and C++ | Every build | `.bazelrc` (`-Wall -Wextra -Werror`) | Any warning in this repository's code |
| `layering_check` | C and C++ includes | Every build | `REPO.bazel` | An include from a library that is not a direct dependency |
| nogo | Go analyzers from `golang.org/x/tools` | Every build | `tools/lint/BUILD.bazel` | Any finding |
| clippy | Rust lints | Every build | `.bazelrc` | Any warning |
| rustfmt | Rust formatting | Every build | `rustfmt.toml` | Any change |
| ruff | Python lints, Google docstrings, import order | Every build | `pyproject.toml` | Any finding |
| pyrefly | Python types | Every build | `tools/lint/linters.bzl` | Any type error |
| shellcheck | Shell scripts | Every build | `.shellcheckrc` | Any finding |
| `//:gazelle_test` | Go BUILD files | `bazel test` | Root `BUILD.bazel` | A Go BUILD file that Gazelle would change |
| `testonly` | Fakes and test helpers | Every build | `testonly = True` on the target | A production target that depends on a test-only target |
| `//tools/lint:lint_suppressions_test` | Lint suppressions, skip tags, and flags that turn a check off | `bazel test` | `tools/lint/allowed_suppressions.txt`, `tools/lint/forbidden_flags.txt` | A suppression that the allowlist does not list |
| Sandbox aspect | Targets that leave the sandbox or open the network | Every build, including a narrow one | `tools/lint/sandbox.bzl` (`_ALLOWED`) | A target the build reaches through rule attributes, such as a dependency, that `_ALLOWED` does not list, with `no-sandbox`, `local` or `requires-network` in its tags, `exec_properties`, `execution_requirements` or `testing.ExecutionInfo`, or with `local = True` |
| Claude Code hook | Shell commands that test outside Bazel or turn a check off | Each command of Claude Code's Bash, Monitor and terminal tools | `.claude/settings.json`, `tools/agents/check_bash_command.py`, `tools/lint/forbidden_flags.txt` | `go test`, `cargo test`, `pytest`, `python -m unittest`, `bazel run` on a test, a test binary or script run directly, or a `bazel` command while its command line, `.bazelrc`, `user.bazelrc` or a `--bazelrc` file has a flag from `forbidden_flags.txt` |
| Lockfile | `MODULE.bazel.lock` | Every command | `.bazelrc` (`--lockfile_mode=error`) | A lockfile that does not match `MODULE.bazel` |
| Direct dependency versions | `MODULE.bazel` | Every command | `.bazelrc` (`--check_direct_dependencies=error`) | A `bazel_dep` version that differs from the version Bazel resolves |
| `//tools/lint:actionlint_test` | GitHub Actions workflows, and the shell in their `run` steps | `bazel test` | `tools/lint/multitool.lock.json` (version) | Any finding |
| `use_repo` check | `MODULE.bazel` | CI | `.github/workflows/ci.yml` | `bazel mod tidy` changes a file |
| Release stamp | Version and commit in release binaries | CI | `//hello_world/e2e:hello_world_release_test` | A program that does not print the version and commit it was built from |
| arm64 build | Code that does not build for Linux arm64 | CI | `.bazelrc` (`--config=linux_arm64`) | Any build error |
| `//tools:check_experimental_deps` | Dependencies on `experimental/` | CI | `tools/check_experimental_deps.sh` | Code outside `experimental/` depends on it |
| Sanitizers | C and C++ memory, undefined behavior, data races | Postsubmit | `.bazelrc` (`--config=asan`, `ubsan`, `tsan`) | Any report |
| Race detector | Go data races | Postsubmit | `.bazelrc` (`--config=race`) | Any report |

`format_test` and `bazel run //:format` list files with `git`. If `git`
fails, for example on a checkout owned by another user or in a directory that
is not a git repository, they print the error, check nothing and still pass.
CI checks out the repository as its own user, so this does not happen there.
`lint_suppressions_test` also lists files with `git`, and fails when `git`
fails. `//tools/lint:lint_suppressions_test_test` checks that it catches each
kind of suppression and passes on ordinary code.

## Lint suppressions

A suppression turns a check off for one line or one target. Each kind of
suppression needs the same review as a change to the check itself.
[`lint_suppressions_test.sh`](../../tools/lint/lint_suppressions_test.sh)
lists every kind it finds: comments, tags, attributes and dict keys. The flags
it finds are in
[`tools/lint/forbidden_flags.txt`](../../tools/lint/forbidden_flags.txt),
which the Claude Code hook also reads.

A target that must leave the sandbox needs an entry, with the reason, in
`_ALLOWED` in [`tools/lint/sandbox.bzl`](../../tools/lint/sandbox.bzl).

The test fails on any suppression that
[`tools/lint/allowed_suppressions.txt`](../../tools/lint/allowed_suppressions.txt)
does not list. To add one, first try to fix the code. If the check is wrong
for that line, add the line to the allowlist with a comment that says why.

## Add a check

1. Add the tool as a Bazel target, pinned in `MODULE.bazel`.
2. Make a violation fail `bazel test //...`, through a lint aspect in
   `.bazelrc` or a test target.
3. Plant a violation, see the check fail, and remove the violation.
4. Add a row to the table above, and the check's suppression syntax to
   `lint_suppressions_test.sh`.
