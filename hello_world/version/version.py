"""Reports the version and source commit of this build.

A release build (--config=release) sets both from git. Any other build reports
"dev" and "unknown", so that it stays cacheable.
"""

from python.runfiles import runfiles


def _read_stamp() -> tuple[str, str]:
    """Returns the version and commit from the stamped version.txt."""
    files = runfiles.Create()
    path = (
        files.Rlocation("_main/hello_world/version/version.txt")
        if files
        else None
    )
    if path is None:
        raise RuntimeError("version.txt not found; run this with bazel")
    with open(path, encoding="utf-8") as stamp:
        version, commit = stamp.read().split()
    return version, commit


VERSION, COMMIT = _read_stamp()
