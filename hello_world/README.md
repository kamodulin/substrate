# hello_world

A sample project. Each program says hello to a name and rejects a blank name.
Unlike a real project, it is grouped by language, so that each language's
layout, BUILD files and tests sit side by side.

- `<language>/hello/` is a library with its unit tests, in C, C++, Go, Python
  and Rust.
- `<language>/hello_world/` is a program, in every language but C:
  `bazel run //hello_world/go/hello_world -- Ada`.
- `e2e/` runs every program and checks that they behave the same.
- `proto/hello/v1/hello.proto` defines messages, with C++ and Go libraries
  generated from them.
- `version/` reports the version and git commit that `--config=release`
  stamps, in each language.
