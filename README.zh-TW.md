# mcp-tw-lvr

[![PyPI version](https://img.shields.io/pypi/v/mcp-tw-lvr)](https://pypi.org/project/mcp-tw-lvr/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-tw-lvr)](https://pypi.org/project/mcp-tw-lvr/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/commits/main)

透過 Playwright 爬取[內政部不動產成交案件實際資訊資料供應系統](https://lvr.land.moi.gov.tw)的 MCP 伺服器，基於 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) over stdio JSON-RPC 2.0。

> **注意：** 本工具使用 Playwright 自動化操作政府官方網站，每次查詢約需 15–20 秒並會對實際網站發出請求，請節制使用。

## 可用工具

| 工具 | 說明 |
|------|------|
| `query_real_price_tool` | 依縣市、鄉鎮市區、路名、門牌/社區、交易期間及類型查詢實價登錄資料 |

**`query_type` 選項：**

| 值 | 說明 |
|----|------|
| `biz` | 買賣 |
| `rent` | 租賃 |
| `presale` | 預售屋 |
| `saleremark` | 預售屋建案 |

**年份預設：** 若未指定 `start_year` / `end_year`，會在呼叫時動態計算為
「去年初到今年底」（民國年 = 西元 − 1911），不會因為時間流逝而過期。

**回傳格式：** 預設回傳已正規化的 dict，欄位使用易讀的英文 key
（`address`、`total_price`、`unit_price`、`building_name`、`layout`、
`transaction_date`、`latitude`、`longitude` …），各 `query_type` 的欄位
集合略有不同，完整對應表見 [`src/lvr/adapter.py`](src/lvr/adapter.py)。
若想拿原始政府 API 的單字母 key（`a`、`tp`、`p` …），傳 `raw=True`。

## 使用範例

### 查詢高雄市買賣行情

> **你：** 查一下高雄市鹽埕區 113 年的房屋買賣實價登錄

**AI 呼叫：**

```
query_real_price_tool(
  city = "高雄市",
  town = "鹽埕區",
  query_type = "biz",
  start_year = 113,
  start_month = 1,
  end_year = 113,
  end_month = 12,
)
```

**結果：** 回傳成交紀錄列表，每筆包含地址（`a`）、總價（`tp`）、單價（`p`）等欄位。

---

### 查詢台北市租金行情

> **你：** 台北市信義區今年的租賃行情怎麼樣？

**AI 呼叫：**

```
query_real_price_tool(
  city = "台北市",
  town = "信義區",
  query_type = "rent",
  start_year = 114,
  start_month = 1,
  end_year = 114,
  end_month = 12,
)
```

---

## 快速開始

```bash
# 安裝依賴
uv sync
uv run playwright install chromium

# 啟動 MCP 伺服器
uv run mcp-tw-lvr

# 互動式開發／測試（MCP Inspector）
uv run mcp dev src/lvr/server.py
```

### Claude Code 整合

專案已內附 `.mcp.json`。若要在其他專案中使用，請在設定檔中加入：

```json
{
  "mcpServers": {
    "mcp-tw-lvr": {
      "command": "uv",
      "args": ["run", "mcp-tw-lvr"],
      "cwd": "/path/to/mcp-tw-lvr"
    }
  }
}
```

## 資料來源

所有資料均爬取自[內政部不動產交易實價查詢服務網](https://lvr.land.moi.gov.tw)，無需 API 金鑰，但每次查詢皆會驅動真實瀏覽器對線上網站發出請求。

## 測試

```bash
# E2E 整合測試（需連線至實際網站，約需 1 分鐘）
uv run python tests/test_all_tools.py
```

## 授權

MIT License
