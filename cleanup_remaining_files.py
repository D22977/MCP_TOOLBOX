#!/usr/bin/env python3
"""
強制清理殘留檔案和目錄腳本
"""

import os
import shutil
import stat
from pathlib import Path

def force_remove_readonly(func, path, excinfo):
    """處理唯讀檔案的刪除"""
    os.chmod(path, stat.S_IWRITE)
    func(path)

def cleanup_remaining_files():
    """清理殘留的檔案和目錄"""
    
    # 殘留的目錄
    remaining_dirs = [
        'crewai_latest',
        'forevervm',
        'langgraph-bigtool',
        'mcp-text-editor',
        'mcp_code_executor',
        'mcp_diff_editor',
        'PluginMover',
        'pydantic-ai',
        'serena',
        'temp_mcp_installer',
        'temp_mcp_text_editor',
        'temp_trash',
        'workspace'
    ]
    
    removed_dirs = 0
    failed_dirs = 0
    
    print("開始強制清理殘留的目錄...")
    
    # 強制刪除目錄
    for dir_name in remaining_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            try:
                # 強制刪除目錄及其內容
                shutil.rmtree(dir_path, onerror=force_remove_readonly)
                print(f"強制刪除目錄: {dir_name}")
                removed_dirs += 1
            except Exception as e:
                print(f"強制刪除失敗 {dir_name}: {e}")
                failed_dirs += 1
        else:
            print(f"目錄不存在: {dir_name}")
    
    print(f"\n強制清理結果:")
    print(f"   刪除目錄: {removed_dirs} 個")
    print(f"   失敗目錄: {failed_dirs} 個")
    
    return {
        'removed_dirs': removed_dirs,
        'failed_dirs': failed_dirs
    }

if __name__ == "__main__":
    result = cleanup_remaining_files()
    print(f"\n強制清理完成！")