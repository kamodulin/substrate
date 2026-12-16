"""Tests for the sandbox aspect."""

load("@bazel_skylib//lib:unittest.bzl", "analysistest", "asserts", "unittest")
load(":sandbox.bzl", "sandbox_escapes", "sandbox_without_allowlist")

def _escapes_are_refused_test_impl(ctx):
    env = unittest.begin(ctx)
    for escape in ["local", "no-sandbox", "requires-network"]:
        asserts.equals(env, [escape], sandbox_escapes(Label("//billing:ledger_test"), ["small", escape]))
    return unittest.end(env)

_escapes_are_refused_test = unittest.make(_escapes_are_refused_test_impl)

def _other_tags_are_accepted_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, [], sandbox_escapes(Label("//billing:ledger_test"), ["e2e", "no-cache", "exclusive"]))
    return unittest.end(env)

_other_tags_are_accepted_test = unittest.make(_other_tags_are_accepted_test_impl)

def _allowlist_grants_only_its_escapes_test_impl(ctx):
    env = unittest.begin(ctx)
    allowed = {"//:gazelle_test": ["no-sandbox"]}
    asserts.equals(env, [], sandbox_escapes(Label("//:gazelle_test"), ["no-sandbox"], allowed))
    asserts.equals(env, ["requires-network"], sandbox_escapes(Label("//:gazelle_test"), ["no-sandbox", "requires-network"], allowed))
    asserts.equals(env, ["no-sandbox"], sandbox_escapes(Label("//:gazelle_test_extra"), ["no-sandbox"], allowed))
    return unittest.end(env)

_allowlist_grants_only_its_escapes_test = unittest.make(_allowlist_grants_only_its_escapes_test_impl)

def _external_targets_are_skipped_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, [], sandbox_escapes(Label("@rules_go//go:anything"), ["no-sandbox"], {}))
    return unittest.end(env)

_external_targets_are_skipped_test = unittest.make(_external_targets_are_skipped_test_impl)

def _build_fails_test_impl(ctx):
    env = analysistest.begin(ctx)
    asserts.expect_failure(env, ctx.attr.message)
    return analysistest.end(env)

_build_fails_test = analysistest.make(
    _build_fails_test_impl,
    expect_failure = True,
    attrs = {"message": attr.string()},
    extra_target_under_test_aspects = [sandbox_without_allowlist],
)

def _build_passes_test_impl(ctx):
    env = analysistest.begin(ctx)
    return analysistest.end(env)

_build_passes_test = analysistest.make(
    _build_passes_test_impl,
    extra_target_under_test_aspects = [sandbox_without_allowlist],
)

def _fixture_impl(ctx):
    if ctx.attr.network:
        return [testing.ExecutionInfo({"requires-network": "1"})]
    return []

# A rule with no actions, so its fixtures leave the sandbox without running
# anything. `network` asks for the network the way a test rule can, through
# its provider rather than its tags.
_fixture = rule(
    implementation = _fixture_impl,
    attrs = {
        "local": attr.bool(),
        "network": attr.bool(),
    },
    # Lets exec_properties name a group, as a test rule's "test." keys do.
    exec_groups = {"test": exec_group()},
)

# Each fixture, and the escape the aspect must report for it.
_FIXTURES = {
    "fixture_depends_on_escape": "fixture_no_sandbox leaves the sandbox or opens the network with no-sandbox",
    "fixture_exec_group_properties": "with no-sandbox",
    "fixture_exec_properties": "with no-sandbox",
    "fixture_execution_info": "with requires-network",
    "fixture_local": "with local",
    "fixture_no_sandbox": "with no-sandbox",
    "fixture_requires_network": "with requires-network",
}

def sandbox_test_suite(name):
    """Defines the tests of the sandbox aspect and their fixtures.

    The fixtures leave the sandbox, so _ALLOWED in sandbox.bzl lists them.
    The tests apply the aspect without that list.

    Args:
      name: The name of the test suite.
    """
    native.filegroup(
        name = "fixture_no_sandbox",
        tags = ["no-sandbox"],
    )
    native.filegroup(
        name = "fixture_requires_network",
        tags = ["requires-network"],
    )
    _fixture(
        name = "fixture_exec_properties",
        exec_properties = {"no-sandbox": "1"},
    )
    _fixture(
        name = "fixture_exec_group_properties",
        exec_properties = {"test.no-sandbox": "1"},
    )
    _fixture(
        name = "fixture_local",
        local = True,
    )
    _fixture(
        name = "fixture_execution_info",
        network = True,
    )
    native.filegroup(
        name = "fixture_depends_on_escape",
        srcs = [":fixture_no_sandbox"],
    )
    native.filegroup(
        name = "fixture_sandboxed",
        tags = ["e2e"],
    )

    tests = {
        "escapes_are_refused": _escapes_are_refused_test,
        "other_tags_are_accepted": _other_tags_are_accepted_test,
        "allowlist_grants_only_its_escapes": _allowlist_grants_only_its_escapes_test,
        "external_targets_are_skipped": _external_targets_are_skipped_test,
    }
    test_names = []
    for test_name, test_rule in tests.items():
        test_rule(name = "%s_%s" % (name, test_name), size = "small")
        test_names.append("%s_%s" % (name, test_name))

    for fixture, message in _FIXTURES.items():
        test_name = "%s_%s_fails_build" % (name, fixture.removeprefix("fixture_"))
        _build_fails_test(
            name = test_name,
            size = "small",
            target_under_test = ":" + fixture,
            message = message,
        )
        test_names.append(test_name)

    _build_passes_test(
        name = name + "_sandboxed_target_builds",
        size = "small",
        target_under_test = ":fixture_sandboxed",
    )
    test_names.append(name + "_sandboxed_target_builds")

    native.test_suite(
        name = name,
        tests = test_names,
    )
