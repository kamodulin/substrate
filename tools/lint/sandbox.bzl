"""An aspect that fails the build of a target that leaves the sandbox.

.bazelrc applies it to every build. It follows every rule attribute, so
`bazel test //billing/...` checks //billing and everything //billing depends
on in this repository. It does not see targets that only another aspect adds,
such as a linter's own tools.

A target leaves the sandbox through its `tags` (which a macro can add), a
`local = True` attribute, the keys of `exec_properties` or
`execution_requirements`, or the requirements a test rule returns in
`testing.ExecutionInfo`. The aspect reads all of these. It cannot see the
`execution_requirements` of a single action in a rule's code, so
//tools/lint:lint_suppressions_test looks for those keys in .bzl files.
"""

# Tags and requirement keys that run a target outside the sandbox or give it
# the network.
_ESCAPES = ["local", "no-sandbox", "requires-network"]

# Targets that may leave the sandbox, each with the escapes it may use. Each
# entry needs a comment that says why. A change here needs the same review as
# a change to a check.
_ALLOWED = {
    # format_test checks the files in the working tree, which the sandbox
    # does not hold. format_multirun makes one test per language.
    "//:format_test_C++_with_clang-format": ["no-sandbox"],
    "//:format_test_C_with_clang-format": ["no-sandbox"],
    "//:format_test_Go_with_gofmt": ["no-sandbox"],
    "//:format_test_Protocol_Buffer_with_buf": ["no-sandbox"],
    "//:format_test_Python_with_ruff": ["no-sandbox"],
    "//:format_test_Rust_with_rustfmt": ["no-sandbox"],
    "//:format_test_Shell_with_shfmt": ["no-sandbox"],
    "//:format_test_Starlark_with_buildifier": ["no-sandbox"],
    # gazelle_test compares the BUILD files in the working tree with what
    # Gazelle would write. The gazelle_test macro adds the tag.
    "//:gazelle_test": ["no-sandbox"],
    # lint_suppressions_test reads the working tree with git.
    "//tools/lint:lint_suppressions_test": ["no-sandbox"],
    # Fixtures of this aspect's own tests, which use an aspect that ignores
    # this list. None of them has an action.
    "//tools/lint:fixture_exec_group_properties": ["no-sandbox"],
    "//tools/lint:fixture_exec_properties": ["no-sandbox"],
    "//tools/lint:fixture_execution_info": ["requires-network"],
    "//tools/lint:fixture_local": ["local"],
    "//tools/lint:fixture_no_sandbox": ["no-sandbox"],
    "//tools/lint:fixture_requires_network": ["requires-network"],
}

def sandbox_escapes(label, requirements, allowed = _ALLOWED):
    """Returns the escapes a target uses without an entry in the allowlist.

    Args:
      label: The target's Label.
      requirements: The target's tags and requirement keys, plus "local" when
        it sets `local = True`.
      allowed: The allowlist, keyed by "//package:name".

    Returns:
      The escapes that the allowlist does not grant to the target, sorted.
      Targets in other repositories return none: their rules are not ours to
      change.
    """
    if label.repo_name:
        return []
    granted = allowed.get("//%s:%s" % (label.package, label.name), [])
    return sorted([
        escape
        for escape in _ESCAPES
        if escape in requirements and escape not in granted
    ])

def _requirements(target, ctx):
    attrs = ctx.rule.attr
    requirements = list(attrs.tags)

    # Some rules give these names to attributes of another type.
    for name in ["exec_properties", "execution_requirements"]:
        value = getattr(attrs, name, None)
        if type(value) == "dict":
            requirements.extend(value.keys())
    if getattr(attrs, "local", False) == True:
        requirements.append("local")
    if testing.ExecutionInfo in target:
        requirements.extend(target[testing.ExecutionInfo].requirements.keys())

    # An exec_properties key can name an exec group, as in "test.no-sandbox".
    return [requirement.rpartition(".")[2] for requirement in requirements]

def _sandbox_impl(target, ctx):
    allowed = _ALLOWED if ctx.attr._use_allowlist else {}
    escapes = sandbox_escapes(target.label, _requirements(target, ctx), allowed)
    if escapes:
        fail(("%s leaves the sandbox or opens the network with %s. A target " +
              "that passes only outside the sandbox is missing an input: " +
              "declare it in srcs, data or deps. If the target must leave " +
              "the sandbox, add it to _ALLOWED in tools/lint/sandbox.bzl with " +
              "the reason, for review.") % (target.label, ", ".join(escapes)))
    return []

def _make_sandbox(use_allowlist):
    return aspect(
        implementation = _sandbox_impl,
        attr_aspects = ["*"],
        attrs = {"_use_allowlist": attr.bool(default = use_allowlist)},
        doc = "Fails on a target that leaves the sandbox without an allowlist entry.",
    )

sandbox = _make_sandbox(use_allowlist = True)

# The same aspect without the allowlist, so its tests can show that each
# fixture fails the build.
sandbox_without_allowlist = _make_sandbox(use_allowlist = False)
