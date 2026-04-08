# Contributing to mcp-tw-lvr

Thanks for your interest in improving this MCP server. This document covers
the local dev workflow.

## Prerequisites

- Python 3.12+
- [`uv`](https://github.com/astral-sh/uv) for dependency / venv management

## Setup

```bash
git clone https://github.com/asgard-ai-platform/mcp-tw-lvr.git
cd mcp-tw-lvr
uv sync                     # also installs the `dev` dependency group (pytest)
uv run playwright install chromium
```

## Running the server locally

```bash
# Run via the entry point defined in pyproject.toml
uv run mcp-tw-lvr

# Or interactively with the MCP Inspector
uv run mcp dev src/lvr/server.py
```

## Running the scraper standalone

`src/lvr/scrape.py` is a regular Python module — you can call it directly
without going through the MCP layer:

```bash
uv run python src/lvr/scrape.py
```

This runs the bottom-of-file `main()` against 高雄市鹽埕區 and dumps the
result to `results.json`.

## Tests

Tests use `pytest`. Async tests are auto-detected via
`asyncio_mode = "auto"`.

```bash
# Run everything (default)
uv run pytest

# Run only the live e2e tests (each ~30-60s, hits the gov portal)
uv run pytest -m e2e -v

# Skip the e2e tests for a fast unit-only run
uv run pytest -m "not e2e"
```

A green e2e run means:

1. The portal is reachable.
2. The Playwright form-filling pipeline still matches the page DOM.
3. The `SERVICE/QueryPrice` API is still returning the expected JSON shape.

If a test fails after a portal redesign, the most likely culprits are the
selectors in `query_real_price` (`#p_city`, `#p_town`, `.form-button[go_type='list']`,
the `pills-*-tab` IDs) and the `SERVICE/QueryPrice` URL pattern.

## Submitting changes

1. Branch from `main` (`fix/...`, `feat/...`, `docs/...`).
2. Make your change. Run the relevant tests with `pytest`:
   - Adapter/unit changes: `uv run pytest -m "not e2e"` (fast, no network).
   - Scraper changes: `uv run pytest -m e2e -v` and paste the row counts in
     your PR description.
3. Open a PR against `main`.

## Project layout

```
src/lvr/
├── scrape.py      # Playwright scraper + city/town code lookups
├── adapter.py     # Pure-function raw → friendly-key normalizer
└── server.py      # FastMCP wrapper exposing query_real_price_tool
tests/
├── test_adapter.py   # Adapter unit tests (inline samples, no network)
└── test_e2e.py       # Live-portal integration tests (pytest -m e2e)
```

See [CLAUDE.md](CLAUDE.md) for a deeper architecture note.
