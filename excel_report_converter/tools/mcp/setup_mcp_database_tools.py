#!/usr/bin/env python3
"""
設置MCP資料庫工具
整合專業的MCP資料庫分析和管理工具
"""

import json
import os
from pathlib import Path

class MCPDatabaseToolsSetup:
    """MCP資料庫工具設置"""
    
    def __init__(self):
        self.mcp_config_path = Path(".kiro/settings/mcp.json")
        self.workspace_config_path = Path("excel_report_converter/.kiro/settings/mcp.json")
        
    def setup_database_mcp_tools(self):
        """設置資料庫相關的MCP工具"""
        
        print("🔧 設置MCP資料庫工具")
        print("=" * 50)
        
        # 定義要安裝的MCP資料庫工具
        database_tools = {
            "sqlite-server": {
                "command": "uvx",
                "args": ["@modelcontextprotocol/server-sqlite"],
                "env": {
                    "FASTMCP_LOG_LEVEL": "ERROR"
                },
                "disabled": False,
                "autoApprove": ["query", "execute", "analyze"],
                "description": "SQLite資料庫操作工具"
            },
            "sql-analyzer": {
                "command": "uvx", 
                "args": ["j4c0bs/mcp-server-sql-analyzer"],
                "env": {
                    "FASTMCP_LOG_LEVEL": "ERROR"
                },
                "disabled": False,
                "autoApprove": ["analyze_schema", "suggest_improvements"],
                "description": "SQL結構分析工具"
            },
            "database-server": {
                "command": "uvx",
                "args": ["executeautomation/mcp-database-server"],
                "env": {
                    "FASTMCP_LOG_LEVEL": "ERROR"
                },
                "disabled": False,
                "autoApprove": ["connect", "query", "schema"],
                "description": "多資料庫連接工具 (SQLite, SQL Server, PostgreSQL)"
            },
            "memory-server": {
                "command": "uvx",
                "args": ["@modelcontextprotocol/server-memory"],
                "env": {
                    "FASTMCP_LOG_LEVEL": "ERROR"
                },
                "disabled": False,
                "autoApprove": ["store", "retrieve", "search"],
                "description": "記憶體管理工具"
            },
            "data-analyzer": {
                "command": "uvx",
                "args": ["zcaceres/mcp-server-data"],
                "env": {
                    "FASTMCP_LOG_LEVEL": "ERROR"
                },
                "disabled": False,
                "autoApprove": ["analyze", "transform", "validate"],
                "description": "資料分析工具"
            }
        }
        
        # 創建或更新MCP配置
        self._create_mcp_config(database_tools)
        
        # 生成使用指南
        self._generate_usage_guide(database_tools)
        
        print("✅ MCP資料庫工具設置完成")
        print("📋 請重啟Kiro以載入新的MCP工具")
    
    def _create_mcp_config(self, tools):
        """創建或更新MCP配置檔案"""
        
        # 確保目錄存在
        self.mcp_config_path.parent.mkdir(parents=True, exist_ok=True)
        self.workspace_config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 讀取現有配置（如果存在）
        existing_config = {}
        if self.mcp_config_path.exists():
            try:
                with open(self.mcp_config_path, 'r', encoding='utf-8') as f:
                    existing_config = json.load(f)
            except:
                existing_config = {}
        
        # 合併配置
        if "mcpServers" not in existing_config:
            existing_config["mcpServers"] = {}
        
        existing_config["mcpServers"].update(tools)
        
        # 寫入配置檔案
        with open(self.mcp_config_path, 'w', encoding='utf-8') as f:
            json.dump(existing_config, f, indent=2, ensure_ascii=False)
        
        # 同時創建工作區配置
        with open(self.workspace_config_path, 'w', encoding='utf-8') as f:
            json.dump(existing_config, f, indent=2, ensure_ascii=False)
        
        print(f"✅ MCP配置已更新: {self.mcp_config_path}")
        print(f"✅ 工作區配置已創建: {self.workspace_config_path}")
    
    def _generate_usage_guide(self, tools):
        """生成MCP資料庫工具使用指南"""
        
        guide_content = """# MCP資料庫工具使用指南

## 🔧 已安裝的MCP工具

"""
        
        for tool_name, config in tools.items():
            guide_content += f"""### {tool_name}
- **描述**: {config['description']}
- **命令**: {' '.join(config['args'])}
- **自動批准**: {', '.join(config['autoApprove'])}

"""
        
        guide_content += """## 📋 使用方法

### 1. SQLite資料庫分析
```
使用 sqlite-server 工具:
- 查詢資料庫結構
- 執行SQL語句
- 分析資料品質
```

### 2. SQL結構分析
```
使用 sql-analyzer 工具:
- 分析資料庫架構
- 提供改進建議
- 檢測設計問題
```

### 3. 多資料庫管理
```
使用 database-server 工具:
- 連接不同類型的資料庫
- 統一的查詢介面
- 跨資料庫操作
```

### 4. 資料分析
```
使用 data-analyzer 工具:
- 資料品質分析
- 資料轉換
- 資料驗證
```

## 🎯 針對當前問題的使用建議

### 問題1: 資料庫結構設計不當
```
1. 使用 sql-analyzer 分析當前結構問題
2. 使用 sqlite-server 查詢資料分布
3. 根據分析結果重新設計結構
```

### 問題2: 營造vs監造資料混淆
```
1. 使用 data-analyzer 分析資料類型
2. 設計分離的資料表結構
3. 使用 database-server 執行資料遷移
```

### 問題3: 儲存格位置對應錯誤
```
1. 使用 sqlite-server 查詢位置對應關係
2. 分析B5→I7等位置問題
3. 建立正確的對應表
```

## 🚀 立即行動步驟

1. **重啟Kiro** - 載入新的MCP工具
2. **測試連接** - 確認工具可用性
3. **分析當前資料庫** - 使用sql-analyzer
4. **重新設計結構** - 基於分析結果
5. **實施改進** - 使用database-server執行

---
*配置檔案位置: .kiro/settings/mcp.json*
"""
        
        guide_path = Path("excel_report_converter/MCP_DATABASE_TOOLS_GUIDE.md")
        with open(guide_path, 'w', encoding='utf-8') as f:
            f.write(guide_content)
        
        print(f"✅ 使用指南已生成: {guide_path}")

def main():
    """主程式"""
    
    setup = MCPDatabaseToolsSetup()
    setup.setup_database_mcp_tools()
    
    print("\n🎯 下一步行動:")
    print("1. 重啟Kiro IDE以載入新的MCP工具")
    print("2. 在命令面板中搜索'MCP'確認工具已載入")
    print("3. 使用sql-analyzer分析當前資料庫結構問題")
    print("4. 根據分析結果重新設計資料庫結構")

if __name__ == '__main__':
    main()