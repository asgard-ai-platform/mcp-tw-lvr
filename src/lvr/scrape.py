import asyncio
import json
import logging
import urllib.request
from datetime import datetime
from typing import Literal

from playwright.async_api import async_playwright


QueryType = Literal["biz", "rent", "presale", "saleremark"]


logger = logging.getLogger(__name__)


def _fetch_json(url: str) -> list[dict]:
    with urllib.request.urlopen(url) as r:
        return json.loads(r.read())


def _lookup_city(city_name: str) -> str:
    """將縣市名稱轉換為代碼，例如「高雄市」→「E」。"""
    cities = _fetch_json("https://lvr.land.moi.gov.tw/SERVICE/CITY")
    # 把台/臺 視為相同
    normalized = city_name.replace("台", "臺")
    for c in cities:
        if c["title"] == normalized or c["title"] == city_name:
            return c["code"]
    available = [c["title"] for c in cities]
    raise ValueError(f"找不到縣市「{city_name}」，可用：{available}")


def _lookup_town(city_code: str, town_name: str) -> str:
    """將鄉鎮市區名稱轉換為代碼，例如「鹽埕區」→「E01」。"""
    towns = _fetch_json(f"https://lvr.land.moi.gov.tw/SERVICE/CITY/{city_code}/")
    for t in towns:
        if t["title"] == town_name:
            return t["code"]
    available = [t["title"] for t in towns]
    raise ValueError(f"找不到鄉鎮市區「{town_name}」，可用：{available}")


QUERY_TYPES = {
    "biz":        "pills-sale-tab",       # 買賣
    "rent":       "pills-rent-tab",       # 租賃
    "presale":    "pills-presale-tab",    # 預售屋
    "saleremark": "pills-saleremark-tab", # 預售屋建案
}


async def query_real_price(
    city: str = "高雄市",
    town: str = "",                    # 鄉鎮市區名稱，例如「鹽埕區」
    road: str = "",                    # 街道名稱
    building: str = "",                # 門牌/社區名稱
    start_year: int | None = None,     # 民國年；預設為去年
    start_month: int = 1,
    end_year: int | None = None,       # 民國年；預設為今年
    end_month: int = 12,
    query_type: QueryType = "biz",  # "biz"=買賣, "rent"=租賃, "presale"=預售屋, "saleremark"=預售屋建案
) -> list[dict]:
    """查詢實價登錄資料，回傳結果 list。"""

    if query_type not in QUERY_TYPES:
        raise ValueError(f"query_type 必須是 {list(QUERY_TYPES.keys())} 之一")

    # 預設查詢區間：去年初到今年底
    current_roc_year = datetime.now().year - 1911
    if end_year is None:
        end_year = current_roc_year
    if start_year is None:
        start_year = current_roc_year - 1

    # _lookup_* 內部用同步 urllib，包 to_thread 避免 block event loop
    city_code = await asyncio.to_thread(_lookup_city, city)
    town_code = (
        await asyncio.to_thread(_lookup_town, city_code, town) if town else ""
    )
    logger.info(f"查詢：{city}（{city_code}）{'/ ' + town if town else ''} [{query_type}]")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        # 注入 init script，讓 navigator.webdriver 回傳 undefined，繞過反爬蟲偵測
        context = await browser.new_context()
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        page = await context.new_page()

        await page.goto("https://lvr.land.moi.gov.tw/", wait_until="networkidle")
        await page.wait_for_timeout(2000)

        frame = next(f for f in page.frames if "index.jsp" in f.url)

        # 切換查詢類型 tab（改變 hidden #qryType 欄位）
        tab_id = QUERY_TYPES[query_type]
        await frame.evaluate(
            "(tabId) => { document.querySelector('#' + tabId).click(); }",
            tab_id,
        )
        await page.wait_for_timeout(500)

        # 縣市：觸發 change 讓 town 下拉動態載入
        await frame.evaluate(
            """(cityCode) => {
                var el = document.querySelector("#p_city");
                el.value = cityCode;
                el.dispatchEvent(new Event("change", {bubbles: true}));
            }""",
            city_code,
        )

        # 鄉鎮市區
        if town_code:
            await frame.wait_for_function(
                'document.querySelector("#p_town").options.length > 1'
            )
            await frame.evaluate(
                """(townCode) => {
                    var el = document.querySelector("#p_town");
                    el.value = townCode;
                    el.dispatchEvent(new Event("change", {bubbles: true}));
                }""",
                town_code,
            )

        # 交易期間
        await frame.evaluate(
            """(args) => {
                document.querySelector("#p_startY").value = String(args.startYear);
                document.querySelector("#p_startM").value = String(args.startMonth);
                document.querySelector("#p_endY").value = String(args.endYear);
                document.querySelector("#p_endM").value = String(args.endMonth);
            }""",
            {
                "startYear": start_year,
                "startMonth": start_month,
                "endYear": end_year,
                "endMonth": end_month,
            },
        )

        if road:
            await frame.fill("#p_road", road)
        if building:
            await frame.fill("#p_build", building)

        # 送出查詢並等待 QueryPrice API 回應，而不是固定睡 15 秒
        try:
            async with page.expect_response(
                lambda r: "SERVICE/QueryPrice" in r.url and r.status == 200,
                timeout=30000,
            ) as response_info:
                await frame.evaluate("""() => {
                    var btn = document.querySelector(".form-button[go_type='list']");
                    if (btn) btn.click();
                }""")
                logger.info("已送出查詢，等待回應...")

            response = await response_info.value
            data = await response.json()
        finally:
            await context.close()
            await browser.close()

    if not isinstance(data, list):
        raise RuntimeError(
            f"QueryPrice 回應格式非預期：{type(data).__name__}"
        )

    logger.info(f"[API] 取得 {len(data)} 筆結果")
    return data


async def main():
    data = await query_real_price(
        city="高雄市",
        town="鹽埕區",
        start_year=112,
        start_month=1,
        end_year=114,
        end_month=12,
        query_type="rent",
    )

    logger.info(f"\n共 {len(data)} 筆")
    for row in data[:3]:
        addr = row.get("a", "")
        price = row.get("tp", "")
        unit = row.get("p", "")
        logger.info(f"  {addr} | 總價 {price} | 單價 {unit} 元/坪")

    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info("\n完整資料已存至 results.json")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    asyncio.run(main())
