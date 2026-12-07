"""Helpers for validating and preparing generator inputs."""

from swebench.utils import generate_heredoc_delimiter

from .constants import END_TEST_OUTPUT, TEST_PATCH_DELIMITER


def task_image(instance_id: str, metadata: dict, *, rebuilt: bool = False) -> str:
    image = metadata["image"]
    # A renamed task can still pull its existing public image during migration.
    image_ids = (instance_id, metadata.get("previous_instance_id", instance_id))
    allowed = {
        f"yutu0814/sweb.eval.x86_64.{name.replace('__', '_1776_').lower()}:latest"
        for name in image_ids
    }
    if image not in allowed or metadata.get("image_name", image) != image:
        raise ValueError(f"Unexpected CLB image for {instance_id}")
    rebuilt_image = metadata.get("rebuilt_image")
    if rebuilt_image is not None:
        image_key = instance_id.replace("__", "_1776_").lower()
        if rebuilt_image != f"yutu0814/sweb.eval.x86_64.{image_key}:latest":
            raise ValueError(f"Unexpected rebuilt image for {instance_id}")
    if not rebuilt:
        return image
    if rebuilt_image is None:
        raise ValueError(f"No rebuilt image declared for {instance_id}")
    return rebuilt_image


def prepare_test_patch(instance_id: str, test_patch: str, *, delimiter: str = TEST_PATCH_DELIMITER) -> str:
    """Normalize line endings and guard the shell heredoc against early termination."""
    test = test_patch.replace("\r\n", "\n").rstrip("\n")
    if not test or delimiter in test.splitlines():
        raise ValueError(f"Cannot embed test patch for {instance_id}")
    return test


def write_inline(content: str, target: str, *, on_error: str | None = None) -> str:
    """Write an evaluation fixture after the candidate patch has been applied."""
    # SWE-bench strips these shell lines and inserts grading at the output marker.
    removed_lines = {"#!/bin/bash", "set -uxo pipefail"}
    if (
        not content.endswith("\n")
        or removed_lines.intersection(content.splitlines())
        or END_TEST_OUTPUT in content
    ):
        raise ValueError(f"Cannot embed evaluation fixture: {target}")
    delimiter = generate_heredoc_delimiter(content)
    on_error = on_error or f"fail 'Cannot write {target}'"
    return f"cat > {target} <<'{delimiter}' || {on_error}\n{content}{delimiter}\n"
