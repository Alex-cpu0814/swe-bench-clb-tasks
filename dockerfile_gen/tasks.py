"""Read CLB tasks and update their generated files."""

import json
from pathlib import Path

from swebench.task.repo import load_yaml, task_dirs

from . import java_c, python_c, render_files
from .utils import task_image


def plan_updates(task_repo: Path, instance_ids: list[str] | None) -> tuple[int, dict[Path, bytes]]:
    """Return the number of selected tasks and the files that need to be written."""
    tasks = {path.name: path for path in task_dirs(task_repo)}
    if not tasks:
        raise ValueError("No CLB tasks found")
    selected = sorted(set(instance_ids or tasks))
    if unknown := set(selected) - tasks.keys():
        raise ValueError(f"Unknown instances: {', '.join(sorted(unknown))}")

    updates = {}
    for name in selected:
        directory = tasks[name]
        metadata = load_yaml(directory / "task.yaml")
        if metadata["instance_id"] != name:
            raise ValueError(f"Task metadata does not match directory name: {name}")
        image = task_image(name, metadata)
        patch = (directory / "test.patch").read_bytes().decode("utf-8")
        project = metadata["repo"].lower().replace("/", "__")
        test_nodes = ()
        if (
            name in python_c.DIRECT_TEST_COMMANDS
            or name in java_c.MAVEN_METHOD_TEST_COMMANDS
            or name in {"lwjgl__lwjgl3-87", "lwjgl__lwjgl3-115", "lwjgl__lwjgl3-418", "lwjgl__lwjgl3-496", "lwjgl__lwjgl3-673"}
        ):
            tests = json.loads((directory / "tests.json").read_text(encoding="utf-8"))
            test_nodes = tests["PASS_TO_PASS"] + tests["FAIL_TO_PASS"]
        generated = render_files(
            name, metadata.get("cohort"), metadata["base_commit"], image, patch,
            repo=metadata["repo"], project=project, test_nodes=test_nodes,
        )
        for filename, content in generated.items():
            path = directory / filename
            if not path.is_file() or path.read_bytes() != content:
                updates[path] = content
    return len(selected), updates


def write_generated(updates: dict[Path, bytes]) -> None:
    for path, content in updates.items():
        path.write_bytes(content)
