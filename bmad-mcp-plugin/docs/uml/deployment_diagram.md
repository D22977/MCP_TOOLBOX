# BMAD MCP Plugin 部署圖

```mermaid
graph TD
    subgraph "開發者機器"
        A[Node.js 開發環境] --> B[BMAD MCP Plugin]
        A --> C[BMAD API Service]
        B --> C
        C --> D[(BMAD 專案目錄)]
        C --> E[(日誌文件)]
        B --> E
    end
    
    note right of A
        需要安裝 Node.js, npm
    end note
    
    note right of B
        命令行工具
        用於管理 BMAD API Service
    end note
    
    note right of C
        運行於 http://localhost:3000
        依賴於 BMAD Method CLI
    end note
    
    note right of D
        由 BMAD API 服務管理
        包含 BMAD Agents
    end note
    
    note right of E
        由 BMAD API Service 和 BMAD MCP Plugin 共同寫入
    end note
```