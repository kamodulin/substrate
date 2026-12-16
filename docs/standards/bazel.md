# Working with Bazel

This repository uses Bazel at the version in `.bazelversion`, with Bzlmod
only. There is no `WORKSPACE` file. Each rule set's version is in
`MODULE.bazel`. What you remember about a rule's attributes may come from
another version, so read the source that this checkout uses before you
guess.

## Read the rules this checkout uses

Bazel has already downloaded every rule set's source. Find it and read it:

```shell
bazel mod show_repo @rules_go           # Version, URL and canonical name, here rules_go+.
ls "$(bazel info output_base)/external/rules_go+/"   # The source of that version.
bazel query --output=build //pkg:target  # A target after its macros expand.
```

## Find what a change touches

```shell
bazel query 'deps(//pkg:target)'                 # Everything a target depends on.
bazel query 'rdeps(//..., //pkg:target)'         # Everything that depends on it.
bazel query 'tests(//pkg/...)'                   # The tests in a directory.
bazel aquery //pkg:target                        # The actions and command lines that build it.
```

## Read a failure

- A failed test's full log is `bazel-testlogs/<package>/<target>/test.log`.
  `--test_output=errors` prints it, and `--verbose_failures` prints the
  command of a failed action. Both are on in `.bazelrc`.
- Fix the first error. Later errors often follow from it.

| Error | Cause | Fix |
| --- | --- | --- |
| `MODULE.bazel.lock is no longer up-to-date`, or `Missing checksum for registry file` | `MODULE.bazel` changed | `bazel mod deps --lockfile_mode=update` |
| A `bazel_dep` version differs from the resolved one | Another module needs a newer version | Set the version Bazel names in `MODULE.bazel`. Never set `--check_direct_dependencies=off`, which the error suggests |
| `No repository visible as '@name'` | The repository is missing from `use_repo()`, or has no `bazel_dep` | `bazel mod tidy`, or add the `bazel_dep` |
| A Go import is not found, or `gazelle_test` fails | Go `BUILD` files are out of date | `bazel run //:gazelle` |
| `format_test` fails | A file is not formatted | `bazel run //:format` |
| C or C++ `undeclared inclusion(s)`, or `does not depend on a module exporting` | The header's library is not a direct dependency | Add the library to `deps` |
| Python `ModuleNotFoundError` in a test | The `py_library` is not in `deps` | Add it to `deps` |
| A file is not found at run time | The file is not in `data` | Add it to `data`, and find it with the runfiles library |
| A test times out | It does too much, or its `size` is too small | Make it smaller, or set the right `size` |
| `leaves the sandbox or opens the network` | A target asks for `no-sandbox`, `local` or `requires-network`, in its tags or another attribute | Remove the request and declare the input the target was missing. A test that needs the network follows [`testing.md`](testing.md) |
| A target works outside the sandbox only | An undeclared input | Declare the input in `srcs`, `data` or `deps` |

[`checks.md`](checks.md) lists every check, and says what to do when you
believe one is wrong.
