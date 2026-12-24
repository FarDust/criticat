"""Tests for the dependency ranges that installs without the lockfile resolve."""

from importlib.metadata import requires

from packaging.requirements import Requirement


def test_mcp_range_excludes_version_2() -> None:
    """mcp 2 removed ``mcp.server.fastmcp.FastMCP``, which the server is built on."""
    requirements = [Requirement(line) for line in requires("criticat") or []]
    mcp = next(r for r in requirements if r.name == "mcp")
    assert mcp.specifier.contains("1.6.0")
    assert not mcp.specifier.contains("2.4.1")
