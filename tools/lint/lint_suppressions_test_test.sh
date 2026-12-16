#!/bin/bash
#
# Runs lint_suppressions_test.sh on one planted line at a time, in a new git
# repository, and checks that it fails on each suppression and passes on
# ordinary code.

set -euo pipefail

# One case per line: the expected result, the file, and the line planted in
# it, separated by tabs.
readonly CASES="\
fail	BUILD.bazel	    tags = [\"manual\"],
fail	.bazelrc	build --norun_validations
fail	.bazelrc	build --run_validations=false
fail	.bazelrc	build --sandbox_default_allow_network
fail	.bazelrc	build --sandbox_default_allow_network=true
fail	.bazelrc	build --spawn_strategy=local
fail	.bazelrc	build --spawn_strategy=worker,local
fail	.bazelrc	build --spawn_strategy local
fail	.bazelrc	build --strategy=GoCompile=standalone
fail	.bazelrc	build --strategy_regexp=.*=local
fail	.bazelrc	build --modify_execution_info=.*=+no-sandbox
fail	.bazelrc	common --check_direct_dependencies=off
fail	.bazelrc	common --lockfile_mode=off
fail	.bazelrc	build --features=-layering_check
fail	.bazelrc	build --@aspect_rules_lint//lint:fail_on_violation=false
fail	.bazelrc	build --no@aspect_rules_lint//lint:fail_on_violation
fail	.bazelrc	build --nocheck_visibility
fail	.bazelrc	build --run_validations=False
fail	.bazelrc	common --lockfile_mode off
fail	.bazelrc	build --features -layering_check
fail	.bazelrc	build --genrule_strategy=local
fail	BUILD.bazel	    exec_properties = {\"test.no-sandbox\": \"1\"},
fail	tools/agents/check_bash_command_test.py	x = 1  # noqa
pass	tools/agents/check_bash_command_test.py	\"bazel test --spawn_strategy=local //...\",
fail	.bazelrc	build --output_groups=-_validation
fail	ci.yml	        run: bazel --noworkspace_rc test //...
pass	.bazelrc	build --output_groups=+clippy_checks
pass	.bazelrc	build --@aspect_rules_lint//lint:fail_on_violation
fail	ci.yml	        run: bazel test --norun_validations //...
fail	main.go	x := 1 //nolint
fail	defs.bzl	        execution_requirements = {\"no-sandbox\": \"1\"},
fail	BUILD.bazel	    exec_properties = {\"requires-network\": \"1\"},
pass	BUILD.bazel	    tags = [\"no-sandbox\"],
pass	.bazelrc	build --spawn_strategy=sandboxed
pass	.bazelrc	common --sandbox_default_allow_network=false
pass	.bazelrc	build --features=layering_check
pass	.bazelrc	common --lockfile_mode=error
pass	BUILD.bazel	    tags = [\"e2e\"],
pass	main.go	env := \"local\"
pass	main.py	if env == \"local\":
pass	main.py	self.is_local = True
pass	main.py	retry(strategy=local_backoff)
pass	main.rs	let scope = \"local\";
pass	config.json	{\"local\": true}
pass	allowed/BUILD.bazel	    tags = [\"manual\"],"

main() {
  local script flags_file
  script="$(readlink -f "$1")"
  flags_file="$(readlink -f "$2")"

  local failures=0
  local expected file line
  while IFS=$'\t' read -r expected file line; do
    local repo
    repo="$(mktemp -d "${TEST_TMPDIR:?}/repo.XXXXXX")"
    git -C "${repo}" init --quiet
    touch "${repo}/MODULE.bazel"
    mkdir -p "${repo}/tools/lint" "$(dirname "${repo}/${file}")"
    printf '%s\n' 'allowed/BUILD.bazel: tags = ["manual"],' \
      >"${repo}/tools/lint/allowed_suppressions.txt"
    cp "${flags_file}" "${repo}/tools/lint/forbidden_flags.txt"
    printf '%s\n' "${line}" >"${repo}/${file}"

    local actual=pass
    (cd "${repo}" && "${script}") >/dev/null 2>&1 || actual=fail
    if [[ "${actual}" != "${expected}" ]]; then
      echo "Expected ${expected}, got ${actual}: ${file}: ${line}" >&2
      failures=$((failures + 1))
    fi
  done <<<"${CASES}"

  if ((failures > 0)); then
    exit 1
  fi
}

main "$@"
