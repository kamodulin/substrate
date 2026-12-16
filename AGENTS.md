# Agent guide

These rules apply to every change, by a person or an agent.

## Commands

Every entry point is a Bazel target. Do not add hand-run scripts or a
`Makefile`.

```shell
bazel test //billing/...                      # Build, lint and test one directory. Start here.
bazel test //...                              # Build, lint, format check and test everything.
bazel run //:format                           # Format every file in place.
bazel run //:gazelle                          # Update Go BUILD files after Go import changes.
bazel run //tools:check_experimental_deps     # Check that nothing depends on experimental/.
bazel mod tidy                                # Update use_repo() calls in MODULE.bazel.
bazel mod deps --lockfile_mode=update         # Update MODULE.bazel.lock after a dependency change.
bazel test --config=asan //...                # C and C++ tests under AddressSanitizer.
bazel test --config=race //...                # Go tests with the race detector.
bazel coverage //...                          # Test coverage of every language, as one LCOV report.
bazel build --config=release //...            # Release build: optimized, version and commit stamped.
bazel build --config=linux_amd64 //...        # Build for Linux x86_64 from Linux or macOS.
bazel build --config=linux_arm64 //...        # Build for Linux arm64 from Linux or macOS.
```

CI is [`.github/workflows/ci.yml`](.github/workflows/ci.yml). `bazel test //...`
passes on `main` at all times.

[`docs/standards/bazel.md`](docs/standards/bazel.md) shows how to read the
rule sources this checkout uses, query the build graph, and fix common
failures. Read it before you change a `BUILD` file or `MODULE.bazel`.

## Layout

```text
.
├── MODULE.bazel         # External dependencies, one version each.
├── MODULE.bazel.lock    # Committed. CI fails if it is out of date.
├── REPO.bazel           # Directories that //... skips.
├── .bazelrc             # Shared flags. Personal flags go in user.bazelrc.
├── .github/             # CI workflows.
├── docs/standards/      # Style, checks and testing rules.
├── tools/               # Formatters, linters and checks.
├── third_party/         # Patches to modules, and code copied from outside.
├── experimental/        # Prototypes. Nothing outside may depend on them.
├── hello_world/         # Sample project, one program per language. Delete it.
└── <project>/           # One top-level directory per domain or project.
```

- Name a top-level directory for its domain, such as `billing/`. Never for a
  language or a kind of file, such as `go/`, `src/` or `lib/`.
- Inside a project, group code by component, not by language.
- Every directory that holds source files has its own `BUILD.bazel`.

## Naming

Follow each language's style guide for file names. On top of that:

| Kind | Convention | Example |
| --- | --- | --- |
| Directory | Lowercase, one word where possible. No hyphens. | `billing/` |
| Bazel target | `snake_case`, named after its directory. No `_lib` suffix, except the one Gazelle generates for a Go `main` package. | `//billing/ledger` |
| Test target | The target it tests plus `_test`. | `ledger_test` |
| Test name | The subject, then the behavior it guarantees. | `TestTransferWithInsufficientFundsIsRefused` |
| Shell script | `snake_case.sh`, verb first, with a target of the same name. | `check_experimental_deps.sh` |

Do not abbreviate. Do not repeat the package name in a symbol: `ledger.Open`,
not `ledger.OpenLedger`.

## Checks

Each language follows its Google style guide, and a tool checks every rule it
can. [`docs/standards/style.md`](docs/standards/style.md) names the guide and
the tools per language. [`docs/standards/checks.md`](docs/standards/checks.md)
lists every check.

- When a check fails, fix the code.
- Never turn a check off. No new lint suppression, `manual` tag,
  `flaky = True`, sandbox escape such as `no-sandbox` or `local`, flag such
  as `--norun_validations` or `--aspects=`, and no change to a check's
  configuration, in the repository or in `user.bazelrc`.
- If you believe a check is wrong, say so with the finding and the reason. A
  person decides.

## Code

- Make the smallest correct change. Do not refactor unrelated code in the
  same change.
- Fix a bug at its root cause. Do not wrap a failure you do not understand in
  a retry, a guard or a fallback.
- Check input at trust boundaries, and trust internal types after that.
- Comments state what the code cannot show. Every public interface has a doc
  comment.
- Widen visibility only as far as the callers need: `__pkg__`, then
  `__subpackages__`, then named packages. `//visibility:public` is only for a
  component's public API.

## Tests

[`docs/standards/testing.md`](docs/standards/testing.md) has the rules.

- New behavior comes with its test in the same change.
- Run tests only with `bazel test`. Never `go test`, `cargo test`, `pytest`,
  `bazel run` or a test binary in `bazel-bin/`: they skip the sandbox.
- Set `size` on every test.
- Use the real implementation, then a fake. Do not mock the file system or a
  server.
- One behavior per test. No sleeps, fixed ports or retries.

## Dependencies

- Add a dependency to `MODULE.bazel` from the
  [Bazel Central Registry](https://registry.bazel.build/), one version each.
  Use [`third_party/`](third_party/README.md) only when no module exists.
- Fix a bug in a module upstream when you can. Until then, patch it from
  `third_party/<module>/`. The patch file starts with why it exists.
- Upgrade a dependency in a change that does nothing else. After a formatter
  upgrade, run `bazel run //:format` in that change.
- After any change to `MODULE.bazel`, run
  `bazel mod deps --lockfile_mode=update` and commit `MODULE.bazel.lock`.
- Code outside `experimental/` never depends on code inside it.

## Commits

- One logical change per commit.
- The message is one imperative line of at most 72 characters. Add a few
  one-line bullets only when a reviewer needs more, such as why a dependency
  was added. Never write paragraphs.
- Change docs in the same commit as the code they describe.
- Run `bazel test //...` before you ask for review.
- An agent never reviews its own change. Give the reviewer the diff and this
  file, not a summary.
- Do not push, open a pull request, or post to an outside service unless asked.

## Reports

- State the exact commands you ran, their results, and what you did not run.
- Call a cause a suspect until a test or a measurement proves it.
- If you broke a rule in this file, say so.
