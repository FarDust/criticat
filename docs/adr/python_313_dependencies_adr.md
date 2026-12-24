# Python 3.13 and current libraries

Status: accepted, 2026-12-23

## Context

The project ran on Python 3.10 with libraries from early 2025. Projects should run on Python 3.12 or newer and share library versions, so that uv can share the installed files between them.

## Decision

- Pin Python 3.13; allow 3.12. The Docker image uses `python:3.13-slim`.
- Raise every dependency to its current release, except the MCP SDK.
- Keep `mcp` below 2. `fastapi-mcp` 0.4.0 is the newest release, and creating its server fails with `mcp` 2.

## Alternatives

- Move to `mcp` 2 and mount its own server in the FastAPI app instead of `fastapi-mcp`: this replaces a library and changes the tools that clients see.
- Keep `fastapi-mcp` 0.2: it only delays the same change.

## Consequences

- `mcp` is not shared with projects that use version 2.
- `FastApiMCP.mount()` still serves SSE at `/mcp`, but it is deprecated in favour of `mount_sse()` and `mount_http()`.
- `FastApiMCP` no longer accepts `base_url`. Code that passes it has to drop the argument.

## Verification

The 11 tests pass before and after. Offline checks with a fake model give the same results before and after: the review graph on a real PDF, the Vertex AI chains without a request, and the MCP servers over stdio and SSE. Not run: Docker build and calls to Vertex AI or GitHub.
