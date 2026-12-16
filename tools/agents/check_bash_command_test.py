"""Tests for check_bash_command."""

import ast
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

from tools.agents import check_bash_command

_FLAGS = check_bash_command.load_flag_patterns(check_bash_command.FLAGS_FILE)


class RefusalTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)

    def _refused(self, command):
        return (
            check_bash_command.refusal(command, _FLAGS, self.root) is not None
        )

    def test_tests_run_outside_bazel_test_are_refused(self):
        for command in [
            "go test ./...",
            "cd billing && go test -run TestLedger ./ledger",
            "GOFLAGS=-count=1 go test ./...",
            "timeout 300 go test ./...",
            "go -C billing test ./...",
            "find . -name '*.go' | xargs go test",
            "bazel run @rules_go//go -- test ./...",
            "bazel run //billing/ledger:ledger_test",
            "cargo test",
            "cargo +nightly nextest run",
            "pytest hello_world/python",
            "uv run pytest -k ledger",
            "python3 -m pytest -k ledger",
            "/usr/bin/python3.12 -m unittest discover",
            "python3 tools/agents/check_bash_command_test.py",
            "bash tools/lint/lint_suppressions_test.sh",
            "./tools/lint/lint_suppressions_test.sh",
            "bazel-bin/billing/ledger/ledger_test",
            "./bazel-bin/billing/ledger/ledger_test --gtest_filter=Ledger.*",
            "/home/me/substrate/bazel-bin/billing/ledger/ledger_test",
            "$(bazel info bazel-bin)/billing/ledger/ledger_test",
            "bash -c 'go test ./...'",
            "echo $(go test ./...)",
            "cat > notes.md <<'EOF'\ntext\nEOF\ngo test ./...",
            "bash <<'EOF'\ngo test ./...\nEOF",
            "ls # list\ngo test ./...",
            "for p in a b; do go test ./$p; done",
            "if true; then go test ./...; fi",
            "{ go test ./...; }",
            "! go test ./...",
            "bash -lc 'go test ./...'",
            "eval 'go test ./...'",
            "timeout -s KILL 60 go test ./...",
            "env -u GOFLAGS go test ./...",
            "xargs -I % go test %",
            "bazel run -c opt //billing/ledger:ledger_test",
            "bazel run @rules_go//go test ./...",
            "bazel run @rules_go//go:go -- test ./...",
            "cargo t",
            "python3 -mpytest",
            "python3 -m billing.ledger_test",
            "python3 billing/test_ledger.py",
            "gotestsum ./...",
            "bash <<\\EOF\ngo test ./...\nEOF",
        ]:
            with self.subTest(command=command):
                self.assertTrue(self._refused(command))

    def test_bazel_flags_that_turn_a_check_off_are_refused(self):
        for command in [
            "bazel test --norun_validations //billing/...",
            "bazel build --spawn_strategy=local //billing/...",
            "bazel test --strategy=TestRunner=standalone //billing/...",
            "bazel test --sandbox_default_allow_network //billing/...",
            "bazelisk build --features=-layering_check //...",
            "bazel build --check_direct_dependencies=off //...",
            "cd billing && bazel test --run_validations=false //...",
            "bazel --noworkspace_rc test //billing/...",
            "bazel --ignore_all_rc_files build //...",
            "bazel build --no@aspect_rules_lint//lint:fail_on_violation //...",
            "bazel build --nocheck_visibility //...",
            "bazel build --output_groups=-_validation //...",
            "/opt/homebrew/bin/bazel test --norun_validations //...",
            "bazel test \\\n  --spawn_strategy=local //billing/...",
            "bazel test --run_validations=False //...",
            "bazel build --lockfile_mode off //...",
            "bazel build --genrule_strategy=local //...",
        ]:
            with self.subTest(command=command):
                self.assertTrue(self._refused(command))

    def test_bazel_is_refused_while_an_rc_file_turns_a_check_off(self):
        for name in [".bazelrc", "user.bazelrc", "ci.bazelrc"]:
            with self.subTest(rc_file=name):
                rc_file = self.root / name
                rc_file.write_text("build --spawn_strategy=local\n")
                self.addCleanup(rc_file.unlink)
                ci_rc = self.root / "ci.bazelrc"
                self.assertTrue(
                    self._refused(f"bazel --bazelrc={ci_rc} test //billing/...")
                )

    def test_rc_file_that_is_not_utf_8_is_still_read(self):
        (self.root / "user.bazelrc").write_bytes(
            b"# caf\xe9\nbuild --spawn_strategy=local\n"
        )
        self.assertTrue(self._refused("bazel test //billing/..."))

    def test_commented_rc_lines_are_ignored(self):
        (self.root / "user.bazelrc").write_text(
            "# build --spawn_strategy=local\n"
        )
        self.assertFalse(self._refused("bazel test //billing/..."))

    def test_ordinary_commands_are_allowed(self):
        for command in [
            "bazel test //billing/...",
            "bazel test --test_output=all //billing/ledger:ledger_test",
            "bazel run //:gazelle",
            "bazel run //:format -- tools/agents/check_bash_command_test.py",
            "bazel run @rules_go//go -- mod tidy",
            "go mod tidy",
            "ls bazel-bin/billing",
            "bazel-bin/hello_world/go/hello_world --version",
            "cat bazel-testlogs/billing/ledger/ledger_test/test.log",
            "sed -n '1,40p' bazel-bin/billing/ledger/ledger.pb.go",
            "grep -n 'FAIL' bazel-out/darwin-fastbuild/testlogs/test.log",
            'grep -rn "go test" docs/',
            "rg -n 'pytest' .",
            "git log --grep='cargo test'",
            "find docs -exec grep -l 'go test' {} +",
            'echo "pytest"',
            'git commit -m "go test is refused"',
            "grep -rn -- --spawn_strategy=local .bazelrc",
            "echo 'build --spawn_strategy=local' >> notes.txt",
            "cat > notes.md <<'EOF'\nNever run `go test`.\nEOF\ngit diff",
            "python3 - <<EOF\nprint('pytest')\nEOF",
            "ls 2>&1 | cat",
            "bazel test \\\n  //tools/lint:lint_suppressions_test \\\n"
            "  //tools/agents:check_bash_command_test",
            "cat > notes.md <<'END-NOTES'\ngo test ./...\nEND-NOTES",
            "command -v pytest",
            "pytest --version",
            "bazel query 'tests(//billing/...)'",
            "for f in *.go; do gofmt -l $f; done",
        ]:
            with self.subTest(command=command):
                self.assertFalse(self._refused(command))


class SourceTest(unittest.TestCase):
    def test_source_parses_as_python_3_9(self):
        # The hook runs on the host python3, which may be 3.9, while this test
        # runs on a newer one.
        source = pathlib.Path(check_bash_command.__file__).read_text()
        ast.parse(source, feature_version=(3, 9))


class MainTest(unittest.TestCase):
    def _run(self, tool_input, tool_name="Bash"):
        event = {"tool_name": tool_name, "tool_input": tool_input}
        with tempfile.TemporaryDirectory() as root:
            return subprocess.run(
                [sys.executable, check_bash_command.__file__],
                input=json.dumps(event),
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "CLAUDE_PROJECT_DIR": root},
            )

    def test_refused_command_exits_2_with_reason(self):
        result = self._run({"command": "go test ./..."})
        self.assertEqual(result.returncode, 2)
        self.assertIn("bazel test", result.stderr)

    def test_allowed_command_exits_0(self):
        self.assertEqual(
            self._run({"command": "bazel test //..."}).returncode, 0
        )

    def test_monitor_command_is_checked(self):
        result = self._run(
            {"command": "go test ./...", "description": "tests"}, "Monitor"
        )
        self.assertEqual(result.returncode, 2)

    def test_monitor_without_command_exits_0(self):
        tool_input = {
            "ws": {"url": "wss://example.com"},
            "description": "events",
        }
        self.assertEqual(self._run(tool_input, "Monitor").returncode, 0)

    def test_terminal_command_runs_in_its_cwd(self):
        with tempfile.TemporaryDirectory() as cwd:
            pathlib.Path(cwd, "ci.bazelrc").write_text(
                "build --spawn_strategy=local\n"
            )
            tool_input = {
                "command": "bazel --bazelrc=ci.bazelrc test //...",
                "cwd": cwd,
            }
            result = self._run(tool_input, "mcp__terminal__run_in_terminal")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
