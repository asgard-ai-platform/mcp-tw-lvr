from fastmcp import FastMCP

from lvr.adapter import normalize
from lvr.scrape import QueryType, query_real_price

mcp = FastMCP("tw-lvr")


@mcp.tool()
async def query_real_price_tool(
    city: str = "高雄市",
    town: str = "",
    road: str = "",
    building: str = "",
    start_year: int | None = None,
    start_month: int = 1,
    end_year: int | None = None,
    end_month: int = 12,
    query_type: QueryType = "biz",
    raw: bool = False,
) -> list[dict]:
    """查詢台灣實價登錄資料。

    年份為民國年（西元 - 1911）。若未指定 start_year/end_year，
    預設為去年初到今年底。

    query_type 可選：
    - biz：買賣
    - rent：租賃
    - presale：預售屋
    - saleremark：預售屋建案

    回傳結果預設經過 lvr.adapter.normalize 處理，欄位以可讀的英文鍵
    回傳（例如 address / total_price / unit_price / building_name）。
    若需要政府 API 原始的 single-letter key（'a', 'tp', 'p' …），
    傳 raw=True。
    """
    records = await query_real_price(
        city=city,
        town=town,
        road=road,
        building=building,
        start_year=start_year,
        start_month=start_month,
        end_year=end_year,
        end_month=end_month,
        query_type=query_type,
    )
    if raw:
        return records
    return normalize(records, query_type)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
