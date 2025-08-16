
# MCP 工具箱使用指南 (AI 必讀)

## 🚨 重要提醒
- **強制模式已啟用**: 所有操作必須使用 MCP 工具
- **違規操作將被阻止**: 不使用 MCP 工具的操作會被自動攔截
- **合規檢查**: 系統會自動檢查你的操作合規性

## 📋 強制使用的工具

以下工具是**強制使用**的，任何相關操作都必須通過這些工具：

- **sqlite**: SQLite MCP 工具 - 資料庫操作和查詢工具
- **filesystem**: 檔案系統 MCP 工具 - 檔案和目錄操作工具
- **csv**: CSV MCP 工具 - CSV 檔案處理工具
- **json**: JSON MCP 工具 - JSON 資料處理工具
- **git**: Git MCP 工具 - 執行 Git 命令的工具
- **excel_parser**: Excel 解析器 - 增強版 Excel 檔案解析工具
- **construction_converter**: 營造報表轉換器 - 專門處理營造報表的轉換工具
- **database_manager**: 資料庫管理器 - 完整的資料庫管理和操作工具
- **adaptive_inserter**: 自適應表格插入器 - 智能表格格式調整和插入工具 (昨天AI創建)
- **output_processor**: 輸出處理器 - 完整的輸出處理和格式化工具 (昨天AI創建)
- **ollama_mcp**: Ollama MCP 工具 - 與本地 Ollama 實例進行交互的 MCP 伺服器
- **integrated_excel_system**: 整合 Excel 系統 - 6 階段 Excel 處理管道
- **memory_system**: MCP 記憶管理系統 - 整合 Mem0 OpenMemory 的智能記憶功能
- **file_lifecycle_manager**: MCP 檔案生命週期管理器 - 智能檔案組織和專案結構管理
- **crewai_system**: MCP CrewAI 系統 - 管理和執行 CrewAI 工作流程的系統


## 🔧 如何使用工具箱

```python
# 1. 載入工具箱管理器
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

# 2. 初始化管理器
toolbox = MCPToolboxManager()

# 3. 獲取工具實例
excel_parser = toolbox.load_tool_instance('excel_parser')
database_manager = toolbox.load_tool_instance('database_manager')

# 4. 使用工具
result = excel_parser.parse_excel_file_comprehensive('file.xlsx')
database_manager.save_analysis_result(result)
```

## ⚠️ 違規示例 (禁止)

```python
# ❌ 直接使用 pandas (違規)
import pandas as pd
df = pd.read_excel('file.xlsx')

# ❌ 直接使用 sqlite3 (違規)
import sqlite3
conn = sqlite3.connect('db.sqlite')
```

## ✅ 正確示例 (合規)

```python
# ✅ 使用 MCP 工具 (合規)
toolbox = MCPToolboxManager()
excel_tool = toolbox.load_tool_instance('excel_parser')
db_tool = toolbox.load_tool_instance('database_manager')

result = excel_tool.parse_excel_file_comprehensive('file.xlsx')
db_tool.save_analysis_result(result)
```

## 📊 合規檢查

系統會自動檢查你的操作合規性：
- 合規分數 >= 90%: 優秀
- 合規分數 >= 70%: 良好
- 合規分數 < 70%: 需要改進

## 🆘 獲取幫助

```python
# 列出所有可用工具
tools = toolbox.list_available_tools()

# 列出強制工具
mandatory = toolbox.list_available_tools(mandatory_only=True)

# 生成使用報告
report = toolbox.generate_usage_report()
```

記住：**使用 MCP 工具不是選擇，而是要求！**
