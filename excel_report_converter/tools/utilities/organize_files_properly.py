#!/usr/bin/env python3
"""
按照MCP檔案處理原則正確組織檔案
"""

import os
import shutil
from pathlib import Path

def organize_files_properly():
    """按照MCP原則組織檔案"""
    print("🗂️ 按照MCP檔案處理原則組織檔案")
    print("=" * 50)
    
    # 1. 文檔類檔案 → docs/
    docs_files = [
        "CLEANUP_TOOLS_GOVERNANCE.md",
        "CRITICAL_ISSUE_DISCOVERY_REPORT.md", 
        "CURRENT_ARCHITECTURE.md",
        "DEVELOPMENT_DOCS_UPDATE_SUMMARY.md",
        "DOCUMENTATION_ORGANIZATION_REPORT.md",
        "DOCUMENTATION_UPDATE_SUMMARY.md",
        "DYNAMIC_SPACE_SYSTEM_PROGRESS.md",
        "FORMAT_REMEDIATION_PLAN.md",
        "PROBLEM_ANALYSIS_20250813.md",
        "PROGRESS_UPDATE_20250812_TEMPLATE_ANALYSIS.md",
        "PROJECT_COMPLETION_SUMMARY.md",
        "SNAPSHOT_PROCESSING_CORE_INSIGHT_20250812.md",
        "SNAPSHOT_TEMPLATE_PROGRESS_FINAL.md",
        "SYSTEM_CLEANUP_AND_UPDATE_SUMMARY.md",
        "TOOL_RECOVERY_REPORT.md"
    ]
    
    print("📝 移動文檔檔案到 docs/archive/")
    os.makedirs("docs/archive", exist_ok=True)
    for file in docs_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"docs/archive/{file}")
                print(f"  ✅ {file} → docs/archive/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 2. 工具類檔案 → tools/
    tools_files = [
        "cleanup_outdated_files.py",
        "comprehensive_cleanup_verification.py", 
        "emergency_root_cleanup.py",
        "execute_project_cleanup.py",
        "integrate_cleanup_tools_fixed.py",
        "memory_cleanup_tool.py",
        "organize_and_cleanup_root.py",
        "organize_output_files.py",
        "restore_important_tools.py",
        "load_memory.py",
        "record_progress.py"
    ]
    
    print("\n🔧 移動工具檔案到 tools/utilities/")
    os.makedirs("tools/utilities", exist_ok=True)
    for file in tools_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"tools/utilities/{file}")
                print(f"  ✅ {file} → tools/utilities/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 3. 分析類檔案 → analysis_tools/
    analysis_files = [
        "analyze_cell_data.py",
        "analyze_fixed_vs_variable_cells.py",
        "analyze_variable_mapping_model.py",
        "database_comparison_analysis_record.py",
        "template_database_comparison_validator.py",
        "template_database_deep_comparison.py"
    ]
    
    print("\n📊 移動分析檔案到 analysis_tools/")
    for file in analysis_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"analysis_tools/{file}")
                print(f"  ✅ {file} → analysis_tools/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 4. 檢查類檔案 → tools/validation/
    check_files = [f for f in os.listdir(".") if f.startswith("check_") and f.endswith(".py")]
    
    print("\n🔍 移動檢查檔案到 tools/validation/")
    os.makedirs("tools/validation", exist_ok=True)
    for file in check_files:
        try:
            shutil.move(file, f"tools/validation/{file}")
            print(f"  ✅ {file} → tools/validation/")
        except Exception as e:
            print(f"  ❌ {file}: {e}")
    
    # 5. 測試類檔案 → tests/
    test_files = [f for f in os.listdir(".") if f.startswith("test_") and f.endswith(".py")]
    
    print("\n🧪 移動測試檔案到 tests/")
    for file in test_files:
        try:
            shutil.move(file, f"tests/{file}")
            print(f"  ✅ {file} → tests/")
        except Exception as e:
            print(f"  ❌ {file}: {e}")
    
    # 6. 驗證類檔案 → tools/validation/
    validate_files = [f for f in os.listdir(".") if f.startswith("validate_") and f.endswith(".py")]
    
    print("\n✅ 移動驗證檔案到 tools/validation/")
    for file in validate_files:
        try:
            shutil.move(file, f"tools/validation/{file}")
            print(f"  ✅ {file} → tools/validation/")
        except Exception as e:
            print(f"  ❌ {file}: {e}")
    
    # 7. 報告類檔案 → output/reports/
    report_files = [
        "PROJECT_CLEANUP_REPORT_20250815_104645.json",
        "PROJECT_CLEANUP_PLAN.md"
    ]
    
    print("\n📊 移動報告檔案到 output/reports/")
    os.makedirs("output/reports", exist_ok=True)
    for file in report_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"output/reports/{file}")
                print(f"  ✅ {file} → output/reports/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 8. 其他雜項檔案 → tools/misc/
    misc_files = [
        "debug_query.py",
        "explore_database.py",
        "get_exact_content.py",
        "simple_db_check.py",
        "tmp_rovodev_health_check.py",
        "新增 文字文件.txt"
    ]
    
    print("\n🗂️ 移動雜項檔案到 tools/misc/")
    os.makedirs("tools/misc", exist_ok=True)
    for file in misc_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"tools/misc/{file}")
                print(f"  ✅ {file} → tools/misc/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    print("\n🎉 檔案組織完成！")
    print("📁 檔案已按照MCP原則正確分類到對應目錄")

if __name__ == "__main__":
    organize_files_properly()