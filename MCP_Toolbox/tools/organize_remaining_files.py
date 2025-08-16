#!/usr/bin/env python3
"""
整理剩餘的錯誤放置檔案
"""

import sys
import shutil
from pathlib import Path

def organize_remaining_files():
    """整理剩餘檔案"""
    
    print("[START] 整理剩餘的錯誤放置檔案...")
    
    # 需要整理的檔案映射
    files_to_organize = {
        # 記錄和演示檔案
        'record_conversation.py': 'MCP_Toolbox/demos/',
        'record_file_management_criticism.py': 'MCP_Toolbox/demos/',
        'context_compression_discussion.py': 'MCP_Toolbox/demos/',
        'organize_misplaced_files.py': 'MCP_Toolbox/tools/',
        
        # 測試檔案
        'test_integration.py': 'MCP_Toolbox/tests/',
        'demo_integrated_system.py': 'MCP_Toolbox/demos/',
        
        # 報告檔案
        'MCP_專案完整整理報告.md': 'MCP_Toolbox/docs/reports/',
        'MCP_工具箱建設完成報告.md': 'MCP_Toolbox/docs/reports/',
        'Mem0_OpenMemory_整合完成報告.md': 'MCP_Toolbox/docs/reports/',
        '昨天AI成果完美整合報告.md': 'MCP_Toolbox/docs/reports/',
    }
    
    organized_count = 0
    failed_count = 0
    
    for filename, target_dir in files_to_organize.items():
        source_path = Path(filename)
        target_path = Path(target_dir) / filename
        
        if source_path.exists():
            try:
                # 確保目標目錄存在
                target_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 移動檔案
                shutil.move(str(source_path), str(target_path))
                print(f"[OK] {filename} -> {target_dir}")
                organized_count += 1
                
            except Exception as e:
                print(f"[ERROR] {filename} 移動失敗: {str(e)}")
                failed_count += 1
        else:
            print(f"[SKIP] {filename} 不存在，跳過")
    
    print(f"\n[SUMMARY] 整理結果:")
    print(f"   成功: {organized_count} 個")
    print(f"   失敗: {failed_count} 個")
    
    return organized_count, failed_count

if __name__ == '__main__':
    organize_remaining_files()