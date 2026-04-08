#!/usr/bin/env python3
"""E2E test runner for all MCP tools.

Runs each tool with test parameters against the live site.

Usage:
    python tests/test_all_tools.py
"""

import sys
import asyncio
import traceback

from lvr.scrape import query_real_price

results = []


def run_test(label: str, coro):
    """Run a single async tool test and record the result."""
    print(f"\n{'='*60}")
    print(f"TEST: {label}")
    print(f"{'='*60}")
    try:
        result = asyncio.run(coro)
        print(f"  PASS — {len(result)} 筆")
        for row in result[:2]:
            addr = row.get("a", "")
            price = row.get("tp", "") or row.get("p", "")
            print(f"    {addr} | {price}")
        results.append(("PASS", label))
    except Exception as e:
        print(f"  FAIL: {e}")
        traceback.print_exc()
        results.append(("FAIL", label))


def main():
    run_test(
        "query_real_price biz 高雄市鹽埕區",
        query_real_price(city="高雄市", town="鹽埕區", query_type="biz",
                         start_year=113, start_month=1, end_year=114, end_month=12),
    )
    run_test(
        "query_real_price rent 高雄市鹽埕區",
        query_real_price(city="高雄市", town="鹽埕區", query_type="rent",
                         start_year=113, start_month=1, end_year=114, end_month=12),
    )
    run_test(
        "query_real_price presale 台北市",
        query_real_price(city="台北市", query_type="presale",
                         start_year=113, start_month=1, end_year=114, end_month=12),
    )
    run_test(
        "query_real_price saleremark 台北市",
        query_real_price(city="台北市", query_type="saleremark",
                         start_year=113, start_month=1, end_year=114, end_month=12),
    )

    print(f"\n{'#'*60}")
    print("TEST SUMMARY")
    print(f"{'#'*60}")

    passed = sum(1 for status, _ in results if status == "PASS")
    failed = sum(1 for status, _ in results if status == "FAIL")

    for status, name in results:
        icon = "+" if status == "PASS" else "X"
        print(f"  [{icon}] {name}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
