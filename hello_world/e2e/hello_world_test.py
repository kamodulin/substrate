"""End-to-end tests of the hello world programs, run as a user runs them."""

import os
import subprocess
import unittest

from python.runfiles import runfiles


def _create_runfiles() -> runfiles.Runfiles:
    """Returns the runfiles of this test, which hold the programs under test."""
    files = runfiles.Create()
    if files is None:
        raise RuntimeError("runfiles not found; run this test with bazel test")
    return files


_RUNFILES = _create_runfiles()

# Rlocation paths of the programs under test, set by the BUILD target.
_PROGRAMS = os.environ["PROGRAMS"].split()

# What "--version" prints: "dev unknown" unstamped, else version and commit.
_EXPECTED_VERSION = os.environ["EXPECTED_VERSION"]


def _run(program: str, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs one hello world program and returns its result."""
    path = _RUNFILES.Rlocation(program)
    if path is None:
        raise RuntimeError(f"{program} is not in the runfiles of this test")
    env = dict(os.environ)
    env.update(_RUNFILES.EnvVars())
    return subprocess.run(
        [path, *args], capture_output=True, text=True, check=False, env=env
    )


class HelloWorldTest(unittest.TestCase):
    def test_every_program_includes_name(self):
        for program in _PROGRAMS:
            with self.subTest(program=program):
                result = _run(program, "Ada")
                self.assertEqual(
                    (result.stdout, result.returncode),
                    ("Hello, Ada!\n", 0),
                    msg=result.stderr,
                )

    def test_every_program_rejects_blank_name_with_exit_code_1(self):
        for program in _PROGRAMS:
            with self.subTest(program=program):
                result = _run(program, "   ")
                self.assertEqual(result.returncode, 1, msg=result.stderr)

    def test_every_program_reports_the_expected_version(self):
        for program in _PROGRAMS:
            with self.subTest(program=program):
                result = _run(program, "--version")
                self.assertEqual(
                    (result.stdout, result.returncode),
                    (f"{_EXPECTED_VERSION}\n", 0),
                    msg=result.stderr,
                )

    def test_every_program_exits_with_code_2_without_a_name(self):
        for program in _PROGRAMS:
            with self.subTest(program=program):
                result = _run(program)
                self.assertEqual(result.returncode, 2, msg=result.stderr)


if __name__ == "__main__":
    unittest.main()
