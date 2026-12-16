# experimental

This directory holds prototypes. Code here may depend on anything in the
repository. Nothing outside `experimental/` may depend on code here.
`bazel run //tools:check_experimental_deps` checks this rule.

## Rules

- Put each prototype in its own directory: `experimental/<topic>/`, with a
  `README.md` that says what it tries to learn.
- Prototypes still pass `bazel test //...`. If one stops building and nobody
  fixes it, delete it.
- To promote a prototype, move it into a project directory and bring it up
  to the rules in [`AGENTS.md`](../AGENTS.md). Do not add a dependency on it
  from outside this directory.
