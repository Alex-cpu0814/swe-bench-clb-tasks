"""Generate Dockerfile and eval.sh for CLB tasks."""

import argparse
import re
import shlex
from importlib.resources import files
from pathlib import Path

from unidiff import PatchSet
from yaml import YAMLError

from . import java_c, python_c
from .constants import (
    CONTAINER_WORKDIR,
    END_TEST_OUTPUT,
    START_TEST_OUTPUT,
    TEST_PATCH_DELIMITER,
    TEST_PATCH_DELIMITERS,
)
from .utils import prepare_test_patch, write_inline


EVAL_PREAMBLE = f"""#!/bin/bash
set -uo pipefail
ulimit -c 0

fail() {{
    printf '%s\\n' '>>>>> Tests Errored' "$1" >&2
    exit 2
}}

cd {CONTAINER_WORKDIR} || fail 'Cannot enter {CONTAINER_WORKDIR}'
[[ "$(git rev-parse HEAD)" == "@BASE@" ]] || fail 'Unexpected Base commit'
@RESTORE_TESTS@git apply --whitespace=nowarn - <<'{TEST_PATCH_DELIMITER}' || fail 'Test patch application failed'
@TEST@
{TEST_PATCH_DELIMITER}

"""


EVAL_SCRIPT = EVAL_PREAMBLE.replace("@RESTORE_TESTS@", "") + f"""@ASSETS@source /benchmark/case_adapter.sh || fail 'Cannot load case adapter'
mkdir -p /results || fail 'Cannot create test output directory'
@SETUP@build_project || fail 'Project build failed'
run_project_tests >/results/tests.raw.log 2>&1
test_status=$?
cat /results/tests.raw.log

parser_python=$(command -v python || command -v python3 || command -v python2.7) \\
    || fail 'Cannot find Python for test log conversion'
printf '%s\\n' '{START_TEST_OUTPUT}'
PYTHONIOENCODING=utf-8 "$parser_python" /benchmark/format_test_log.py /results/tests.raw.log \\
    || fail 'Cannot convert test output'
(exit "$test_status")
printf '%s\\n' '{END_TEST_OUTPUT}'
exit "$test_status"
"""


DIRECT_TEST_SCRIPT = EVAL_PREAMBLE + f"""@ASSETS@@BUILD@ || fail 'Project build failed'
set +x
printf '%s\\n' '{START_TEST_OUTPUT}'
@RUN_TESTS@
test_status=$?
# SWE-bench records the status of the command immediately before the end marker.
(exit "$test_status")
printf '%s\\n' '{END_TEST_OUTPUT}'
@RESTORE_TESTS@exit "$test_status"
"""


TEMPLATE_GIT_CONTEXT = f"""git config --global --add safe.directory {CONTAINER_WORKDIR}
git status
git show --no-patch --oneline HEAD
git -c core.fileMode=false diff @BASE@
"""


MULTILINGUAL_TEST_SCRIPT = f"""#!/bin/bash
set -uxo pipefail
cd {CONTAINER_WORKDIR}
{TEMPLATE_GIT_CONTEXT}@PREPARE_TESTS@git apply -v - <<'{TEST_PATCH_DELIMITER}'@APPLY_ERROR@
@TEST@
{TEST_PATCH_DELIMITER}
@ASSETS@@BUILD@: '{START_TEST_OUTPUT}'
(@RUN_TESTS@) | cat
: '{END_TEST_OUTPUT}'
@RESTORE_TESTS@"""


PILOT_EVAL_SCRIPT = rf'''#!/bin/bash
set -uxo pipefail
set +x
ulimit -c 0
cd {CONTAINER_WORKDIR} || exit 2
fail() {{
    printf '%s\n' ">>>>> Tests Errored" "$1" >&2
    exit 2
}}
[[ "$(git rev-parse HEAD)" == "@BASE@" ]] || fail "Unexpected Base commit"
git apply --check --whitespace=nowarn - <<'{TEST_PATCH_DELIMITER}'
@TEST@
{TEST_PATCH_DELIMITER}
[[ "$?" == 0 ]] || fail "Test patch does not apply"
git apply --whitespace=nowarn - <<'{TEST_PATCH_DELIMITER}'
@TEST@
{TEST_PATCH_DELIMITER}
[[ "$?" == 0 ]] || fail "Test patch application failed"
@ASSETS@source /opt/clb-pilot/case_adapter.sh || fail "Cannot load the case adapter"
build_project || fail "Project build failed"
raw_log=$(mktemp) || fail "Cannot create a test log"
trap 'rm -f "$raw_log"' EXIT
run_project_tests >"$raw_log" 2>&1
test_status=$?
cat "$raw_log"
printf '%s\n' '{START_TEST_OUTPUT}'
emit_results() {{
    @NORMALIZE@ "$raw_log" || return 2
    return "$test_status"
}}
emit_results
printf '%s\n' '{END_TEST_OUTPUT}'
exit "$test_status"
'''


def test_file_cleanup(test_patch, base_commit, node_paths, *, strict=True):
    """Reset tracked test files and remove test files added by the test patch."""
    changes = PatchSet(test_patch + "\n")
    added = {change.path for change in changes if change.is_added_file}
    tracked = ({change.path for change in changes} | node_paths) - added
    commands = []
    if tracked:
        paths = shlex.join(sorted(tracked))
        on_failure = " || fail 'Test file restoration failed'" if strict else ""
        commands.append(f"git checkout {base_commit} -- {paths}{on_failure}\n")
    if added:
        paths = shlex.join(sorted(added))
        on_failure = " || fail 'Cannot remove added test files'" if strict else ""
        commands.append(f"rm -f -- {paths}{on_failure}\n")
    return "".join(commands)


def render_dockerfile(fixtures, instance_id, base_commit, repo, spec):
    if spec is None:
        recipe = fixtures / "environments" / f"{instance_id}.Dockerfile"
        template = recipe.read_text(encoding="utf-8")
        return template.replace("@BASE@", base_commit).replace("@INSTANCE@", instance_id)

    branch = spec.get("branch")
    branch_option = f"--branch {shlex.quote(branch)} " if branch else ""
    checkout = f'''git clone -o origin {branch_option}--single-branch "$REPO_URL" /testbed
cd /testbed
git reset --hard "$BASE_COMMIT"'''
    if spec.get("shallow_checkout"):
        checkout = '''git init /testbed
cd /testbed
git remote add origin "$REPO_URL"
git fetch --no-tags --depth=1 origin "$BASE_COMMIT"
git checkout --detach FETCH_HEAD'''
    install_apt_packages = spec.get("install_apt_packages", True)
    system_setup = ""
    if install_apt_packages:
        packages = ("wget", "git", "ca-certificates", *spec.get("system_packages", ()))
        package_lines = " \\\n    ".join(packages)
        install_options = shlex.join(("-y", *spec.get("apt_install_options", ())))
        install_command = f"apt install {install_options} \\\n    {package_lines}"
        if retries := spec.get("apt_install_attempts"):
            attempts = " ".join(str(attempt) for attempt in range(1, retries + 1))
            install_command = f"""for attempt in {attempts}; do \\
    {install_command} && break; \\
    test "$attempt" -lt {retries} || exit 1; \\
    done"""
        system_setup = f"""RUN apt update && {install_command} \\
    && rm -rf /var/lib/apt/lists/*"""
        if apt_setup := spec.get("apt_setup"):
            system_setup = f"{apt_setup}\n\n{system_setup}"
    fields = {
        "@BASE_STAGES@": spec.get("base_stages", ""),
        "@BASE_IMAGE@": spec["base_image"],
        "@PACKAGE_FRONTEND@": "ARG DEBIAN_FRONTEND=noninteractive" if install_apt_packages else "",
        "@SYSTEM_SETUP@": system_setup,
        "@ENVIRONMENT_SETUP@": spec.get("environment_setup", ""),
        "@REPO_URL@": f"https://github.com/{repo}.git",
        "@BASE@": base_commit,
        "@INSTANCE@": instance_id,
        "@CHECKOUT@": checkout,
        "@BEFORE_REMOTE_REMOVE@": spec.get("before_remote_remove", ""),
        "@PROJECT_SETUP@": spec["project_setup"],
        "@RUNTIME_SETTINGS@": spec.get("runtime_settings", ""),
    }
    template = (fixtures / "Dockerfile.template").read_text(encoding="utf-8")

    def replace_field(match):
        value = fields[match[1]]
        return value + match[2] if value else ""

    return re.sub(r"(@[A-Z_]+@)(\n{0,2})", replace_field, template).rstrip() + "\n"


def render_files(
    instance_id, cohort, base_commit, image, test_patch, *, repo, project=None, test_nodes=(),
):
    """Render the shared image recipe and evaluation script from task metadata."""
    if not isinstance(base_commit, str) or not re.fullmatch("[0-9a-f]{40}", base_commit):
        raise ValueError(f"Invalid Base commit for {instance_id}")
    delimiter = TEST_PATCH_DELIMITERS.get(instance_id, TEST_PATCH_DELIMITER)
    test = prepare_test_patch(instance_id, test_patch, delimiter=delimiter)

    if cohort is None:
        if instance_id in python_c.IMAGE_RECIPES:
            language = python_c
        elif instance_id in java_c.IMAGE_RECIPES:
            language = java_c
        else:
            raise ValueError(f"Unknown language cohort for {instance_id}")
    elif cohort in python_c.COHORTS:
        language = python_c
    elif cohort in java_c.COHORTS:
        language = java_c
    else:
        raise ValueError(f"Unknown cohort for {instance_id}: {cohort}")

    fixtures = files(__package__) / "fixtures"
    dockerfile = render_dockerfile(
        fixtures, instance_id, base_commit, repo, language.IMAGE_RECIPES.get(instance_id),
    )
    if "@TESTNG_SUITE@" in dockerfile:
        suite_options = language.IMAGE_RECIPES[instance_id].get("testng_suite_options", {})
        dockerfile = dockerfile.replace(
            "@TESTNG_SUITE@", java_c.render_testng_suite(test_nodes, **suite_options),
        )

    if instance_id in language.DIRECT_TEST_COMMANDS:
        run_tests = language.DIRECT_TEST_COMMANDS[instance_id]
        node_paths = set(getattr(language, "DIRECT_TEST_TRACKED_FILES", {}).get(instance_id, ()))
        if language is python_c and instance_id not in python_c.NO_TEST_NODE_APPEND:
            if not test_nodes or any(
                "::" not in node or not node.split("::", 1)[0].endswith(".py") for node in test_nodes
            ):
                raise ValueError(f"Expected file-qualified Python test nodes for {instance_id}")
            node_paths = {node.split("::", 1)[0] for node in test_nodes}
            continuation = " \\\n    "
            nodes = [shlex.quote(node) for node in test_nodes]
            if "@NUMPY_TEST_SELECTORS@" in run_tests:
                run_tests = run_tests.replace(
                    "@NUMPY_TEST_SELECTORS@", continuation.join(f"-t {node}" for node in nodes),
                )
            else:
                run_tests += continuation + continuation.join(nodes)
        output_filter = getattr(language, "DIRECT_TEST_OUTPUT_FILTERS", {}).get(instance_id)
        if output_filter:
            run_tests += f" 2>&1 | {output_filter}"
        multilingual_style = (
            instance_id in python_c.MULTILINGUAL_STYLE_TESTS
            or instance_id in java_c.MULTILINGUAL_STYLE_TESTS
        )
        restore = test_file_cleanup(test, base_commit, node_paths, strict=not multilingual_style)
        fixture_error = "exit 2" if multilingual_style else None
        assets = ""
        for fixture_path in language.DIRECT_TEST_FIXTURES.get(instance_id, ()):
            fixture = fixtures.joinpath(*fixture_path.split("/"))
            assets += write_inline(
                fixture.read_text(encoding="utf-8"), f"/benchmark/{fixture.name}", on_error=fixture_error,
            )
        if assets:
            directory_error = fixture_error or "fail 'Cannot create evaluation fixture directory'"
            assets = f"mkdir -p /benchmark || {directory_error}\n" + assets
        if multilingual_style:
            template = MULTILINGUAL_TEST_SCRIPT
            guard_setup = instance_id in language.GUARDED_MULTILINGUAL_SETUP
            prepare = restore
            if guard_setup:
                prepare = "".join(
                    f"{command} || exit 2\n"
                    for command in restore.splitlines()
                    if command.startswith("git checkout ")
                )
            template = template.replace("@PREPARE_TESTS@", prepare).replace(
                "@APPLY_ERROR@", " || exit 2" if guard_setup else "",
            )
            if instance_id in java_c.MAVEN_METHOD_TEST_COMMANDS:
                if not test_nodes or len(set(test_nodes)) != len(test_nodes):
                    raise ValueError(f"Expected distinct JUnit test nodes for {instance_id}")
                if any(not re.fullmatch(r"(?:[\w$]+\.)+[\w$]+#[\w$]+", node) for node in test_nodes):
                    raise ValueError(f"Expected class#method JUnit selectors for {instance_id}")
                maven_command = java_c.MAVEN_METHOD_TEST_COMMANDS[instance_id]
                run_tests = run_tests.replace(
                    "@MAVEN_TEST_COMMANDS@",
                    " &&\n".join(
                        f"    {maven_command} -Dtest={shlex.quote(node)}"
                        for node in test_nodes
                    ),
                )
                template = template.replace(
                    "git status\n",
                    'ulimit -c 0\n[[ "$(git rev-parse HEAD)" == "@BASE@" ]] || exit 2\ngit status\n',
                ).replace(
                    "git apply -v",
                    "git diff --quiet @BASE@ -- junixsocket-common/src/test/java || exit 2\ngit apply -v",
                )
                restore = "".join(f"{command} || exit 2\n" for command in restore.splitlines())
            build = language.DIRECT_TEST_BUILDS.get(instance_id)
            build = f"{build} || exit 2\n" if build else ""
        else:
            template = DIRECT_TEST_SCRIPT
            build = language.DIRECT_TEST_BUILDS[instance_id]
        script = (
            template.replace(TEST_PATCH_DELIMITER, delimiter)
            .replace("@BASE@", base_commit)
            .replace("@RESTORE_TESTS@", restore)
            .replace("@BUILD@", build.replace("@BASE@", base_commit))
            .replace("@RUN_TESTS@", run_tests)
            .replace("@ASSETS@", assets)
            .replace("@TEST@", test)
        )
        return {"Dockerfile": dockerfile.encode("utf-8"), "eval.sh": script.encode("utf-8")}

    pilot_normalizer = language.PILOT_NORMALIZERS.get(instance_id)
    if pilot_normalizer:
        asset_dir = "/opt/clb-pilot"
        script = PILOT_EVAL_SCRIPT.replace("@NORMALIZE@", pilot_normalizer)
    else:
        asset_dir = "/benchmark"
        script = EVAL_SCRIPT.replace("@SETUP@", java_c.EVAL_SETUP.get(instance_id, ""))
    if project is None:
        project = instance_id.rsplit("-", 1)[0].removesuffix("-clb")
    build = language.BUILD_OVERRIDES.get(instance_id, language.BUILD_BY_PROJECT[project])
    test_commands = language.TEST_COMMANDS[instance_id]
    adapter = f"#!/usr/bin/env bash\n{build}run_project_tests() {{\n{test_commands}"
    assets = [f"mkdir -p {asset_dir} || fail 'Cannot create evaluation fixture directory'\n"]
    assets.append(write_inline(adapter, f"{asset_dir}/case_adapter.sh"))

    sources = language.PROJECT_FIXTURES.get(project, ()) + language.INSTANCE_FIXTURES.get(instance_id, ())
    for source in sorted(sources, key=lambda path: path.rsplit("/", 1)[-1]):
        fixture = fixtures.joinpath(*source.split("/"))
        assets.append(write_inline(fixture.read_text(encoding="utf-8"), f"{asset_dir}/{fixture.name}"))

    script = (
        script.replace(TEST_PATCH_DELIMITER, delimiter)
        .replace("@BASE@", base_commit)
        .replace("@TEST@", test)
        .replace("@ASSETS@", "".join(assets))
    )
    return {"Dockerfile": dockerfile.encode("utf-8"), "eval.sh": script.encode("utf-8")}


def main():
    from .tasks import plan_updates, write_generated

    parser = argparse.ArgumentParser(description="Generate or verify CLB's checked-in Dockerfile and eval.sh files.")
    parser.add_argument("task_repo", nargs="?", default=Path.cwd(), type=Path)
    parser.add_argument("--instance_ids", nargs="+", default=[], help="Select tasks by instance ID")
    parser.add_argument("-i", "--instance", action="append", default=[], help="Select one instance (repeatable)")
    parser.add_argument("--check", action="store_true", help="Report missing or stale generated files")
    args = parser.parse_args()

    try:
        task_count, updates = plan_updates(args.task_repo, args.instance_ids + args.instance)
    except (OSError, KeyError, ValueError, YAMLError) as exc:
        parser.error(str(exc))

    if args.check:
        for path in updates:
            print(f"Missing or stale: {path.relative_to(args.task_repo)}")
        print(f"Checked {task_count} tasks, {len(updates)} files differ.")
        return int(bool(updates))

    write_generated(updates)
    print(f"Generated files for {task_count} tasks, wrote {len(updates)} files.")
    return 0
