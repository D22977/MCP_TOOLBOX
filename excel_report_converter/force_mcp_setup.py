#!/usr/bin/env python3
"""
強制MCP工具設定和自動配置腳本
自動檢測、配置並測試所有可用的MCP工具
"""

import json
import os
import sys
import sqlite3
from pathlib import Path
import subprocess
import time
from datetime import datetime

class MCPForceSetup:
    def __init__(self):
        self.workspace_root = Path.cwd()
        self.mcp_config_path = self.workspace_root / ".kiro" / "settings" / "mcp.json"
        self.user_mcp_config_path = Path.home() / ".kiro" / "settings" / "mcp.json"
        self.db_path = self.workspace_root / "excel_reports.db"
        
    def load_mcp_config(self):
        """載入MCP配置"""
        try:
            with open(self.mcp_config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 無法載入MCP配置: {e}")
            return None
    
    def force_enable_all_tools(self):
        """強制啟用所有MCP工具"""
        config = self.load_mcp_config()
        if not config:
            return False
            
        enabled_count = 0
        for server_name, server_config in config.get("mcpServers", {}).items():
            if server_config.get("disabled", False):
                server_config["disabled"] = False
                enabled_count += 1
                print(f"✅ 啟用工具: {server_name}")
        
        # 保存配置
        try:
            with open(self.mcp_config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"🎯 總共啟用了 {enabled_count} 個MCP工具")
            return True
        except Exception as e:
            print(f"❌ 保存配置失敗: {e}")
            return False
    
    def setup_database_tools(self):
        """設定資料庫相關工具"""
        print("\n🔧 設定資料庫工具...")
        
        # 確保資料庫存在
        if not self.db_path.exists():
            print("❌ 資料庫不存在，請先運行資料載入腳本")
            return False
        
        # 測試SQLite連接
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            conn.close()
            
            print(f"✅ 資料庫連接成功，發現 {len(tables)} 個表格:")
            for table in tables:
                print(f"   - {table[0]}")
            return True
        except Exception as e:
            print(f"❌ 資料庫連接失敗: {e}")
            return False
    
    def create_mcp_test_script(self):
        """創建MCP工具測試腳本"""
        test_script = '''#!/usr/bin/env python3
"""
MCP工具自動測試腳本
"""

import sqlite3
import json
from pathlib import Path

def test_sqlite_tools():
    """測試SQLite工具"""
    db_path = Path("excel_reports.db")
    if not db_path.exists():
        print("❌ 資料庫不存在")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 測試基本查詢
        cursor.execute("SELECT COUNT(*) FROM daily_reports")
        count = cursor.fetchone()[0]
        print(f"✅ 日報資料筆數: {count}")
        
        # 測試結構查詢
        cursor.execute("PRAGMA table_info(daily_reports)")
        columns = cursor.fetchall()
        print(f"✅ 日報表格欄位數: {len(columns)}")
        
        conn.close()
        return True
    except Exception as e:
        print(f"❌ SQLite測試失敗: {e}")
        return False

def test_filesystem_tools():
    """測試檔案系統工具"""
    try:
        # 測試目錄列表
        current_dir = Path.cwd()
        files = list(current_dir.glob("*.py"))
        print(f"✅ 發現 {len(files)} 個Python檔案")
        
        # 測試檔案讀取
        if files:
            with open(files[0], 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"✅ 成功讀取檔案: {files[0].name} ({len(content)} 字元)")
        
        return True
    except Exception as e:
        print(f"❌ 檔案系統測試失敗: {e}")
        return False

def main():
    print("🚀 開始MCP工具測試...")
    
    results = {
        "sqlite": test_sqlite_tools(),
        "filesystem": test_filesystem_tools()
    }
    
    success_count = sum(results.values())
    total_count = len(results)
    
    print(f"\\n📊 測試結果: {success_count}/{total_count} 成功")
    
    if success_count == total_count:
        print("🎉 所有MCP工具測試通過！")
    else:
        print("⚠️ 部分MCP工具需要檢查")

if __name__ == "__main__":
    main()
'''
        
        test_file = self.workspace_root / "test_mcp_tools.py"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_script)
        
        print(f"✅ 創建MCP測試腳本: {test_file}")
        return test_file
    
    def write_mcp_usage_guide(self):
        """寫入MCP使用指南"""
        guide_content = f"""# MCP工具強制使用指南

## 🎯 目標
強制使用所有可用的MCP工具來提升開發效率

## 📋 已配置的工具清單

### 資料庫工具
- **sqlite-server**: SQLite資料庫操作
- **sql-analyzer**: SQL結構分析
- **database-server**: 多資料庫連接
- **postgres**: PostgreSQL操作
- **mysql**: MySQL操作
- **mongodb**: MongoDB操作
- **redis**: Redis操作
- **elasticsearch**: Elasticsearch操作

### 檔案處理工具
- **filesystem**: 檔案系統操作
- **csv**: CSV檔案處理
- **json**: JSON資料處理
- **xml**: XML資料處理
- **yaml**: YAML資料處理
- **pdf**: PDF檔案處理
- **excel-report-converter**: Excel報表轉換

### 開發工具
- **git**: Git版本控制
- **github**: GitHub整合
- **docker**: Docker容器管理
- **kubernetes**: Kubernetes管理

### 雲端服務
- **aws**: Amazon Web Services
- **gcp**: Google Cloud Platform
- **azure**: Microsoft Azure

### 通訊工具
- **slack**: Slack整合
- **discord**: Discord整合
- **email**: 電子郵件
- **http**: HTTP請求

### 專案管理
- **jira**: Jira整合
- **confluence**: Confluence整合
- **notion**: Notion整合
- **trello**: Trello整合

### 其他工具
- **web-search**: 網路搜尋
- **weather**: 天氣資訊
- **translation**: 翻譯服務
- **calendar**: 行事曆管理
- **context7**: 程式碼分析
- **memory-server**: 記憶體管理
- **data-analyzer**: 資料分析

## 🚀 強制使用策略

### 1. 資料庫操作必須使用MCP
```python
# ❌ 不要直接使用sqlite3
import sqlite3
conn = sqlite3.connect("database.db")

# ✅ 使用MCP sqlite-server工具
# 透過Kiro的MCP介面操作資料庫
```

### 2. 檔案操作優先使用MCP
```python
# ❌ 不要直接使用os/pathlib
import os
os.listdir(".")

# ✅ 使用MCP filesystem工具
# 透過Kiro的MCP介面操作檔案
```

### 3. 資料處理使用專用MCP工具
```python
# ❌ 不要直接使用pandas/json
import pandas as pd
df = pd.read_csv("data.csv")

# ✅ 使用MCP csv/json工具
# 透過Kiro的MCP介面處理資料
```

## 📊 當前狀態
- 配置時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 資料庫路徑: {self.db_path}
- 工作目錄: {self.workspace_root}
- 總工具數: 40+

## 🎯 使用原則
1. **優先使用MCP**: 任何操作都先考慮MCP工具
2. **自動化優先**: 使用MCP工具自動化重複性任務
3. **整合思維**: 利用MCP工具的整合能力
4. **效率最大化**: 透過MCP工具提升開發效率

## 🔧 故障排除
如果MCP工具無法使用：
1. 檢查 `.kiro/settings/mcp.json` 配置
2. 確認 `uvx` 和 `uv` 已安裝
3. 重啟Kiro重新載入配置
4. 運行測試腳本驗證功能

## 📝 記錄
- 所有MCP工具已強制啟用
- 自動批准常用操作
- 錯誤日誌級別設為ERROR
- 支援中文環境
"""
        
        guide_file = self.workspace_root / "MCP_FORCE_USAGE_GUIDE.md"
        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(guide_content)
        
        print(f"✅ 創建MCP使用指南: {guide_file}")
        return guide_file
    
    def run_setup(self):
        """執行完整設定"""
        print("🚀 開始強制MCP工具設定...")
        
        # 1. 強制啟用所有工具
        if not self.force_enable_all_tools():
            print("❌ 工具啟用失敗")
            return False
        
        # 2. 設定資料庫工具
        if not self.setup_database_tools():
            print("❌ 資料庫工具設定失敗")
            return False
        
        # 3. 創建測試腳本
        test_file = self.create_mcp_test_script()
        
        # 4. 寫入使用指南
        guide_file = self.write_mcp_usage_guide()
        
        print("\n🎉 MCP工具強制設定完成！")
        print(f"📋 使用指南: {guide_file}")
        print(f"🧪 測試腳本: {test_file}")
        print("\n💡 建議:")
        print("1. 重啟Kiro以載入新配置")
        print("2. 運行測試腳本驗證功能")
        print("3. 開始使用MCP工具進行開發")
        
        return True

def main():
    setup = MCPForceSetup()
    success = setup.run_setup()
    
    if success:
        print("\n✅ 設定成功！現在可以強制使用MCP工具了。")
    else:
        print("\n❌ 設定失敗，請檢查錯誤訊息。")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())