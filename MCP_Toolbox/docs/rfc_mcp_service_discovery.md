# RFC: MCP 服務發現與工具註冊表

## 1. 概述

**標題**: RFC: MCP 服務發現與工具註冊表
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-20
**相關組件**: `data/project_tools_registry.json`, `services/tool_search_api`

### 1.1 目的

本文檔定義了 MCP 工具註冊表 (`project_tools_registry.json`) 的數據格式、語義以及服務發現機制。其目的是建立一個標準化的方法來描述、註冊和發現生態系統中的所有工具和服務。

### 1.2 背景與動機

一個可擴展的工具平台需要一種動態發現可用工具的方法。靜態的代碼導入無法滿足這一需求。通過一個中心化的註冊表，可以：

1.  **統一管理**: 集中管理所有本地和遠程工具的元數據。
2.  **動態發現**: 允許應用程式在運行時查詢和發現可用工具。
3.  **語義描述**: 通過豐富的元數據，支持基於語意的工具搜索和匹配。
4.  **解耦合**: 工具的使用者無需知道工具的具體實現細節和位置。

## 2. 工具註冊表數據格式

工具註冊表是一個 JSON 檔案，位於 `data/project_tools_registry.json`。

### 2.1 根對象結構

```json
{
  "version": "1.0", // (可選) 註冊表版本
  "tools": [
    // 工具列表
  ]
}
```

### 2.2 單個工具條目 (Tool Entry) 格式

每個工具條目是一個包含以下字段的 JSON 對象：

| 字段 | 類型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | string | 是 | 工具的全局唯一識別符。 |
| `name` | string | 是 | 工具的可讀名稱。 |
| `description` | string | 是 | 工具功能的簡潔描述。 |
| `path` | string | 是 | 工具的路徑。對於本地 Python 腳本，是相對於項目根目錄的文件路徑；對於外部服務，是啟動腳本或 API 端點。 |
| `runtime` | string | 是 | 工具的運行環境 (如 "python", "nodejs", "docker", "external_api")。 |
| `category` | string | 否 | 工具的分類 (如 "data_processing", "memory", "llm", "service")。 |
| `project` | string | 否 | 工具所屬的項目名稱。 |
| `status` | string | 否 | 工具的當前狀態 (如 "active", "deprecated", "experimental")。 |
| `url` | string | 否 | 對於外部服務，這是服務的基礎 URL。 |
| `entrypoint` | string | 否 | 對於服務，這是啟動腳本的入口點 (如 "server.js")。 |
| `port` | integer | 否 | 對於服務，這是默認運行的端口。 |
| `metadata` | object | 否 | 一個包含任意額外信息的對象。 |

### 2.3 示例

```json
{
  "version": "1.0",
  "tools": [
    {
      "id": "tool_0",
      "name": "Excel 處理器",
      "description": "處理 Excel 文件的解析和操作",
      "path": "MCP_Toolbox/tools/excel_processor.py",
      "runtime": "python",
      "category": "data_processing",
      "project": "MCP_Toolbox"
    },
    {
      "id": "tool_5",
      "name": "BMAD API Service",
      "description": "A RESTful API wrapper for the BMAD-METHOD framework",
      "path": "bmad-api-service/server.js",
      "runtime": "nodejs",
      "category": "service",
      "project": "BMAD-METHOD",
      "url": "http://localhost:3000",
      "entrypoint": "server.js",
      "port": 3000
    },
    {
      "id": "tool_external_1",
      "name": "外部天氣 API",
      "description": "提供當前天氣資訊",
      "path": "https://api.weather.com/v1/current",
      "runtime": "external_api",
      "category": "information",
      "project": "ExternalServices",
      "url": "https://api.weather.com/v1",
      "metadata": {
        "api_docs": "https://docs.weather.com/api",
        "required_params": ["location"]
      }
    }
  ]
}
```

## 3. 服務發現機制

### 3.1 本地發現

應用程式可以直接讀取 `data/project_tools_registry.json` 檔案來獲取所有已註冊工具的列表。

### 3.2 通過 Tool Search API 發現

`services/tool_search_api` 提供了一個 HTTP 接口來查詢註冊表。

#### 3.2.1 API 端點 (建議)

*   `GET /tools`: 獲取所有工具的列表。
*   `GET /tools/{id}`: 根據 ID 獲取單個工具的詳細信息。
*   `GET /tools/search?query={query}&category={category}`: 根據查詢字符串和/或分類搜尋工具。

#### 3.2.2 整合 `AgentHost`

`AgentHost` 類應使用此註冊表來：

1.  **語義搜索**: 理解用戶請求，並根據工具的 `description` 和 `metadata` 在註冊表中搜尋最匹配的工具。
2.  **工具調用**: 獲取工具的 `path`, `runtime`, `url` 等信息，以正確的方式調用它（例如，執行 Python 腳本或向外部 API 發送請求）。

## 4. 行為規範

- **唯一性**: `id` 字段在整個註冊表中必須是唯一的。
- **一致性**: 工具的 `path` 和 `runtime` 必須準確反映其實際的啟動方式。
- **可擴展性**: `metadata` 字段允許添加未來所需的任何額外信息，而不破壞現有結構。
- **動態更新**: (未來) 註冊表應支持動態更新，允許在不重啟服務的情況下添加或移除工具。

## 5. 與 `MCPToolboxManager` 的關係

- `MCPToolboxManager` 主要管理在當前 Python 程序中**已加載並實例化**的工具。
- `project_tools_registry.json` 則是**所有可用**工具的全局目錄，無論它們是否已被加載。
- `services/tool_search_api` 充當了基於註冊表的發現服務，可以為 `MCPToolboxManager` 或其他客戶端提供工具信息。