"""Tests for the ``criticat-mcp`` entry point."""

import logging
import subprocess
import sys
from collections.abc import Iterator

import pytest

from criticat.interfaces import server
from criticat.models.config import environment


@pytest.fixture
def restore_logging() -> Iterator[logging.Logger]:
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    yield root
    root.handlers[:] = handlers
    root.setLevel(level)


@pytest.fixture
def run_calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, int]]:
    """Record the transport and bind address of each server that is started."""
    calls: list[tuple[str, str, int]] = []

    def run(self: server.FastMCP, transport: str) -> None:
        calls.append((transport, self.settings.host, self.settings.port))

    monkeypatch.setattr(server.FastMCP, "run", run)
    monkeypatch.setattr(server, "configure_logging", lambda level: None)
    monkeypatch.setattr(environment.settings, "server_host", "0.0.0.0")
    monkeypatch.setattr(environment.settings, "server_port", 8000)
    return calls


def test_parse_args_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(environment.settings, "server_host", "127.0.0.9")
    monkeypatch.setattr(environment.settings, "server_port", 8123)
    args = server.parse_args([])
    assert args.transport == "stdio"
    assert args.host == "127.0.0.9"
    assert args.port == 8123
    assert args.log_level == "INFO"


def test_parse_args_reads_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CRITICAT_MCP_TRANSPORT", "sse")
    monkeypatch.setenv("CRITICAT_LOG_LEVEL", "debug")
    args = server.parse_args([])
    assert args.transport == "sse"
    assert args.log_level == "DEBUG"


def test_parse_args_rejects_unknown_transport() -> None:
    with pytest.raises(SystemExit):
        server.parse_args(["--transport", "carrier-pigeon"])


def test_main_runs_stdio_by_default(run_calls: list[tuple[str, str, int]]) -> None:
    server.main([])
    assert run_calls == [("stdio", "0.0.0.0", 8000)]


def test_main_configures_sse_host_and_port(
    run_calls: list[tuple[str, str, int]],
) -> None:
    server.main(["--transport", "sse", "--host", "127.0.0.1", "--port", "9123"])
    assert run_calls == [("sse", "127.0.0.1", 9123)]


def test_main_uses_configured_bind_address(
    monkeypatch: pytest.MonkeyPatch, run_calls: list[tuple[str, str, int]]
) -> None:
    monkeypatch.setattr(environment.settings, "server_host", "127.0.0.9")
    monkeypatch.setattr(environment.settings, "server_port", 8123)
    server.main(["--transport", "sse"])
    assert run_calls == [("sse", "127.0.0.9", 8123)]


def test_main_creates_the_server_with_the_bind_host(
    monkeypatch: pytest.MonkeyPatch, run_calls: list[tuple[str, str, int]]
) -> None:
    created: list[dict[str, object]] = []
    build_server = server.build_server

    def build(**settings: object) -> server.FastMCP:
        created.append(settings)
        return build_server(**settings)

    monkeypatch.setattr(server, "build_server", build)
    server.main(["--transport", "sse", "--host", "0.0.0.0", "--port", "9123"])
    assert created == [{"host": "0.0.0.0", "port": 9123}]


def test_main_handles_keyboard_interrupt(
    monkeypatch: pytest.MonkeyPatch, run_calls: list[tuple[str, str, int]]
) -> None:
    def interrupt(self: server.FastMCP, transport: str) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(server.FastMCP, "run", interrupt)
    server.main([])


def test_configure_logging_moves_handlers_to_stderr(
    restore_logging: logging.Logger,
) -> None:
    restore_logging.addHandler(logging.StreamHandler(sys.stdout))
    server.configure_logging("WARNING")

    streams = [getattr(h, "stream", None) for h in restore_logging.handlers]
    assert sys.stdout not in streams
    assert sys.stderr in streams
    assert restore_logging.level == logging.WARNING


def test_import_writes_nothing_to_stdout() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import logging, criticat.interfaces.server as s; "
                "logging.getLogger('criticat').warning('probe')"
            ),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    assert result.stdout == ""
