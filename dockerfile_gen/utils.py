"""Helpers for validating and preparing generator inputs."""

from swebench.utils import generate_heredoc_delimiter

from .constants import END_TEST_OUTPUT, TEST_PATCH_DELIMITER


def task_image(instance_id: str, metadata: dict) -> str:
    image = metadata["image"]
    image_key = instance_id.replace("__", "_1776_").lower()
    expected = f"yutu0814/sweb.eval.x86_64.{image_key}:latest"
    if image != expected:
        raise ValueError(f"Unexpected CLB image for {instance_id}: {image}")
    return image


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
