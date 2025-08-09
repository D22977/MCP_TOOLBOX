#!/usr/bin/env python3
"""
恢復重要工具腳本
根據PROJECT_TOOLS_INVENTORY.md恢復被誤分類的核心工具
"""

import os
import shutil
from pathlib import Path

class ImportantToolsRestorer:
    def __init__(self):
        self.base_path = Path(__file__).parent
        self.restored_files = []
        self.errors = []
        
    def log_action(self, action, source, target, reason=""):
        """記錄操作"""
        print(f"🔄 {action}: {source} → {target}")
        if reason:
            print(f"   理由: {reason}")
            
    def safe_move_file(self, source, target, reason=""):
        """安全移動檔案"""
        try:
            source_path = self.base_path / source
            target_path = self.base_path / target
            
            if not source_path.exists():
                print(f"⚠️ 檔案不存在: {source}")
                return False
                
            # 確保目標目錄存在
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 移動檔案
            shutil.move(str(source_path), str(target_path))
            
            self.restored_files.append(f"{source} → {target}")
            self.log_action("恢復", source, target, reason)
            return True
            
        except Exception as e:
            self.errors.append(f"無法移動 {source}: {e}")
            print(f"❌ 錯誤: 無法移動 {source}: {e}")
            return False

    def restore_core_tools(self):
        """恢復核心工具到根目錄"""
        print("\n🔧 恢復核心工具到根目錄...")
        
        # 根據PROJECT_TOOLS_INVENTORY.md，這些是核心工具，應該在根目錄方便使用
        core_tools = [
            # 記憶管理 - 這是核心功能，新AI接手的第一步
            ("tools/memory/load_memory.py", "load_memory.py", "AI交接記憶載入器 - 核心工具"),
            
            # 資料庫檢查 - 常用調試工具
            ("tools/checks/check_db_content.py", "check_db_content.py", "資料庫內容檢查 - 常用工具"),
            
            # 轉換管道 - 核心功能
            ("tools/utilities/execute_conversion_pipeline.py", "execute_conversion_pipeline.py", "完整轉換管道執行器 - 核心功能"),
            
            # Context7 CLI - MCP服務介面
            ("tools/utilities/context7_cli.py", "context7_cli.py", "Context7 MCP服務CLI - 核心工具"),
            
            # 資料庫適配器 - 核心組件
            ("tools/data/database_adapter.py", "database_adapter.py", "資料庫適配器 - 核心組件"),
        ]
        
        for source, target, reason in core_tools:
            self.safe_move_file(source, target, reason)

    def restore_important_checks(self):
        """恢復重要的檢查工具到根目錄"""
        print("\n🔍 恢復重要檢查工具...")
        
        # 這些檢查工具經常使用，應該在根目錄
        important_checks = [
            ("tools/checks/check_data_completeness.py", "check_data_completeness.py", "資料完整性檢查 - 常用"),
            ("tools/checks/check_database_tables.py", "check_database_tables.py", "資料庫表格檢查 - 常用"),
            ("tools/checks/check_available_dates.py", "check_available_dates.py", "可用日期檢查 - 常用"),
        ]
        
        for source, target, reason in important_checks:
            self.safe_move_file(source, target, reason)

    def restore_memory_tools(self):
        """恢復記憶管理工具到根目錄"""
        print("\n🧠 恢復記憶管理工具...")
        
        # 記憶管理是核心功能，應該在根目錄
        memory_tools = [
            ("tools/memory/update_mcp_integration_memory.py", "update_mcp_integration_memory.py", "MCP記憶更新 - 核心功能"),
            ("tools/memory/update_progress_memory.py", "update_progress_memory.py", "進度記憶更新 - 核心功能"),
        ]
        
        for source, target, reason in memory_tools:
            self.safe_move_file(source, target, reason)

    def restore_data_tools(self):
        """恢復重要資料工具到根目錄"""
        print("\n📊 恢復重要資料工具...")
        
        # 這些資料工具是核心功能
        data_tools = [
            ("tools/data/verify_complete_data.py", "verify_complete_data.py", "資料完整性驗證 - 核心功能"),
            ("tools/data/populate_file_metadata.py", "populate_file_metadata.py", "檔案元資料填充 - 核心功能"),
        ]
        
        for source, target, reason in data_tools:
            self.safe_move_file(source, target, reason)

    def restore_test_files(self):
        """恢復重要測試檔案到根目錄"""
        print("\n🧪 恢復重要測試檔案...")
        
        # 這些測試檔案經常使用
        test_files = [
            ("tests/test_complete_excel_parser.py", "test_complete_excel_parser.py", "Excel解析器測試 - 常用"),
            ("tests/test_mcp_database_manager.py", "test_mcp_database_manager.py", "MCP資料庫管理器測試 - 常用"),
        ]
        
        for source, target, reason in test_files:
            self.safe_move_file(source, target, reason)

    def keep_organized_tools(self):
        """保留已分類的工具"""
        print("\n✅ 保留已分類的工具...")
        
        # 這些工具分類是合理的，保持在tools目錄下
        organized_categories = [
            "tools/mcp/ - MCP相關工具 (8個)",
            "tools/checks/ - 檢查腳本 (剩餘的調試工具)",
            "tools/utilities/ - 通用工具 (剩餘的工具)",
            "tools/data/ - 資料處理工具 (剩餘的資料工具)",
            "tools/memory/ - 記憶管理工具 (剩餘的記憶工具)",
        ]
        
        for category in organized_categories:
            print(f"  📁 {category}")

    def generate_restore_report(self):
        """生成恢復報告"""
        print("\n📋 生成恢復報告...")
        
        report_content = f"""# 🔄 重要工具恢復報告

**恢復日期**: 2025-08-09  
**恢復原因**: 根據PROJECT_TOOLS_INVENTORY.md恢復被誤分類的核心工具

## 📊 恢復統計

- **恢復檔案數量**: {len(self.restored_files)}
- **錯誤數量**: {len(self.errors)}

## 🔧 恢復原則

根據 `PROJECT_TOOLS_INVENTORY.md` 中標記為 ⭐ 的核心工具和常用工具，恢復到根目錄以便使用：

### **恢復到根目錄的工具類型**
1. **核心功能工具** - 系統的核心組件
2. **常用調試工具** - 經常使用的檢查和測試工具  
3. **記憶管理工具** - AI交接和記憶更新工具
4. **重要測試工具** - 核心組件的測試檔案

### **保留在tools/目錄的工具**
- **tools/mcp/** - MCP配置和分析工具
- **tools/checks/** - 特定的檢查腳本
- **tools/utilities/** - 通用工具腳本
- **tools/data/** - 特定的資料處理工具
- **tools/memory/** - 特定的記憶管理工具

## 📋 檔案恢復記錄

"""
        
        for restore_record in self.restored_files:
            report_content += f"- {restore_record}\n"
                
        if self.errors:
            report_content += "\n## ❌ 恢復錯誤\n"
            for error in self.errors:
                report_content += f"- {error}\n"
                
        report_content += f"""
## 🎯 恢復後的目錄結構

### **根目錄 (核心工具)**
- 核心功能工具和常用工具
- AI交接和記憶管理工具
- 重要的測試和檢查工具

### **tools/ 目錄 (分類工具)**
- 按功能分類的專用工具
- 不常用的調試腳本
- MCP配置和分析工具

## ✅ 平衡結果

現在的結構平衡了：
- **可用性** - 核心工具在根目錄，容易找到和使用
- **組織性** - 專用工具分類在tools目錄下
- **實用性** - 根據使用頻率和重要性分配位置

---
**恢復完成**: {len(self.restored_files)} 個核心工具已恢復到根目錄
"""
        
        report_path = self.base_path / "TOOLS_RESTORE_REPORT.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
            
        print(f"📋 恢復報告已生成: {report_path}")

    def run_restore(self):
        """執行完整恢復流程"""
        print("🔄 開始恢復重要工具...")
        print("=" * 50)
        
        # 恢復各類重要工具
        self.restore_core_tools()
        self.restore_important_checks()
        self.restore_memory_tools()
        self.restore_data_tools()
        self.restore_test_files()
        
        # 顯示保留的分類
        self.keep_organized_tools()
        
        # 生成報告
        self.generate_restore_report()
        
        print("\n" + "=" * 50)
        print("✅ 重要工具恢復完成!")
        print(f"🔄 總計恢復: {len(self.restored_files)} 個核心工具到根目錄")
        print("📁 其他工具保持在tools/目錄下的分類結構")
        
        if self.errors:
            print(f"⚠️ 發生 {len(self.errors)} 個錯誤，請檢查恢復報告")

if __name__ == "__main__":
    restorer = ImportantToolsRestorer()
    restorer.run_restore()