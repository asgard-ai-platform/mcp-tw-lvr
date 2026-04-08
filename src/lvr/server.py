from fastmcp import FastMCP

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
) -> list[dict]:
    """查詢台灣實價登錄資料。

    年份為民國年（西元 - 1911）。若未指定 start_year/end_year，
    預設為去年初到今年底。

    query_type 可選：
    - biz：買賣
    - rent：租賃
    - presale：預售屋
    - saleremark：預售屋建案
    """
    return await query_real_price(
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


def main():
    mcp.run()


if __name__ == "__main__":
    main()
