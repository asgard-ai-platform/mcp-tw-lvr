"""End-to-end tests against the live lvr.land.moi.gov.tw portal.

These tests drive a real headless Chromium and hit the government site,
so each one takes ~30-60s. They are marked with `e2e` so callers can
opt out via `pytest -m "not e2e"` if they want a fast unit-only run.

Run only these:
    uv run pytest tests/test_e2e.py -v

Skip all e2e tests:
    uv run pytest -m "not e2e"
"""

import pytest

from lvr.scrape import query_real_price
from lvr.server import query_real_price_tool


pytestmark = pytest.mark.e2e


_DATE_RANGE = {
    "start_year": 113,
    "start_month": 1,
    "end_year": 114,
    "end_month": 12,
}


async def test_biz_kaohsiung_yancheng():
    """買賣 — 高雄市鹽埕區 should return rows with address + total price."""
    data = await query_real_price(
        city="高雄市", town="鹽埕區", query_type="biz", **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    assert sample.get("a"), "biz row missing address (raw key 'a')"
    assert sample.get("tp"), "biz row missing total price (raw key 'tp')"


async def test_rent_kaohsiung_yancheng():
    """租賃 — 高雄市鹽埕區 should return rows with address + total price."""
    data = await query_real_price(
        city="高雄市", town="鹽埕區", query_type="rent", **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    assert sample.get("a"), "rent row missing address (raw key 'a')"
    assert sample.get("tp"), "rent row missing total price (raw key 'tp')"


async def test_presale_taipei():
    """預售屋 — 台北市 should return rows with address + total price."""
    data = await query_real_price(
        city="台北市", query_type="presale", **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    assert sample.get("a"), "presale row missing address (raw key 'a')"
    assert sample.get("tp"), "presale row missing total price (raw key 'tp')"


async def test_saleremark_taipei():
    """預售屋建案 — 台北市 returns project listings (different schema)."""
    data = await query_real_price(
        city="台北市", query_type="saleremark", **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    # saleremark uses 'addr' / 'name' instead of 'a' / 'tp'
    assert sample.get("addr") or sample.get("name"), (
        "saleremark row missing both 'addr' and 'name'"
    )


async def test_mcp_tool_returns_normalized_by_default():
    """The MCP tool should return adapter-normalized records by default."""
    fn = getattr(query_real_price_tool, "fn", query_real_price_tool)
    data = await fn(
        city="高雄市", town="鹽埕區", query_type="biz", **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    # Friendly keys present...
    assert "address" in sample
    assert "total_price" in sample
    assert "unit_price" in sample
    # ...and raw single-letter keys are gone.
    assert "a" not in sample
    assert "tp" not in sample
    assert "p" not in sample


async def test_mcp_tool_raw_flag_returns_raw_records():
    """raw=True should bypass the adapter and return original API keys."""
    fn = getattr(query_real_price_tool, "fn", query_real_price_tool)
    data = await fn(
        city="高雄市", town="鹽埕區", query_type="biz", raw=True, **_DATE_RANGE
    )
    assert isinstance(data, list)
    assert len(data) > 0
    sample = data[0]
    assert "a" in sample and sample["a"]
    assert "tp" in sample
    assert "address" not in sample
