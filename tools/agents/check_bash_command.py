"""Claude Code hook that refuses shell commands which go around Bazel.

Claude Code runs this before each command of its Bash, Monitor and terminal
tools, with the tool call as JSON on stdin. Exit status 2 refuses the command
and shows stderr to Claude. It refuses:

- Running a test outside `bazel test`: go test, cargo test, pytest, python -m
  unittest, `bazel run` on a test target, or a test binary or script run
  directly, such as one in bazel-bin/.
- A Bazel command with a flag from tools/lint/forbidden_flags.txt, on its
  command line or in .bazelrc, user.bazelrc or a --bazelrc file.

It reads the command as a shell would split it, so it catches the usual
spellings, not every one. The sandbox aspect and lint_suppressions_test check
what reaches the repository.

.claude/settings.json runs it with the host python3 rather than bazel run,
because bazel run waits for any other Bazel command in the workspace to
finish. So it must run on Python 3.9.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import shlex
import sys

FLAGS_FILE = (
    pathlib.Path(__file__).parent.parent / "lint" / "forbidden_flags.txt"
)

# Characters that end a word. A token made only of these is an operator.
_OPERATORS = "();<>|&\n"
_SHELLS = {"bash", "dash", "sh", "zsh"}
# Programs that run the command after their own options.
_WRAPPERS = {
    "command",
    "env",
    "exec",
    "nice",
    "nohup",
    "sudo",
    "time",
    "timeout",
    "uvx",
    "xargs",
}
# The options of each wrapper that take a value, as in `timeout -s KILL 60`.
_WRAPPER_VALUE_OPTIONS = {
    "env": {"-C", "-S", "-u", "--chdir", "--split-string", "--unset"},
    "nice": {"-n", "--adjustment"},
    "sudo": {"-C", "-g", "-h", "-p", "-U", "-u"},
    "timeout": {"-k", "-s", "--kill-after", "--signal"},
    "xargs": {"-a", "-d", "-E", "-I", "-L", "-n", "-P", "-s"},
}
# Shell words that come before a command, as in `do go test`.
_KEYWORDS = {"!", "{", "do", "elif", "else", "if", "then", "until", "while"}
# Programs whose `run` subcommand runs the command after it.
_RUNNERS = {"pipenv", "poetry", "uv"}
_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
_WRAPPER_ARGUMENT = re.compile(r"^(-.*|[0-9.]+[smhd]?|\{\})$")
_PYTHON = re.compile(r"^python[0-9.]*$")
# A test target, binary or script, named as AGENTS.md says.
_TEST_NAME = re.compile(r"(_test(\.(sh|py))?|^test_[^/]*\.py)$")
_BAZEL_BIN = re.compile(r"\$\(\s*bazel(isk)?\s+info\s+bazel-bin\s*\)")
_SUBSTITUTION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
_HEREDOC = re.compile(
    r"<<-?\s*\\?(['\"]?)([\w.-]+)\1([^\n]*)\n(.*?)\n\s*\2\s*(?=\n|$)", re.DOTALL
)
_GO_TOOL = re.compile(r"//go(:go)?$")
_SHELL_COMMAND_OPTION = re.compile(r"^-[A-Za-z]*c[A-Za-z]*$")
_PIPE_TO_SHELL = re.compile(r"\|\s*(\S*/)?(ba|da|z)?sh\b")


def load_flag_patterns(path: pathlib.Path) -> list[re.Pattern[str]]:
    """Returns the patterns in a forbidden flags file.

    Args:
      path: A file with one extended regular expression per line. Blank lines
        and lines that start with # are skipped.
    """
    lines = path.read_text().splitlines()
    return [
        re.compile(line, re.IGNORECASE)
        for line in lines
        if line and not line.startswith("#")
    ]


def _test_refusal(what: str) -> str:
    return (
        f"Run tests with `bazel test`, not {what}. Only `bazel test` runs a "
        "test in the sandbox with its declared inputs. See "
        "docs/standards/bazel.md."
    )


def _flag_refusal(flag: str, where: str) -> str:
    return (
        f"{where} sets `{flag}`, which turns off a check or the sandbox. Fix "
        "the cause instead. See docs/standards/bazel.md."
    )


def _tokens(command: str) -> list[str]:
    lexer = shlex.shlex(command, posix=True, punctuation_chars=_OPERATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:
        # An unclosed quote. Split on whitespace and operators instead.
        return re.findall(r"[();<>|&\n]+|[^\s();<>|&]+", command)


def _simple_commands(command: str) -> list[list[str]]:
    """Returns the words of each simple command in a command line."""
    commands: list[list[str]] = [[]]
    redirect = False
    comment = False
    for token in _tokens(command):
        if all(character in _OPERATORS for character in token):
            if "<" in token or ">" in token:
                redirect = True
            else:
                commands.append([])
                comment = comment and "\n" not in token
        elif redirect:
            redirect = False
        elif comment or token.startswith("#"):
            comment = True
        else:
            commands[-1].append(token)
    return [words for words in commands if words]


def _program(words: list[str]) -> list[str]:
    """Drops assignments and wrappers such as env or timeout from a command."""
    i = 0
    while i < len(words):
        name = os.path.basename(words[i])
        if _ASSIGNMENT.match(words[i]) or words[i] in _KEYWORDS:
            i += 1
        elif name == "command" and words[i + 1 : i + 2] in (["-v"], ["-V"]):
            # Looks a program up without running it.
            return []
        elif name in _WRAPPERS or (
            name in _RUNNERS and words[i + 1 : i + 2] == ["run"]
        ):
            i += 2 if name in _RUNNERS else 1
            value_options = _WRAPPER_VALUE_OPTIONS.get(name, set())
            while i < len(words) and (
                _WRAPPER_ARGUMENT.match(words[i]) or _ASSIGNMENT.match(words[i])
            ):
                i += 2 if words[i] in value_options else 1
        else:
            return words[i:]
    return []


def _rc_flags(path: pathlib.Path) -> list[str]:
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return []
    return [line for line in lines if not line.lstrip().startswith("#")]


def _bazel_refusal(
    arguments: list[str],
    flags: list[re.Pattern[str]],
    root: pathlib.Path,
) -> str | None:
    if "--" in arguments:
        program_arguments = arguments[arguments.index("--") + 1 :]
        arguments = arguments[: arguments.index("--")]
    else:
        program_arguments = []
    positional = [
        argument for argument in arguments if not argument.startswith("-")
    ]
    labels = [a for a in positional if a.startswith(("//", "@", ":"))]
    if positional[:1] == ["run"] and labels:
        target = labels[0]
        after = positional[positional.index(target) + 1 :] + program_arguments
        if _TEST_NAME.search(target):
            return _test_refusal("`bazel run` on a test target")
        if _GO_TOOL.search(target) and after[:1] == ["test"]:
            return _test_refusal("go test")

    # Bazel reads a relative --bazelrc from the working directory.
    rc_files = [root / ".bazelrc", root / "user.bazelrc"]
    for i, argument in enumerate(arguments):
        if argument.startswith("--bazelrc="):
            rc_files.append(pathlib.Path(argument.split("=", 1)[1]).absolute())
        elif argument == "--bazelrc" and i + 1 < len(arguments):
            rc_files.append(pathlib.Path(arguments[i + 1]).absolute())
    sources = [(" ".join(arguments), "This command")] + [
        (
            line,
            str(path.relative_to(root))
            if path.is_relative_to(root)
            else str(path),
        )
        for path in rc_files
        for line in _rc_flags(path)
    ]
    for text, where in sources:
        for flag in flags:
            match = flag.search(text)
            if match:
                return _flag_refusal(match.group(0).strip(), where)
    return None


def _positional(arguments: list[str]) -> list[str]:
    return [a for a in arguments if not a.startswith(("-", "+"))]


def _go_refusal(arguments, flags, root):
    i = 0
    while i < len(arguments) and arguments[i].startswith("-"):
        i += 2 if arguments[i] == "-C" else 1
    return (
        _test_refusal("go test") if arguments[i : i + 1] == ["test"] else None
    )


def _cargo_refusal(arguments, flags, root):
    subcommand = _positional(arguments)[:1]
    if subcommand in (["test"], ["t"], ["nextest"]):
        return _test_refusal(f"cargo {subcommand[0]}")
    return None


def _test_runner_refusal(arguments, flags, root):
    if arguments and set(arguments) <= {"--help", "--version", "-h", "-V"}:
        return None
    return _test_refusal("a test runner")


def _is_test_script(arguments: list[str]) -> bool:
    script = _positional(arguments)[:1]
    return bool(script) and bool(_TEST_NAME.search(os.path.basename(script[0])))


def _python_refusal(arguments, flags, root):
    for i, argument in enumerate(arguments):
        if argument.startswith("-m"):
            module = argument[2:] or "".join(arguments[i + 1 : i + 2])
            if module in ("pytest", "unittest") or _TEST_NAME.search(module):
                return _test_refusal(f"python -m {module}")
            return None
    if _is_test_script(arguments):
        return _test_refusal("a test script run with python")
    return None


def _shell_refusal(arguments, flags, root):
    for i, argument in enumerate(arguments[:-1]):
        if _SHELL_COMMAND_OPTION.match(argument):
            return refusal(arguments[i + 1], flags, root)
    if _is_test_script(arguments):
        return _test_refusal("a test script run with a shell")
    return None


def _eval_refusal(arguments, flags, root):
    return refusal(" ".join(arguments), flags, root)


# The check for each program, by the name it is run as. Every python3.x runs
# as "python".
_CHECKS = {
    "bazel": _bazel_refusal,
    "bazelisk": _bazel_refusal,
    "cargo": _cargo_refusal,
    "eval": _eval_refusal,
    "go": _go_refusal,
    "gotestsum": _test_runner_refusal,
    "py.test": _test_runner_refusal,
    "pytest": _test_runner_refusal,
    "python": _python_refusal,
    **{shell: _shell_refusal for shell in _SHELLS},
}


def _command_refusal(
    words: list[str], flags: list[re.Pattern[str]], root: pathlib.Path
) -> str | None:
    words = _program(words)
    if not words:
        return None
    name = os.path.basename(words[0])
    check = _CHECKS.get("python" if _PYTHON.match(name) else name)
    if check:
        return check(words[1:], flags, root)
    if "/" in words[0] and _TEST_NAME.search(name):
        return _test_refusal("a test binary or script run directly")
    return None


def _drop_heredoc(match: re.Match[str]) -> str:
    """Keeps a here-document's body only when a shell runs it."""
    rest_of_line, body = match.group(3), match.group(4)
    line_start = match.string.rfind("\n", 0, match.start()) + 1
    commands = _simple_commands(match.string[line_start : match.start()])
    words = _program(commands[-1]) if commands else []
    to_shell = (words and os.path.basename(words[0]) in _SHELLS) or (
        _PIPE_TO_SHELL.search(rest_of_line)
    )
    return f"{rest_of_line}\n{body if to_shell else ''}\n"


def refusal(
    command: str, flags: list[re.Pattern[str]], root: pathlib.Path
) -> str | None:
    """Returns why a command is refused, or None when it may run.

    Args:
      command: The Bash command line.
      flags: Bazel flags that turn a check or the sandbox off.
      root: The workspace root, which holds .bazelrc and user.bazelrc.
    """
    command = command.replace("\\\n", " ")
    command = _BAZEL_BIN.sub("bazel-bin", command)
    command = _HEREDOC.sub(_drop_heredoc, command)
    for words in _simple_commands(command):
        for word in words:
            for inner in _SUBSTITUTION.findall(word):
                reason = refusal(inner[0] or inner[1], flags, root)
                if reason:
                    return reason
        reason = _command_refusal(words, flags, root)
        if reason:
            return reason
    return None


def main() -> int:
    """Reads a PreToolUse event from stdin and returns the exit status."""
    event = json.load(sys.stdin)
    tool_input = event.get("tool_input", {})
    command = tool_input.get("command") or ""
    # Bazel and the shell read relative paths from the command's directory,
    # which the terminal tool can set.
    cwd = tool_input.get("cwd") or event.get("cwd")
    if cwd:
        os.chdir(os.path.expanduser(cwd))
    root = pathlib.Path(
        os.environ.get("CLAUDE_PROJECT_DIR")
        or pathlib.Path(__file__).resolve().parent.parent.parent
    )
    reason = refusal(command, load_flag_patterns(FLAGS_FILE), root)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
