#!/usr/bin/env python3
"""
最終檔案組織 - 清理剩餘檔案
"""

import os
import shutil

def final_organization():
    """最終檔案組織"""
    print("🧹 最終檔案組織 - 清理剩餘檔案")
    print("=" * 50)
    
    # 1. 核心轉換器和重要檔案保留在根目錄
    core_files = [
        "correct_dynamic_insertion_converter.py",  # 主要轉換器
        "excel_reports.db",  # 資料庫
        "README_FOR_NEXT_AI.md",  # 主要README
        "README.md",  # 一般README
        "requirements.txt",  # 依賴
        ".gitignore"  # Git配置
    ]
    
    print("✅ 核心檔案保留在根目錄:")
    for file in core_files:
        if os.path.exists(file):
            print(f"  📌 {file} (保留)")
    
    # 2. 範本相關檔案 → src/template_converter/
    template_files = [
        "corrected_template_filler.py",
        "create_blank_template_from_database.py", 
        "template_based_monthly_generator.py",
        "use_good_template.py",
        "make_single_template.py",
        "make_template_now.py"
    ]
    
    print("\n📋 移動範本檔案到 src/template_converter/")
    for file in template_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"src/template_converter/{file}")
                print(f"  ✅ {file} → src/template_converter/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 3. 報表生成檔案 → src/report_generator/
    report_files = [
        "database_to_six_reports_generator.py",
        "generate_100_percent_report.py", 
        "generate_full_monthly_report.py",
        "create_daily_report_example.py"
    ]
    
    print("\n📊 移動報表生成檔案到 src/report_generator/")
    os.makedirs("src/report_generator", exist_ok=True)
    for file in report_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"src/report_generator/{file}")
                print(f"  ✅ {file} → src/report_generator/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 4. 比對分析檔案 → analysis_tools/
    analysis_files = [
        "compare_construction_supervision_snapshots.py",
        "find_matching_dates.py",
        "find_matching_dates_v2.py",
        "find_best_daily_template.py",
        "find_best_template_sheet.py"
    ]
    
    print("\n🔍 移動比對分析檔案到 analysis_tools/")
    for file in analysis_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"analysis_tools/{file}")
                print(f"  ✅ {file} → analysis_tools/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 5. 驗證檔案 → tools/validation/
    validation_files = [
        "complete_template_validation_system.py",
        "verify_feb_data.py",
        "verify_feb_data_mcp.py", 
        "verify_fixes.py"
    ]
    
    print("\n✅ 移動驗證檔案到 tools/validation/")
    for file in validation_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"tools/validation/{file}")
                print(f"  ✅ {file} → tools/validation/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 6. 內容處理檔案 → src/content_processor/
    content_files = [
        "dynamic_content_reorganizer.py",
        "integrate_dynamic_content_system.py",
        "read_standard_templates.py"
    ]
    
    print("\n📝 移動內容處理檔案到 src/content_processor/")
    os.makedirs("src/content_processor", exist_ok=True)
    for file in content_files:
        if os.path.exists(file):
            try:
                shutil.move(file, f"src/content_processor/{file}")
                print(f"  ✅ {file} → src/content_processor/")
            except Exception as e:
                print(f"  ❌ {file}: {e}")
    
    # 7. 清理工具 → tools/utilities/
    cleanup_file = "organize_files_properly.py"
    if os.path.exists(cleanup_file):
        try:
            shutil.move(cleanup_file, f"tools/utilities/{cleanup_file}")
            print(f"\n🧹 ✅ {cleanup_file} → tools/utilities/")
        except Exception as e:
            print(f"\n🧹 ❌ {cleanup_file}: {e}")
    
    print("\n🎉 最終檔案組織完成！")
    print("📁 所有檔案已按照MCP原則正確分類")

if __name__ == "__main__":
    final_organization()