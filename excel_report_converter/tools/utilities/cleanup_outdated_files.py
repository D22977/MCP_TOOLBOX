#!/usr/bin/env python3
"""
清理過時檔案腳本 - 根據重大問題發現進行清理
發現日期: 2025-08-09
問題: Enhanced Excel Parser 只有91%準確率，需要重建系統
"""

import os
import shutil
import json
from pathlib import Path

class OutdatedFilesCleaner:
    def __init__(self):
        self.base_path = Path(__file__).parent
        self.cleaned_files = []
        self.cleaned_dirs = []
        self.errors = []
        
    def log_action(self, action, path, reason):
        """記錄清理動作"""
        print(f"🗑️ {action}: {path}")
        print(f"   理由: {reason}")
        
    def safe_remove_file(self, file_path, reason):
        """安全刪除檔案"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                self.cleaned_files.append(str(file_path))
                self.log_action("刪除檔案", file_path, reason)
                return True
        except Exception as e:
            self.errors.append(f"無法刪除 {file_path}: {e}")
            print(f"❌ 錯誤: 無法刪除 {file_path}: {e}")
        return False
        
    def safe_remove_dir(self, dir_path, reason):
        """安全刪除目錄"""
        try:
            if os.path.exists(dir_path) and os.path.isdir(dir_path):
                shutil.rmtree(dir_path)
                self.cleaned_dirs.append(str(dir_path))
                self.log_action("刪除目錄", dir_path, reason)
                return True
        except Exception as e:
            self.errors.append(f"無法刪除目錄 {dir_path}: {e}")
            print(f"❌ 錯誤: 無法刪除目錄 {dir_path}: {e}")
        return False

    def clean_outdated_reports(self):
        """清理過時的報告檔案"""
        print("\n📋 清理過時報告檔案...")
        
        outdated_reports = [
            # 基於錯誤假設的100%復原報告
            "FORMAT_VALIDATION_REPORT.md",
            "TEMPLATE_GENERATION_REPORT_20250808_130704.md", 
            "TEMPLATE_GENERATION_REPORT_20250808_130907.md",
            "TEMPLATE_FILL_TEST_REPORT_20250808_131022.md",
            "IMPROVED_TEMPLATE_REPORT_20250808_132515.md",
            "PROGRESS_REPORT_20250808_123618.md",
            "FINAL_PROGRESS_UPDATE.md",
            "FINAL_PROJECT_COMPLETION_REPORT.md",
            "TEMPLATE_GENERATOR_VALIDATION_REPORT.md",
            
            # 基於不準確資料的分析報告
            "CURRENT_PROGRESS_AND_DATA_STRUCTURE.md",
            "DATA_RESTRUCTURE_COMPLETE_REPORT.md", 
            "CURRENT_STATUS_SUMMARY.md",
            "ARCHITECTURE_UPDATE_SUMMARY.md",
            "ARCHITECTURE_V3_UPDATE_SUMMARY.md",
            "PROGRESS_UPDATE_WITH_MCP_ANALYSIS.md",
            
            # 錯誤的驗證和測試報告
            "PROPER_VALIDATION_PLAN.md",
            "STANDARD_UPDATE_CHECK_GUIDE.md",
            "TEMPLATE_VARIABLE_SPECIFICATION.md",
            "TOOL_MIGRATION_GUIDE.md",
            
            # MCP相關的過時報告
            "FINAL_MCP_CONFIGURATION_SUMMARY.md",
            "MCP_SETUP_COMPLETE_REPORT.md",
            "MCP_DATABASE_TOOLS_GUIDE.md",
            "MCP_USAGE_GUIDE.md",
            "MCP_USAGE_CHECKLIST.md",
            "IMMEDIATE_MCP_ACTION_PLAN.md",
            
            # 其他過時文檔
            "HANDOVER_MEMORY_UPDATE.md",
            "HANDOVER_NOTES.md",
            "MEMORY_CLEANUP_REPORT.md",
            "CLEANUP_EXECUTION_REPORT.md"
        ]
        
        for report in outdated_reports:
            file_path = self.base_path / report
            self.safe_remove_file(file_path, "基於錯誤假設的過時報告")

    def clean_outdated_scripts(self):
        """清理過時的腳本檔案"""
        print("\n🔧 清理過時腳本檔案...")
        
        outdated_scripts = [
            # 基於錯誤資料的格式復原工具
            "perfect_format_replicator.py",  # 只有91%準確率
            "database_to_file_100_percent_validator.py",  # 基於不準確資料
            "format_validation_system.py",  # 驗證邏輯有問題
            "complete_format_data_validator.py",  # 基於錯誤假設
            
            # 重複的範本生成器
            "advanced_template_generator.py",  # 重複造輪子
            "enhanced_template_generator.py",  # 重複造輪子
            "improved_template_generator.py",  # 重複造輪子
            "template_generation_validator.py",  # 基於錯誤資料
            
            # 過時的測試和驗證腳本
            "template_100_percent_comparison_test.py",  # 需要重寫
            "template_database_comparison_test.py",  # 基於不準確資料
            "template_fill_test.py",  # 基於錯誤假設
            "template_validation_plan.py",  # 驗證邏輯錯誤
            "validate_supervision_template.py",  # 基於不準確資料
            "validate_normal_template_with_mcp.py",  # 基於錯誤假設
            
            # 過時的資料庫和分析工具
            "database_template_comparison.py",  # 基於不準確資料
            "detailed_database_analysis.py",  # 分析結果不準確
            "data_structure_analysis.py",  # 基於錯誤假設
            "analyze_data_structure_issues.py",  # 問題分析錯誤
            
            # 過時的修復和更新腳本
            "fix_generated_template.py",  # 修復方向錯誤
            "correct_database_update.py",  # 更新邏輯有問題
            "update_tools_for_new_structure.py",  # 基於錯誤結構
            "regenerate_correct_template.py",  # 生成邏輯錯誤
            
            # 其他過時工具
            "find_correct_cells.py",  # 基於不準確資料
            "correct_excel_analysis.py",  # 分析結果錯誤
            "database_integration_tool.py",  # 整合邏輯有問題
            "smart_data_restructure.py",  # 重構邏輯錯誤
        ]
        
        for script in outdated_scripts:
            file_path = self.base_path / script
            self.safe_remove_file(file_path, "基於錯誤假設或重複功能的過時腳本")

    def clean_outdated_test_files(self):
        """清理過時的測試檔案"""
        print("\n🧪 清理過時測試檔案...")
        
        outdated_tests = [
            "test_cleaner.py",
            "test_fixed_template.py", 
            "test_enhanced_database.py",
            "test_mcp_file_system.py",
            "database_100_percent_rebuild_test.py",
            "test_sample.xlsx",
            "test_complete_parsing.db",
            "test_mcp_excel_reports.db",
            "validation_results.json"
        ]
        
        for test_file in outdated_tests:
            file_path = self.base_path / test_file
            self.safe_remove_file(file_path, "基於錯誤假設的過時測試檔案")

    def clean_temp_directories(self):
        """清理臨時目錄"""
        print("\n📁 清理臨時目錄...")
        
        temp_dirs = [
            "temp",
            "temp2", 
            "temp_files",
            "debug"
        ]
        
        for temp_dir in temp_dirs:
            dir_path = self.base_path / temp_dir
            self.safe_remove_dir(dir_path, "臨時檔案目錄")

    def clean_outdated_configs(self):
        """清理過時的配置檔案"""
        print("\n⚙️ 清理過時配置檔案...")
        
        # 清理過時的JSON配置
        outdated_configs = [
            "date_comparison_report.json",
            "validation_results.json"
        ]
        
        for config in outdated_configs:
            file_path = self.base_path / config
            self.safe_remove_file(file_path, "過時的配置檔案")

    def update_mcp_memory(self):
        """更新MCP記憶，移除過時資訊"""
        print("\n🧠 更新MCP記憶...")
        
        try:
            memory_file = self.base_path / "MCP_Toolbox" / "data" / "local_memory.json"
            if memory_file.exists():
                with open(memory_file, 'r', encoding='utf-8') as f:
                    memory_data = json.load(f)
                
                # 添加清理記錄
                cleanup_record = {
                    "timestamp": "2025-08-09",
                    "action": "outdated_files_cleanup",
                    "reason": "發現系統根本問題 - Enhanced Excel Parser只有91%準確率",
                    "cleaned_files_count": len(self.cleaned_files),
                    "cleaned_dirs_count": len(self.cleaned_dirs),
                    "status": "completed"
                }
                
                if "cleanup_history" not in memory_data:
                    memory_data["cleanup_history"] = []
                memory_data["cleanup_history"].append(cleanup_record)
                
                with open(memory_file, 'w', encoding='utf-8') as f:
                    json.dump(memory_data, f, ensure_ascii=False, indent=2)
                    
                print("✅ MCP記憶已更新")
        except Exception as e:
            print(f"⚠️ 無法更新MCP記憶: {e}")

    def generate_cleanup_report(self):
        """生成清理報告"""
        print("\n📊 生成清理報告...")
        
        report_content = f"""# 🗑️ 過時檔案清理報告

**清理日期**: 2025-08-09  
**清理原因**: 發現系統根本問題 - Enhanced Excel Parser 只有91%準確率

## 📊 清理統計

- **清理檔案數量**: {len(self.cleaned_files)}
- **清理目錄數量**: {len(self.cleaned_dirs)}
- **錯誤數量**: {len(self.errors)}

## 🗂️ 清理的檔案

### 已刪除檔案
"""
        
        for file_path in self.cleaned_files:
            report_content += f"- `{file_path}`\n"
            
        report_content += "\n### 已刪除目錄\n"
        for dir_path in self.cleaned_dirs:
            report_content += f"- `{dir_path}`\n"
            
        if self.errors:
            report_content += "\n## ❌ 清理錯誤\n"
            for error in self.errors:
                report_content += f"- {error}\n"
                
        report_content += f"""
## 🎯 清理後的系統狀態

### 保留的核心檔案
- `src/input_layer/enhanced_excel_parser.py` - 需要修復到100%準確率
- `CRITICAL_ISSUE_DISCOVERY_REPORT.md` - 問題發現報告
- `ARCHITECTURE_CLEANUP_PLAN.md` - 重建計畫
- `handover/` - 交接文檔
- `src/` - 核心源碼

### 下一步行動
1. 修復 Enhanced Excel Parser 到100%準確率
2. 重新實現格式復原系統
3. 建立真正的100%比對測試

---
**清理完成時間**: {len(self.cleaned_files + self.cleaned_dirs)} 個項目已清理
"""
        
        report_path = self.base_path / "CLEANUP_REPORT_20250809.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
            
        print(f"📋 清理報告已生成: {report_path}")

    def run_cleanup(self):
        """執行完整清理流程"""
        print("🚀 開始清理過時檔案...")
        print("=" * 50)
        
        # 執行各項清理
        self.clean_outdated_reports()
        self.clean_outdated_scripts() 
        self.clean_outdated_test_files()
        self.clean_temp_directories()
        self.clean_outdated_configs()
        
        # 更新記憶和生成報告
        self.update_mcp_memory()
        self.generate_cleanup_report()
        
        print("\n" + "=" * 50)
        print("✅ 清理完成!")
        print(f"📊 總計清理: {len(self.cleaned_files)} 個檔案, {len(self.cleaned_dirs)} 個目錄")
        
        if self.errors:
            print(f"⚠️ 發生 {len(self.errors)} 個錯誤，請檢查清理報告")

if __name__ == "__main__":
    cleaner = OutdatedFilesCleaner()
    cleaner.run_cleanup()