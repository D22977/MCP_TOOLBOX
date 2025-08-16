# MCP 工具箱便攜式套件 🚀

## 🎯 概述

這是一個 MCP (Model Context Protocol) 工具生態系統，旨在透過一個統一的、可管理的介面，提供各式各樣的工具與服務。

## ✨ 核心功能 (V2)

- **🔧 服務化架構**: 所有工具都被視為可以獨立啟動和管理的服務。
- **📦 統一啟動器**: 使用 `launch_portable_mcp_suite.py` 作為所有服務的單一入口點。
- **📖 JSON註冊表**: 所有工具的設定（包括安裝和啟動指令）都集中在 `data/project_tools_registry.json` 中進行管理。
- **🌐 跨語言支援**: 註冊表和啟動器設計上支援 Python, Node.js 等不同執行環境的工具。

## 🚀 核心用法 (Core Usage)

`MCP_Toolbox` 的所有核心操作都透過根目錄的 `launch_portable_mcp_suite.py` 腳本進行。

### 1. 列出所有可運行的服務

要查看工具箱中所有已註冊且可以運行的服務，請使用 `list` 指令。

```bash
python launch_portable_mcp_suite.py list
```

輸出將會是一個表格，包含服務的 ID、名稱、執行環境和描述。

### 2. 啟動一個特定的服務

要啟動列表中的任何服務，請使用 `start` 指令，並附上對應的 `tool_id`。

```bash
# 範例：啟動我們新建的「工具搜尋 API 服務」
python launch_portable_mcp_suite.py start tool_21
```

啟動器將會讀取註冊表，找到 `tool_21` 的工作目錄和啟動指令 (`uvicorn main:app --host 0.0.0.0 --port 8000`)，並在背景執行它。

### 3. 使用已啟動的服務

一旦服務啟動（例如我們的搜尋 API），任何 AI 或用戶都可以透過其指定的端口（本例中為 8000）與之互動。

```bash
# 使用 curl 測試已啟動的搜尋服務
curl "http://localhost:8000/search?q=server"
```

### 4. 使用智慧工具搜尋 API 服務

`MCP_Toolbox` 現在提供一個強大的 API 服務，用於搜尋工具。它包含兩種搜尋模式：

-   **關鍵字搜尋 (`/search`)**: 快速、精確的關鍵字匹配。
-   **智慧語意搜尋 (`/intelligent-search`)**: 透過 LLM 理解查詢意圖，提供更相關的結果。

要使用此服務，請先透過主啟動器啟動它：

```bash
python launch_portable_mcp_suite.py start tool_21
```

服務啟動後，您可以透過 `http://localhost:8000` 訪問它。詳細的使用方法和 API 文件請參考服務專屬的 `README.md`：`MCP_Toolbox/services/tool_search_api/README.md`。

## ⚠️ 當前挑戰：端口管理與整合

*問題:* 「工具搜尋 API 服務」目前在 `data/project_tools_registry.json` 和 `main.py` 中硬編碼了其端口 (8000)。這衝突了多智體專案的「多端口輪用系統」，導致服務無法正常啟動。

*解決方案:* 服務需要能夠**動態地獲取或被分配一個端口**，並與多智體專案的端口管理機制整合。

*下一步:* 我們需要了解多智體專案的端口輪用系統是如何運作的，以及如何讓我們的服務獲取一個可用的端口並正確地註冊到該系統中。

## 📁 目錄結構 (V2)

```
MCP_Toolbox/
├── 🚀 launch_portable_mcp_suite.py    # (已實現) 主啟動器
│
├── data/
│   └── project_tools_registry.json    # 核心工具註冊表
│
├── services/
│   └── tool_search_api/               # (新) 關鍵字搜尋 API 服務
│       ├── main.py
│       ├── search_logic.py
│       └── requirements.txt
│
├── tools/
│   └── ... (其他工具腳本)
│
└── docs/
    └── ... (說明文件)
```

## 🤝 貢獻指南

要向工具箱添加一個新的工具或服務，請遵循以下步驟：

1.  將您的工具程式碼放置在合適的目錄（例如 `tools/` 或 `services/`）。
2.  在 `data/project_tools_registry.json` 中為您的工具新增一個條目，確保填寫所有必要欄位，特別是 `path`, `runtime`, `install_command` 和 `start_command`。
3.  使用主啟動器 `launch_portable_mcp_suite.py` 來測試您的新服務是否能被成功列出和啟動。

## 📄 授權

MIT License - 詳見 LICENSE 檔案

---

**🎉 享受一個更整潔、更強大的 MCP 工具體驗！**

*版本: 2.0.0 | 更新日期: 2025-08-14 | 維護者: MCP 工具箱團隊*