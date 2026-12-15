# mcp-tw-lvr

[![PyPI version](https://img.shields.io/pypi/v/mcp-tw-lvr)](https://pypi.org/project/mcp-tw-lvr/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-tw-lvr)](https://pypi.org/project/mcp-tw-lvr/)
[![PyPI downloads](https://img.shields.io/pypi/dm/mcp-tw-lvr)](https://pypi.org/project/mcp-tw-lvr/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![CI](https://img.shields.io/github/actions/workflow/status/asgard-ai-platform/mcp-tw-lvr/publish.yml?label=publish)](https://github.com/asgard-ai-platform/mcp-tw-lvr/actions/workflows/publish.yml)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-tw-lvr)](https://github.com/asgard-ai-platform/mcp-tw-lvr/commits/main)

[English](README.md)

透過 Playwright 爬取[內政部不動產成交案件實際資訊資料供應系統](https://lvr.land.moi.gov.tw)的 MCP 伺服器，基於 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) over stdio JSON-RPC 2.0。

> **注意：** 本工具使用 Playwright 自動化操作政府官方網站，每次查詢約需 15–20 秒並會對實際網站發出請求，請節制使用。

## 功能特色

- 可依縣市、鄉鎮市區、路名、社區、交易期間與交易類型查詢台灣實價登錄
- 以 Playwright 操作官方入口網站，不需要 API 金鑰

## 快速開始

### 安裝

```bash
pip install mcp-tw-lvr
```

Playwright 會驅動真實瀏覽器，因此需要先安裝一次 Chromium：

```bash
playwright install chromium
```

其他安裝方式（uv tool、pipx、從原始碼）請見[安裝](#安裝)。

### 搭配 Claude Code

```bash
claude mcp add --transport stdio mcp-tw-lvr -- uvx mcp-tw-lvr
```

### 搭配 Claude Desktop

加入 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "mcp-tw-lvr": {
      "command": "uvx",
      "args": ["mcp-tw-lvr"]
    }
  }
}
```

不需要設定任何環境變數。

## 工具（1）


| 工具 | 說明 |
|------|------|
| `query_real_price_tool` | 依縣市、鄉鎮市區、路名、門牌/社區、交易期間及類型查詢實價登錄資料 |

**`query_type` 選項：**

| 值 | 說明 |
|----|------|
| `biz` | 買賣（sales transactions） |
| `rent` | 租賃（rental transactions） |
| `presale` | 預售屋（pre-sale housing） |
| `saleremark` | 預售屋建案（pre-sale project listings） |

**年份預設：** 若未指定 `start_year` / `end_year`，會在呼叫時動態計算為
「去年初到今年底」（民國年 = 西元 − 1911），不會因為時間流逝而過期。

**回傳格式：** 預設回傳已正規化的 dict，欄位使用易讀的英文 key
（`address`、`total_price`、`unit_price`、`building_name`、`layout`、
`transaction_date`、`latitude`、`longitude` …），各 `query_type` 的欄位
集合略有不同，完整對應表見 [`src/lvr/adapter.py`](src/lvr/adapter.py)。
若想拿原始政府 API 的單字母 key（`a`、`tp`、`p` …），傳 `raw=True`。

## 使用範例

### 查詢高雄市買賣行情

> **你：** 我想知道高雄市鹽埕區今年的房屋售價

**AI 呼叫：**

```
query_real_price_tool(
  city = "高雄市",
  town = "鹽埕區",
  query_type = "biz",
  start_year = 115,
  start_month = 1,
  end_year = 115,
  end_month = 12,
)
```

**結果：** 以下是 高雄市鹽埕區 115 年（1–3 月）買賣實價登錄統計，共 21 筆，其中 10 筆為特殊關係交易（親友、含租約等），以下以 一般正常交易 11 筆為主分析： ...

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

**結果：** 以下是 台北市信義區 115 年（1–2 月）整戶住宅租賃行情，有效筆數 80 筆： ...

---

## 安裝

### 從 PyPI 安裝（建議）

```bash
# 以 uv tool 方式安裝
uv tool install mcp-tw-lvr

# 一次性：安裝 Playwright 需要的 Chromium 瀏覽器
uvx --from mcp-tw-lvr playwright install chromium

# 啟動 MCP 伺服器
uv tool run mcp-tw-lvr
```

或使用 `pipx`：

```bash
pipx install mcp-tw-lvr
pipx run --spec mcp-tw-lvr playwright install chromium
mcp-tw-lvr
```

### 從原始碼執行（貢獻者）

```bash
git clone https://github.com/asgard-ai-platform/mcp-tw-lvr.git
cd mcp-tw-lvr
uv sync
uv run playwright install chromium
uv run mcp-tw-lvr

# 互動式開發／測試（MCP Inspector）
uv run mcp dev src/lvr/server.py
```

### Claude Code／MCP 客戶端整合

從 PyPI 安裝後，於 MCP 客戶端設定（例如 `~/.claude.json` 或專案根目錄的
`.mcp.json`）加入：

```json
{
  "mcpServers": {
    "mcp-tw-lvr": {
      "command": "uvx",
      "args": ["mcp-tw-lvr"]
    }
  }
}
```

若要從本地 clone 執行，請改用專案內附的 `.mcp.json` 樣式：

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
# 快速單元測試（不需網路）
uv run pytest -m "not e2e"

# 對實際網站的 E2E 測試（每個約 30-60 秒）
uv run pytest -m e2e -v
```

完整開發流程請參見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 授權

MIT License
