# third_party

Patches to modules from the Bazel Central Registry, one directory per module,
each applied by `single_version_override` in `MODULE.bazel`. The
[dependency rules](../AGENTS.md#dependencies) say when to add one.

Code copied from outside, for a dependency with no module, also gets a
directory here. Keep its `LICENSE` beside it, and a `README.md` with the
upstream URL, the version or commit, and any local changes. Keep those changes
as patch files, so an upgrade can reapply them. Do not copy code whose license
you have not checked.
