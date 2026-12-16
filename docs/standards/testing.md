# Testing

These rules follow *Software Engineering at Google*, chapters
[11](https://abseil.io/resources/swe-book/html/ch11.html) to
[14](https://abseil.io/resources/swe-book/html/ch14.html). This page holds
only what is specific to this repository.

## Size

Bazel sets a test's timeout from its `size`.

| `size` | May use | Timeout |
| --- | --- | --- |
| `small` | One process. No disk, no network, no sleep. | 60 s |
| `medium` | One machine: files in `TEST_TMPDIR`, servers on localhost. | 300 s |
| `large` | Several machines or a real external system. | 900 s |

The sandbox blocks the network. A test that needs it has the
`requires-network` tag, listed with its reason in `_ALLOWED` in
`tools/lint/sandbox.bzl`.

## Kinds and where they live

| Kind | Runs | Lives | Example |
| --- | --- | --- | --- |
| Unit | One package's code, in the test process. | Next to the code. | `//hello_world/go/hello:hello_test` |
| Integration | One component's built program, as a separate process. | Next to the component. | `//hello_world/go/hello_world:hello_world_test` |
| End-to-end | Several components, the way a user runs them. | `<project>/e2e/`, tagged `e2e`. | `//hello_world/e2e:hello_world_test` |

A test that runs a program lists it in `data` and gets its path from the
runfiles library of its language. Never hard-code a path under `bazel-bin`.

```starlark
go_test(
    name = "hello_world_test",
    size = "medium",
    srcs = ["hello_world_test.go"],
    data = [":hello_world"],
    env = {"HELLO_WORLD": "$(rlocationpath :hello_world)"},
    deps = ["@rules_go//go/runfiles"],
)
```

| Language | Framework | Runfiles library |
| --- | --- | --- |
| C and C++ | GoogleTest, `@googletest//:gtest_main`. C is tested from a C++ file. | `@rules_cc//cc/runfiles` |
| Go | `testing`, with no assertion library. | `@rules_go//go/runfiles` |
| Rust | `#[test]` in a `#[cfg(test)]` module. | `@rules_rust//rust/runfiles` |
| Python | `unittest`. | `@rules_python//python/runfiles` |
| Shell | An `sh_test` that exits non-zero on failure. | `@rules_shell//shell/runfiles` |

For a test that needs a running server or database, add
[rules_itest](https://github.com/dzbarsky/rules_itest).

## Fakes

| The code depends on | In tests, use |
| --- | --- |
| Other code in this repository | The real code. |
| Files it reads | An `io.Reader` or `fs.FS` parameter, such as `fstest.MapFS`. |
| Files it writes | The real disk, under `TEST_TMPDIR`. |
| A server this repository owns | The real server, on port 0. |
| A server someone else owns | Their fake. If there is none, a fake of a small interface of your own. |
| Time or randomness | A clock or a seeded source, passed in. |

Put a fake in a `testonly` package named for the package it serves plus
`test`, such as `ledger/ledgertest`.

## Running tests

```shell
bazel test //hello_world/go/...               # One directory.
bazel test --test_size_filters=small //...    # Unit tests only.
bazel test --test_tag_filters=e2e //...       # End-to-end tests only.
bazel coverage //...                          # LCOV in bazel-out/_coverage/_coverage_report.dat.
```
