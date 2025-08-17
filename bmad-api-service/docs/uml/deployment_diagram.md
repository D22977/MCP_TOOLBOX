# BMAD API Service 部署圖

```mermaid
graph TD
    subgraph "開發者機器"
        A[Node.js 開發環境] --> B[BMAD API Service]
        A --> C[BMAD MCP Plugin]
        A --> D[MCP Toolbox (Python 環境)]
        B --> E[(BMAD 專案目錄)]
        D --> F[(MCP 工具箱目錄)]
        C --> B
    end
    
    subgraph "外部服務"
        G[Google Gemini API]
    end
    
    D --> G
    
    note right of A
        需要安裝 Node.js, npm, Python 3.x
    end note
    
    note right of B
        運行於 http://localhost:3000
        依賴於 BMAD Method CLI
    end note
    
    note right of C
        命令行工具
        用於啟動、停止和測試 BMAD API 服務
    end note
    
    note right of D
        提供 LLM 整合
        需要 GOOGLE_API_KEY
    end note
    
    note right of E
        由 BMAD API 服務管理
        包含 BMAD Agents
    end note
```