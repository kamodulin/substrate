"""Prints "Hello, <name>!" for the name given as the only argument.

"hello_world --version" prints the version and git commit of the build.
"""

import sys

from hello_world.python.hello import hello
from hello_world.version import version


def main(argv: list[str]) -> int:
    """Prints the message for argv[1] and returns the exit code."""
    if argv[1:] == ["--version"]:
        print(version.VERSION, version.COMMIT)
        return 0
    if len(argv) != 2:
        print("usage: hello_world NAME", file=sys.stderr)
        return 2
    try:
        print(hello.message(argv[1]))
    except hello.BlankNameError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
