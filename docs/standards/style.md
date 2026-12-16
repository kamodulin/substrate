# Style

Each language follows its [Google style guide](https://google.github.io/styleguide/).
[`checks.md`](checks.md) lists every check.

## Guide and tools per language

| Language | Guide | Formatter | Linter |
| --- | --- | --- | --- |
| C++ | [C++ style guide](https://google.github.io/styleguide/cppguide.html), with two layout choices in `.clang-format` | `clang-format`, `.clang-format` | `clang-tidy`, `.clang-tidy` |
| C | No Google guide. Use the C++ guide's naming, formatting and comment rules. | `clang-format` | `clang-tidy` |
| Go | [Go style guide](https://google.github.io/styleguide/go/): the guide, then decisions, then best practices | `gofmt` | `nogo` with the `golang.org/x/tools` analyzers |
| Rust | [Rust style guide](https://google.github.io/styleguide/rustguide.html) | `rustfmt`, `rustfmt.toml` | `clippy` |
| Python | [Python style guide](https://google.github.io/styleguide/pyguide.html) | `ruff format`, `pyproject.toml` | `ruff check`, `pyproject.toml`; `pyrefly` for types |
| Shell | [Shell style guide](https://google.github.io/styleguide/shellguide.html) | `shfmt`, `.editorconfig` | `shellcheck`, `.shellcheckrc` |
| Starlark (`BUILD`, `.bzl`) | [BUILD style guide](https://bazel.build/build/style-guide), [`.bzl` style guide](https://bazel.build/rules/bzl-style) | `buildifier` | None |
| Markdown | [Markdown style guide](https://google.github.io/styleguide/docguide/style.html) | None | Review |
| Protocol Buffers | [Proto style guide](https://protobuf.dev/programming-guides/style/) and [API Improvement Proposals](https://google.aip.dev/general) | `buf format` | None |

Where a tool differs from the guide:

- **Python.** The guide names `pylint` with Google's `pylintrc`. This
  repository uses `ruff` with Google's docstring convention in its place,
  because it is one fast Bazel lint step. The type checker is `pyrefly`, which
  the guide names.
- **Shell.** Use Bash only. Rewrite a script in another language once it
  grows past about 100 lines or has complex control flow.

## Rules every guide shares

- **Write for the reader.** The Go guide ranks the qualities of readable code
  in order: clarity, simplicity, concision, maintainability, consistency.
  When two conflict, the earlier one wins.
- **Be consistent.** With the guide first, then with the file, then with the
  package.
- **Name things for what they are.** A name's length grows with its scope. Do
  not put the type in the name.
- **Avoid clever code.** Macros, reflection, operator overloading and global
  state need a reason that a reviewer can check.
- **Delete commented-out code.**
- **A `TODO` names an issue or an owner.** `TODO(#123): ...` or
  `TODO(name): ...`.
- **Handle every error.** Return it with context, or say in a comment why it
  is safe to ignore.
- **Let the formatter decide layout.** Formatting is not a review topic.
