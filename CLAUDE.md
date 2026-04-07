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

# Run E2E integration tests (hits the live site, slow ~45s each)
uv run python tests/test_all_tools.py
```

## Architecture

- **[src/lvr/scrape.py](src/lvr/scrape.py)** — Core Playwright scraper. `query_real_price()` is the main async function. It:
  1. Resolves city/town names to codes via the government's `/SERVICE/CITY` JSON API
  2. Launches headless Chromium with a `navigator.webdriver` override to bypass bot detection
  3. Navigates to the portal, fills the search form by directly manipulating DOM values and dispatching `change` events
  4. Intercepts network responses containing `SERVICE/QueryPrice` to capture raw JSON results
  5. Returns the raw list of result dicts (keys like `"a"` = address, `"tp"` = total price, `"p"` = unit price)

- **[src/lvr/server.py](src/lvr/server.py)** — FastMCP server wrapper. Exposes `query_real_price_tool` as a single MCP tool.

- **[.mcp.json](.mcp.json)** — Local MCP server config for Claude Code. Runs the server via `uv run mcp-tw-lvr`.

## Key Details

- Years use the **民國 (ROC calendar)**: 2024 CE = 113, 2025 CE = 114.
- `query_type` values: `"biz"` (買賣), `"rent"` (租賃), `"presale"` (預售屋), `"saleremark"` (預售屋建案).
- The portal embeds the query form in an `index.jsp` iframe — the scraper must target that frame for form interactions.
- There is a hardcoded 15-second `wait_for_timeout` after form submission to allow the API response to arrive before closing the browser.
- The E2E test in `tests/test_all_tools.py` is the only test suite and requires a live network connection.
