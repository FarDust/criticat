"""Tests for the files the Docker image needs to install the package."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_docker_context_keeps_the_package_readme() -> None:
    """The build backend fails when the readme named in the metadata is missing."""
    match = re.search(
        r'^readme = "(.+)"$', (ROOT / "pyproject.toml").read_text(), re.MULTILINE
    )
    assert match is not None
    ignored = (ROOT / ".dockerignore").read_text().splitlines()
    assert match.group(1) not in ignored
