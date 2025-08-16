#!/usr/bin/env python3
"""
立即整理錯誤放置的檔案
"""

import sys
from pathlib import Path

# 添加當前目錄到Python路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

from systems.mcp_file_lifecycle_manager import MCPFileLifecycleManager

def organize_files_now():
    """立即整理檔案"""
    
    print("[START] 啟動檔案整理程序...")
    
    # 初始化管理器
    file_manager = MCPFileLifecycleManager()
    
    # 掃描錯誤放置的檔案
    print("\n[SCAN] 掃描錯誤放置的檔案...")
    misplaced_files = file_manager.scan_misplaced_files()
    
    print(f"發現 {len(misplaced_files)} 個錯誤放置的檔案")
    
    # 整理每個檔案
    organized_count = 0
    failed_count = 0
    
    for file_info in misplaced_files:
        current_path = file_info['current_path']
        analysis = file_info['analysis']
        
        print(f"\n[FILE] 整理: {Path(current_path).name}")
        print(f"   當前位置: {current_path}")
        print(f"   建議位置: {analysis['suggested_location']}")
        
        # 執行整理
        result = file_manager.organize_file(
            current_path,
            target_project=analysis['project'],
            target_purpose=analysis['purpose']
        )
        
        if result['success']:
            print(f"   [OK] 成功移動到: {result['new_path']}")
            organized_count += 1
        else:
            print(f"   [ERROR] 整理失敗: {result['error']}")
            failed_count += 1
    
    # 創建缺失的目錄結構
    print(f"\n[CREATE] 創建缺失的專案目錄...")
    
    projects_to_fix = ['excel_report_converter', 'mcp_toolbox']
    
    for project in projects_to_fix:
        print(f"\n[PROJECT] 檢查 {project} 專案結構...")
        result = file_manager.create_project_structure(project)
        
        if result['success']:
            print(f"   [OK] 目錄結構已完善")
            for dir_path in result['created_directories']:
                print(f"      - {dir_path}")
        else:
            print(f"   [ERROR] 創建失敗: {result['error']}")
    
    # 總結
    print(f"\n[SUMMARY] 整理結果總結:")
    print(f"   成功整理: {organized_count} 個檔案")
    print(f"   整理失敗: {failed_count} 個檔案")
    print(f"   專案結構: 已完善")
    
    return {
        'organized': organized_count,
        'failed': failed_count,
        'total': len(misplaced_files)
    }

if __name__ == '__main__':
    result = organize_files_now()
    print(f"\n[COMPLETE] 整理完成！結果: {result}")