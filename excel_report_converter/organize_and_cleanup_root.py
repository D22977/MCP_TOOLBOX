#!/usr/bin/env python3
"""
根目錄整理和清理腳本
目標：將根目錄下的檔案分類整理，移除過時檔案
"""

import os
import shutil
from pathlib import Path

class RootDirectoryOrganizer:
    def __init__(self):
        self.base_path = Path(__file__).parent
        self.moved_files = []
        self.deleted_files = []
        self.errors = []
        
    def log_action(self, action, source, target=None, reason=""):
        """記錄操作"""
        if target:
            print(f"📁 {action}: {source} → {target}")
        else:
            print(f"🗑️ {action}: {source}")
        if reason:
            print(f"   理由: {reason}")
            
    def safe_move_file(self, source, target_dir, reason=""):
        """安全移動檔案"""
        try:
            source_path = self.base_path / source
            target_path = self.base_path / target_dir
            
            if not source_path.exists():
                return False
                
            # 確保目標目錄存在
            target_path.mkdir(parents=True, exist_ok=True)
            
            # 移動檔案
            final_target = target_path / source_path.name
            shutil.move(str(source_path), str(final_target))
            
            self.moved_files.append(f"{source} → {target_dir}")
            self.log_action("移動", source, target_dir, reason)
            return True
            
        except Exception as e:
            self.errors.append(f"無法移動 {source}: {e}")
            print(f"❌ 錯誤: 無法移動 {source}: {e}")
            return False
            
    def safe_delete_file(self, file_path, reason=""):
        """安全刪除檔案"""
        try:
            full_path = self.base_path / file_path
            if full_path.exists():
                os.remove(full_path)
                self.deleted_files.append(str(file_path))
                self.log_action("刪除", file_path, reason=reason)
                return True
        except Exception as e:
            self.errors.append(f"無法刪除 {file_path}: {e}")
            print(f"❌ 錯誤: 無法刪除 {file_path}: {e}")
        return False

    def organize_check_scripts(self):
        """整理檢查腳本"""
        print("\n🔍 整理檢查腳本...")
        
        check_scripts = [
            "check_2023_11_23_week.py",
            "check_a1_content.py", 
            "check_actual_output.py",
            "check_all_sheets_variations.py",
            "check_available_dates.py",
            "check_daily_report_sheets.py",
            "check_data_completeness.py",
            "check_database_tables.py",
            "check_date_range.py",
            "check_db_content.py",
            "check_format_details.py",
            "check_full_daily_report.py",
            "check_recent_updates.py",
            "check_template_issues.py",
            "check_weekly_monthly_data.py"
        ]
        
        for script in check_scripts:
            self.safe_move_file(script, "tools/checks", "檢查和調試腳本")

    def organize_test_scripts(self):
        """整理測試腳本"""
        print("\n🧪 整理測試腳本...")
        
        test_scripts = [
            "test_complete_excel_parser.py",
            "test_enhanced_parser_complete.py", 
            "test_mcp_database_manager.py",
            "create_test_file.py"
        ]
        
        for script in test_scripts:
            self.safe_move_file(script, "tests", "測試腳本")

    def organize_mcp_scripts(self):
        """整理MCP相關腳本"""
        print("\n🔧 整理MCP腳本...")
        
        mcp_scripts = [
            "mcp_auto_config.py",
            "mcp_database_analysis.py",
            "mcp_demo_usage.py",
            "mcp_reminder.py", 
            "mcp_usage_analysis.py",
            "setup_mcp_database_tools.py",
            "force_mcp_setup.py",
            "final_mcp_optimization.py"
        ]
        
        for script in mcp_scripts:
            self.safe_move_file(script, "tools/mcp", "MCP相關工具")

    def organize_memory_scripts(self):
        """整理記憶管理腳本"""
        print("\n🧠 整理記憶管理腳本...")
        
        memory_scripts = [
            "load_memory.py",
            "update_mcp_integration_memory.py",
            "update_memory_with_validation_system.py", 
            "update_progress_memory.py"
        ]
        
        for script in memory_scripts:
            self.safe_move_file(script, "tools/memory", "記憶管理工具")

    def organize_data_scripts(self):
        """整理資料處理腳本"""
        print("\n📊 整理資料處理腳本...")
        
        data_scripts = [
            "populate_file_metadata.py",
            "validate_duplicate_records.py",
            "verify_complete_data.py",
            "urgent_data_loading.py",
            "update_supervision_types.py",
            "database_adapter.py"
        ]
        
        for script in data_scripts:
            self.safe_move_file(script, "tools/data", "資料處理工具")

    def organize_utility_scripts(self):
        """整理工具腳本"""
        print("\n🛠️ 整理工具腳本...")
        
        utility_scripts = [
            "cleanup_script.py",
            "detailed_analysis_rules.py",
            "excel_cli.py",
            "context7_cli.py",
            "execute_conversion_pipeline.py"
        ]
        
        for script in utility_scripts:
            self.safe_move_file(script, "tools/utilities", "通用工具")

    def delete_outdated_files(self):
        """刪除過時檔案"""
        print("\n🗑️ 刪除過時檔案...")
        
        # 這些檔案在發現根本問題後已經過時
        outdated_files = [
            "報表入口.txt"  # 中文檔案名，可能是測試用
        ]
        
        for file_path in outdated_files:
            self.safe_delete_file(file_path, "過時或測試檔案")

    def keep_core_files(self):
        """保留核心檔案在根目錄"""
        print("\n✅ 保留核心檔案...")
        
        core_files = [
            # 核心配置
            ".gitignore",
            "requirements.txt",
            "README.md",
            "excel_reports.db",
            
            # 重要文檔
            "AI_HANDOVER_CONSTITUTION.md",
            "ARCHITECTURE_CLEANUP_PLAN.md", 
            "CRITICAL_ISSUE_DISCOVERY_REPORT.md",
            "CURRENT_ARCHITECTURE.md",
            "PROJECT_PROGRESS_LOG.md",
            "PROJECT_TOOLS_INVENTORY.md",
            "README_FOR_NEXT_AI.md",
            "CLEANUP_REPORT_20250809.md",
            
            # 清理工具
            "cleanup_outdated_files.py",
            "organize_and_cleanup_root.py"  # 這個腳本本身
        ]
        
        print("保留在根目錄的核心檔案:")
        for file_name in core_files:
            if (self.base_path / file_name).exists():
                print(f"  ✅ {file_name}")

    def create_directory_structure(self):
        """創建標準目錄結構"""
        print("\n📁 創建標準目錄結構...")
        
        directories = [
            "tools/checks",      # 檢查腳本
            "tools/mcp",         # MCP工具
            "tools/memory",      # 記憶管理
            "tools/data",        # 資料處理
            "tools/utilities"    # 通用工具
        ]
        
        for dir_path in directories:
            full_path = self.base_path / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"  📁 {dir_path}")

    def generate_organization_report(self):
        """生成整理報告"""
        print("\n📋 生成整理報告...")
        
        report_content = f"""# 📁 根目錄整理報告

**整理日期**: 2025-08-09  
**整理原因**: 根目錄檔案過多，需要分類整理

## 📊 整理統計

- **移動檔案數量**: {len(self.moved_files)}
- **刪除檔案數量**: {len(self.deleted_files)}
- **錯誤數量**: {len(self.errors)}

## 📁 新的目錄結構

```
excel_report_converter/
├── src/                    # 核心源碼
├── tools/                  # 工具腳本
│   ├── checks/            # 檢查腳本
│   ├── mcp/               # MCP工具
│   ├── memory/            # 記憶管理
│   ├── data/              # 資料處理
│   └── utilities/         # 通用工具
├── tests/                  # 測試腳本
├── handover/              # 交接文檔
├── config/                # 配置檔案
├── output/                # 輸出檔案
└── [核心檔案]             # 重要文檔和配置
```

## 📋 檔案移動記錄

"""
        
        for move_record in self.moved_files:
            report_content += f"- {move_record}\n"
            
        if self.deleted_files:
            report_content += "\n## 🗑️ 刪除的檔案\n"
            for deleted_file in self.deleted_files:
                report_content += f"- {deleted_file}\n"
                
        if self.errors:
            report_content += "\n## ❌ 錯誤記錄\n"
            for error in self.errors:
                report_content += f"- {error}\n"
                
        report_content += f"""
## ✅ 整理後的根目錄

根目錄現在只保留：
- 核心配置檔案 (requirements.txt, .gitignore 等)
- 重要文檔 (README, 架構文檔等)
- 資料庫檔案 (excel_reports.db)
- 清理工具

所有工具腳本都已分類到 `tools/` 目錄下的相應子目錄中。

## 🎯 下一步

根目錄整理完成後，可以：
1. 專注於修復 Enhanced Excel Parser
2. 重新實現格式復原系統
3. 建立真正的100%比對測試

---
**整理完成**: {len(self.moved_files)} 個檔案已重新組織
"""
        
        report_path = self.base_path / "ROOT_ORGANIZATION_REPORT.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
            
        print(f"📋 整理報告已生成: {report_path}")

    def run_organization(self):
        """執行完整整理流程"""
        print("🚀 開始根目錄整理...")
        print("=" * 50)
        
        # 創建目錄結構
        self.create_directory_structure()
        
        # 分類整理檔案
        self.organize_check_scripts()
        self.organize_test_scripts()
        self.organize_mcp_scripts()
        self.organize_memory_scripts()
        self.organize_data_scripts()
        self.organize_utility_scripts()
        
        # 刪除過時檔案
        self.delete_outdated_files()
        
        # 顯示保留的核心檔案
        self.keep_core_files()
        
        # 生成報告
        self.generate_organization_report()
        
        print("\n" + "=" * 50)
        print("✅ 根目錄整理完成!")
        print(f"📊 總計移動: {len(self.moved_files)} 個檔案")
        print(f"🗑️ 總計刪除: {len(self.deleted_files)} 個檔案")
        
        if self.errors:
            print(f"⚠️ 發生 {len(self.errors)} 個錯誤，請檢查整理報告")

if __name__ == "__main__":
    organizer = RootDirectoryOrganizer()
    organizer.run_organization()