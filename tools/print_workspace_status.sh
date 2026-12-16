#!/bin/bash
#
# Prints the version keys that release builds stamp into binaries. Bazel runs
# it for --workspace_status_command. A change to a STABLE_ key rebuilds every
# stamped target.

set -euo pipefail

commit="$(git rev-parse HEAD)"
version="$(git describe --tags --always --dirty)"
echo "STABLE_GIT_COMMIT ${commit}"
echo "STABLE_VERSION ${version}"
