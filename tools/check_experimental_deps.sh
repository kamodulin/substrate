#!/bin/bash
#
# Fails if any target outside //experimental depends on a target inside it.

set -euo pipefail

main() {
  cd "${BUILD_WORKSPACE_DIRECTORY:?run this with bazel run}"
  # filter() keeps the query valid while experimental/ holds no targets.
  local experimental='filter("^//experimental[/:]", //...)'
  local query="rdeps(//..., ${experimental}) except ${experimental}"

  local offenders
  offenders="$(bazel query --noshow_progress "${query}")"
  if [[ -n "${offenders}" ]]; then
    echo "These targets depend on //experimental, which is not allowed:" >&2
    echo "${offenders}" >&2
    exit 1
  fi
  echo "No target outside //experimental depends on it."
}

main "$@"
