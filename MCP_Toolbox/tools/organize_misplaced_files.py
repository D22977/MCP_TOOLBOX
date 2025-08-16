#!/usr/bin/env python3
"""
立即整理錯誤放置的檔案
"""

import sys
from pathlib import Path
sys.path.append(str(Path("MCP_Toolbox")))
from systems.mcp_file_lifecycle_manager import MCPFileLifecycleManager
from systems.mcp_memory_system import get_mcp_memory_system

def organize_files_now():
    """立即整理檔案"""
    
    print("🔧 啟動檔案整理程序...")
    
    # 初始化管理器
    file_manager = MCPFileLifecycleManager()
    memory_system = get_mcp_memory_system()
    
    # 掃描錯誤放置的檔案
    print("\n🔍 掃描錯誤放置的檔案...")
    misplaced_files = file_manager.scan_misplaced_files()
    
    print(f"發現 {len(misplaced_files)} 個錯誤放置的檔案")
    
    # 記錄到記憶系統
    memory_system.add_memory(
        f"檔案管理檢查：發現 {len(misplaced_files)} 個錯誤放置的檔案，開始整理",
        metadata={
            'type': 'file_management',
            'action': 'organize_files',
            'file_count': len(misplaced_files)
        }
    )
    
    # 整理每個檔案
    organized_count = 0
    failed_count = 0
    
    for file_info in misplaced_files:
        current_path = file_info['current_path']
        analysis = file_info['analysis']
        
        print(f"\n📁 整理: {Path(current_path).name}")
        print(f"   當前位置: {current_path}")
        print(f"   建議位置: {analysis['suggested_location']}")
        
        # 執行整理
        result = file_manager.organize_file(
            current_path,
            target_project=analysis['project'],
            target_purpose=analysis['purpose']
        )
        
        if result['success']:
            print(f"   ✅ 成功移動到: {result['new_path']}")
            organized_count += 1
            
            # 記錄成功
            memory_system.add_memory(
                f"檔案整理成功: {Path(current_path).name} 移動到 {result['new_path']}",
                metadata={
                    'type': 'file_organization',
                    'status': 'success',
                    'original_path': current_path,
                    'new_path': result['new_path']
                }
            )
        else:
            print(f"   ❌ 整理失敗: {result['error']}")
            failed_count += 1
            
            # 記錄失敗
            memory_system.add_memory(
                f"檔案整理失敗: {Path(current_path).name} - {result['error']}",
                metadata={
                    'type': 'file_organization',
                    'status': 'failed',
                    'error': result['error']
                }
            )
    
    # 創建缺失的目錄結構
    print(f"\n🏗️ 創建缺失的專案目錄...")
    
    projects_to_fix = ['excel_report_converter', 'mcp_toolbox']
    
    for project in projects_to_fix:
        print(f"\n📂 檢查 {project} 專案結構...")
        result = file_manager.create_project_structure(project)
        
        if result['success']:
            print(f"   ✅ 目錄結構已完善")
            for dir_path in result['created_directories']:
                print(f"      - {dir_path}")
        else:
            print(f"   ❌ 創建失敗: {result['error']}")
    
    # 總結
    print(f"\n📊 整理結果總結:")
    print(f"   成功整理: {organized_count} 個檔案")
    print(f"   整理失敗: {failed_count} 個檔案")
    print(f"   專案結構: 已完善")
    
    # 記錄總結到記憶
    memory_system.add_memory(
        f"檔案整理完成：成功 {organized_count} 個，失敗 {failed_count} 個，專案結構已完善",
        metadata={
            'type': 'file_management_summary',
            'successful': organized_count,
            'failed': failed_count,
            'action': 'batch_organization'
        }
    )
    
    return {
        'organized': organized_count,
        'failed': failed_count,
        'total': len(misplaced_files)
    }

if __name__ == '__main__':
    result = organize_files_now()
    print(f"\n🎯 整理完成！結果: {result}")