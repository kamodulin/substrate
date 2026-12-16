# substrate

A polyglot Bazel monorepo template. Bazel pins every compiler, formatter and
linter, and `bazel test //...` builds, lints and tests all of it.

## Getting started

Install [Bazelisk](https://github.com/bazelbuild/bazelisk) as `bazel`. On
macOS, also install the Xcode Command Line Tools.

```shell
bazel test //...      # Build, lint, format check and test everything.
bazel run //:format   # Format every file in place.
```

The first run downloads the toolchains and takes several minutes.
[`AGENTS.md`](AGENTS.md) has every other command, the layout and the rules.

## Starting a project

1. Rename the module in `MODULE.bazel`, and the Go module path in `go.mod`,
   the root `BUILD.bazel` and every Go import. Run `bazel run //:gazelle`.
2. Add a top-level directory named for the project's domain, such as
   `billing/`, and copy into it the code you need from
   [`hello_world/`](hello_world/README.md).
3. Delete `hello_world/`, and point the release job in
   [`.github/workflows/ci.yml`](.github/workflows/ci.yml) at your own
   end-to-end test.
4. Delete the `MODULE.bazel` entries of languages you do not use, then run
   `bazel mod tidy` and `bazel mod deps --lockfile_mode=update`.
