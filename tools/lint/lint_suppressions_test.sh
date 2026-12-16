#!/bin/bash
#
# Fails when the source tree has a lint suppression that
# tools/lint/allowed_suppressions.txt does not list.

set -euo pipefail

readonly PATTERNS=(
  # C and C++ (clang-tidy).
  'NOLINT'
  # Go.
  '//nolint'
  '//lint:ignore'
  # Rust.
  '#!?\[(allow|expect)\('
  # Python.
  'noqa'
  'type: ?ignore'
  'pylint: ?disable'
  'pyrefly: ?ignore'
  # Shell.
  'shellcheck disable'
  # BUILD files: tags and attributes that skip checks or tests.
  '"no-(nogo|clippy|rustfmt|lint|pyrefly)"'
  '"manual"'
  'flaky = True'
)

# Bazel flags that turn a check off, shared with the Claude Code hook.
readonly FLAGS_FILE="tools/lint/forbidden_flags.txt"

# Checked in Starlark files only: the requirement keys that take an action out
# of the sandbox or open the network, as in ctx.actions.run(
# execution_requirements = {"no-sandbox": "1"}). The sandbox aspect checks
# tags and target attributes, but it cannot see a single action's keys.
readonly STARLARK_PATTERN='"([A-Za-z0-9_-]+[.])?(no-sandbox|local|requires-network)"[[:space:]]*:'

# Usage: search <pathspec>... -- <git grep argument>...
# Prints the matching lines. git grep exits 1 when nothing matches, and above
# 1 when it cannot search, such as outside a git repository. Only a search
# that ran proves anything.
search() {
  local pathspecs=()
  while [[ "$1" != "--" ]]; do
    pathspecs+=("$1")
    shift
  done
  shift
  local status=0
  git grep --untracked -n -I -E "$@" -- "${pathspecs[@]}" ':!*.md' \
    ':!tools/lint/lint_suppressions_test.sh' \
    ':!tools/lint/lint_suppressions_test_test.sh' \
    ':!tools/lint/allowed_suppressions.txt' ":!${FLAGS_FILE}" || status=$?
  if ((status > 1)); then
    echo "git grep failed, so no suppression was checked." >&2
    return 1
  fi
}

main() {
  local module_file
  module_file="$(readlink -f MODULE.bazel)"
  cd "$(dirname "${module_file}")"

  local args=()
  local pattern
  for pattern in "${PATTERNS[@]}"; do
    args+=(-e "${pattern}")
  done
  local flag_args=()
  while IFS= read -r pattern; do
    if [[ -n "${pattern}" && "${pattern}" != \#* ]]; then
      flag_args+=(-e "${pattern}")
    fi
  done <"${FLAGS_FILE}"

  # The hook's test spells out the flags it must refuse, so only the flag
  # search skips it.
  local matches
  matches="$(search . -- "${args[@]}")"
  matches+=$'\n'
  matches+="$(search . ':!tools/agents/check_bash_command_test.py' -- \
    -i "${flag_args[@]}")"
  matches+=$'\n'
  matches+="$(search '*.bzl' '*.bazel' BUILD '*/BUILD' -- -e "${STARLARK_PATTERN}")"

  local found
  found="$(sed -E 's/^([^:]+):[0-9]+:[[:space:]]*/\1: /' <<<"${matches}")"

  local unlisted
  unlisted="$(grep -v -x -F -f <(grep -v '^#' tools/lint/allowed_suppressions.txt) \
    <<<"${found}" | grep -v '^$' || true)"
  if [[ -n "${unlisted}" ]]; then
    echo "These lint suppressions are not in tools/lint/allowed_suppressions.txt:" >&2
    echo "${unlisted}" >&2
    echo "Fix the code instead. If the suppression is right, add the line" >&2
    echo "to the allowlist with a comment that says why." >&2
    exit 1
  fi
}

main "$@"
