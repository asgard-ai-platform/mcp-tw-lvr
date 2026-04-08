# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`mcp-tw-lvr` is a FastMCP server that exposes Taiwan's 實價登錄 (real estate transaction registry) as an MCP tool. It uses Playwright to automate the government's web portal (`lvr.land.moi.gov.tw`) and intercepts the `QueryPrice` API responses.

## Commands

```bash
# Install dependencies
uv sync

# Install Playwright browser
uv run playwright install chromium

# Run the MCP server (used by MCP clients)
uv run mcp-tw-lvr

# Run the scraper standalone (writes results.json)
uv run python src/lvr/scrape.py

# Run all tests (pytest)
uv run pytest

# Run only the live e2e tests (slow ~45s each, hits real portal)
uv run pytest -m e2e -v

# Skip e2e for fast unit-only run
uv run pytest -m "not e2e"
```

## Architecture

```
src/lvr/
├── scrape.py    # Playwright scraper — returns raw QueryPrice records
├── adapter.py   # Pure-function shape converter (raw → friendly keys)
└── server.py    # FastMCP wrapper — applies adapter by default
```

- **[src/lvr/scrape.py](src/lvr/scrape.py)** — Core Playwright scraper. `query_real_price()` is the main async function. It:
  1. Resolves city/town names to codes via the government's `/SERVICE/CITY` JSON API (wrapped in `asyncio.to_thread` so the sync `urllib` calls don't block the event loop)
  2. Launches headless Chromium with a `navigator.webdriver` override to bypass bot detection
  3. Navigates to the portal, fills the search form by passing values to `frame.evaluate(script, args)` (no f-string interpolation into JS source)
  4. Submits and uses `page.expect_response` to wait for the actual `SERVICE/QueryPrice` response (30s timeout) instead of a fixed sleep — late/missing responses raise instead of being silently swallowed
  5. Returns the **raw** list of result dicts (single-letter keys like `"a"` = address, `"tp"` = total price, `"p"` = unit price). Also exports the `QueryType = Literal[...]` alias.

- **[src/lvr/adapter.py](src/lvr/adapter.py)** — Pure functions that map raw QueryPrice records to dicts with friendly English keys. Each `query_type` has its own mapping table because the upstream schemas differ (saleremark in particular is a project listing with an entirely separate shape). Internal/UI-only fields are dropped; mapped keys are always present in the output for stable downstream parsing.

- **[src/lvr/server.py](src/lvr/server.py)** — FastMCP server wrapper. Exposes `query_real_price_tool` as a single MCP tool. By default it pipes the scraper's raw output through `adapter.normalize()`; `raw=True` bypasses the adapter.

- **[.mcp.json](.mcp.json)** — Local MCP server config for Claude Code. Runs the server via `uv run mcp-tw-lvr`.

## Key Details

- Years use the **民國 (ROC calendar)**: 2024 CE = 113, 2025 CE = 114. If `start_year` / `end_year` aren't passed, the scraper computes them at call time as "last year through this year".
- `query_type` values: `"biz"` (買賣), `"rent"` (租賃), `"presale"` (預售屋), `"saleremark"` (預售屋建案). Typed as `Literal` so MCP clients see all four up front.
- The portal embeds the query form in an `index.jsp` iframe — the scraper must target that frame for form interactions.
- The E2E tests in `tests/test_e2e.py` require a live network connection. They're marked with the `e2e` pytest marker so they can be filtered with `-m "not e2e"`. Adapter unit tests in `tests/test_adapter.py` use inline sample dicts and run in milliseconds with no network.
