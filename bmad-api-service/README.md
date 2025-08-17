# BMAD API Service

此專案提供一個圍繞 [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) 框架的 RESTful API 封裝。它允許外部系統以程式化的方式與 BMAD 基於 Agent 的工作流程和程式碼庫管理功能進行互動。

## 特性

- 透過 API 呼叫派遣 BMAD Agents。
- 透過 API 使用 BMAD 的工具扁平化程式碼庫。
- **(規劃中)** 與 MCP Toolbox 的 LLM 功能整合 (例如，使用 Gemini 金鑰)。

## 先決條件

- Node.js (v20 或更新版本)
- npm
- 單獨安裝的 `bmad-method` CLI 工具 (透過 `npx` 安裝)。

## 安裝

```bash
cd bmad-api-service
npm install
```

## 設定

1.  確保 `bmad-method` CLI 在您的環境中可用。
2.  **(未來)** 設定 MCP Toolbox 服務或 LLM 端點的連線詳細資訊。

## 執行服務

```bash
# 開發模式，具備自動重啟功能 (需要 nodemon)
npm run dev

# 正式模式
npm start
```

服務預設將在 `http://localhost:3000` 啟動。

## API 端點

- `GET /status`: 檢查 API 服務是否正在執行。
- `POST /codebase/flatten`: 將程式碼庫目錄扁平化為 XML 檔案。
  - **Body**: `{ "inputDir": "/path/to/input", "outputFile": "/path/to/output.xml" }`
- `POST /agents/dispatch`: **(佔位符)** 派遣 BMAD Agent 執行任務。
  - **Body**: `{ "agentName": "AgentName", "task": "Description of the task" }`

## 專案結構

```
bmad-api-service/
├── server.js         # 主應用程式進入點
├── package.json      # 專案相依性與腳本
├── README.md         # 此檔案
├── bmad-project/     # (自動產生) 用於示範的基本 BMAD 專案結構
│   ├── bmad.config.js  # 基本 BMAD 設定
│   └── .bmad-core/     # (自動產生) 核心 BMAD 檔案與 Agent 佔位符
└── docs/             # 專案文件
    └── architecture.md # (規劃中) 架構圖與說明
```

## 與 MCP Toolbox 的整合計畫

目標是讓 BMAD Agents 能夠利用由 MCP Toolbox 管理的 LLM 功能。此整合涉及：

1.  **識別 MCP LLM 介面**: 確定 MCP Toolbox 如何公開其 LLM 功能 (例如, `MCP_LLM` 類別, 特定的 API 服務如 `tool_search_api`)。
2.  **連接 BMAD 與 MCP**: 修改 BMAD Agent 的實作或 API 服務，使其能與選定的 MCP LLM 介面互動。
3.  **設定**: 允許在 BMAD API 服務的環境中設定 API 金鑰 (例如, `GOOGLE_API_KEY`)。

## 智慧 Agent 行為與角色管理 (Planned)

為了提升 BMAD API Service 的智慧與互動性，未來將實作以下功能：

1.  **主動使用模板**：當啟動一個新任務或專案時，BMAD 會主動向使用者（人類）詢問是否希望使用特定的角色模板 (Role Template) 來初始化 Agent 配置。
2.  **角色建議**：根據任務描述或上下文，BMAD 將分析並向使用者建議最適合的角色組合。
3.  **互動式角色切換**：在流程執行中，如果發現當前 Agent 角色不適合或需要其他專業知識，BMAD 會主動詢問使用者是否同意切換角色，並能提出具體的角色切換建議。
4.  **記憶與學習**：這些與使用者的互動和選擇將被記錄下來，用於優化未來的角色建議和模板選擇。

## 開發原則

此專案的開發將遵循以下原則，以確保品質和效率：

1.  **撰寫詳細註解**：所有程式碼都應包含清晰、詳細的註解，解釋其目的、邏輯和潛在的陷阱，便於後續維護和他人理解。
2.  **使用繁體中文**：所有程式碼內的註解、變數名稱（若語意相關）及文件皆使用繁體中文，以保持專案的一致性。
3.  **使用 MCP 工具協助開發**：積極整合和利用 MCP Toolbox 提供的工具和功能，特別是其記憶體管理和 LLM 整合能力，以提升開發效率和系統智慧。
4.  **多與開發者交流**：在開發過程中，主動與其他開發者溝通協作，分享進度、討論問題，並積極尋求回饋，以確保專案符合需求且易於維護。
5.  **使用 Python 開發遵守 FP8 規範**：所有未來新增或整合的 Python 程式碼（例如，用於與 MCP Toolbox 互動的腳本）將遵循 FP8 (Future Python 8) 規範，確保程式碼的現代性、可讀性和可維護性。

此整合目前仍在進行中。