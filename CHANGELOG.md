# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Type alias `QueryType = Literal["biz", "rent", "presale", "saleremark"]`
  exposed from `lvr.scrape`, so MCP clients see the four valid values up
  front instead of discovering them via a runtime `ValueError`.
- E2E test coverage for `saleremark` (預售屋建案) — previously only the
  other three query types were exercised.
- PyPI metadata in `pyproject.toml`: license, authors, keywords,
  classifiers, and project URLs.
- Shield badges in both English and Traditional Chinese READMEs.
- `CONTRIBUTING.md` with the local dev workflow.

### Changed
- `start_year` / `end_year` no longer have hardcoded ROC defaults
  (previously 112–114). They default to `None` and are computed at call
  time as "last year through this year" in the ROC calendar, so the tool
  no longer becomes stale as time passes.
- `query_real_price` now waits for the actual `SERVICE/QueryPrice`
  response via `page.expect_response` (30s timeout) instead of sleeping a
  fixed 15 seconds. Late or missing responses now raise instead of being
  silently swallowed as an empty list.
- Form-filling JavaScript no longer interpolates Python values via
  f-string; values cross the bridge as `evaluate` arguments.
- `_lookup_city` / `_lookup_town` are still synchronous (`urllib`) but
  are now invoked via `asyncio.to_thread` so they don't block the event
  loop while the Playwright session is open.

## [0.1.0]

### Added
- Initial release.
- Single MCP tool `query_real_price_tool` for querying Taiwan's 實價登錄
  (real estate transaction registry) by city, district, road, building,
  date range, and transaction type.
- Four supported `query_type` values: `biz` (買賣), `rent` (租賃),
  `presale` (預售屋), `saleremark` (預售屋建案).
- Playwright-based scraper of `lvr.land.moi.gov.tw` with bot-detection
  bypass via `navigator.webdriver` override.
- E2E test runner `tests/test_all_tools.py`.
- English and Traditional Chinese READMEs.
- GitHub Actions workflow for publishing to PyPI via OIDC trusted
  publishing.
