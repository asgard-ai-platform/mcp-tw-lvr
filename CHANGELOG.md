# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] — 2026-04-08

First PyPI release. Published via GitHub Actions OIDC trusted publishing:
<https://pypi.org/project/mcp-tw-lvr/0.1.0/>.

### Added
- Single MCP tool `query_real_price_tool` for querying Taiwan's 實價登錄
  (real estate transaction registry) by city, district, road, building,
  date range, and transaction type.
- Four supported `query_type` values: `biz` (買賣), `rent` (租賃),
  `presale` (預售屋), `saleremark` (預售屋建案).
- Playwright-based scraper of `lvr.land.moi.gov.tw` with bot-detection
  bypass via `navigator.webdriver` override.
- `lvr.adapter` module with `normalize(records, query_type)` — a pure
  function that converts raw QueryPrice records (cryptic single-letter
  keys like `a` / `tp` / `p`) into dicts with friendly English keys
  (`address` / `total_price` / `unit_price` / …). Each `query_type` has
  its own mapping because the upstream schemas genuinely differ;
  `saleremark` (建案) uses a separate project-listing schema. Internal
  and UI-only fields are dropped; mapped keys are always present in
  the output for stable downstream parsing.
- `query_real_price_tool` applies the adapter by default. Pass
  `raw=True` to bypass it and receive the original API payload.
- Type alias `QueryType = Literal["biz", "rent", "presale", "saleremark"]`
  exposed from `lvr.scrape`, so MCP clients see the four valid values up
  front instead of discovering them via a runtime `ValueError`.
- Pytest infrastructure: `pytest` + `pytest-asyncio` as a PEP 735 dev
  dependency group, `asyncio_mode = "auto"`, and an `e2e` marker so
  live-portal tests can be filtered out of fast unit-only runs via
  `pytest -m "not e2e"`.
- 11 unit tests for the adapter (no network) plus live-portal e2e
  coverage for all four `query_type` values, including verification
  that the MCP tool returns normalized records by default and raw
  records when `raw=True`.
- PyPI metadata in `pyproject.toml`: license, authors, keywords,
  classifiers, and project URLs.
- Shield badges, install instructions, and `CONTRIBUTING.md` covering
  the local dev workflow in both English and Traditional Chinese
  READMEs.
- GitHub Actions workflow (`publish.yml`) for publishing to PyPI via
  OIDC trusted publishing on tagged releases.

### Fixed
- `start_year` / `end_year` no longer carry hardcoded ROC defaults
  (previously 112–114). They default to `None` and are computed at call
  time as "last year through this year" in the ROC calendar, so the
  tool no longer becomes stale as time passes.
- `query_real_price` now waits for the actual `SERVICE/QueryPrice`
  response via `page.expect_response` (30s timeout) instead of sleeping
  a fixed 15 seconds. Late or missing responses raise instead of being
  silently swallowed as an empty list.
- Form-filling JavaScript no longer interpolates Python values via
  f-string; values cross the bridge as `evaluate` arguments.
- `_lookup_city` / `_lookup_town` are still synchronous (`urllib`) but
  are now invoked via `asyncio.to_thread` so they don't block the event
  loop while the Playwright session is open.

[Unreleased]: https://github.com/asgard-ai-platform/mcp-tw-lvr/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/asgard-ai-platform/mcp-tw-lvr/releases/tag/v0.1.0
