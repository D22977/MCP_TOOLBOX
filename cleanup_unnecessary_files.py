#!/usr/bin/env python3
"""
清理不需要的檔案和目錄腳本
"""

import os
import shutil
from pathlib import Path

def cleanup_unnecessary_files():
    """清理不需要的檔案和目錄"""
    
    # 需要刪除的目錄
    dirs_to_remove = [
        '-p',
        '.kiro',
        '.mcp_venv',
        '.oxy_venv',
        '.roo',
        'cache_dir',
        'crewai_latest',
        'forevervm',
        'langgraph-bigtool',
        'mcp-text-editor',
        'mcp_code_executor',
        'mcp_diff_editor',
        'node_modules',
        'PluginMover',
        'pydantic-ai',
        'serena',
        'sqlite-tools',
        'temp',
        'temp_cleanup',
        'temp_mcp_installer',
        'temp_mcp_text_editor',
        'temp_trash',
        'workspace',
        '__pycache__',
        'RovoDev_Workspace'
    ]
    
    # 需要刪除的檔案
    files_to_remove = [
        '.mcp_memory.json',
        'clone_with_toolbox.py',
        'CREWAI_INTEGRATION_REPORT.md',
        'FINAL_PLAN.md',
        'HANDOVER_PLAN.md',
        'MCP_CREW_ARCHITECTURE.md',
        'OXYGENT_INTEGRATION_PLAN.md',
        'OXYGENT_MCP_整合完成計劃.md',
        'OXYGENT_整合完成計劃.md',
        'SYSTEM_MERGE_PLAN.md',
        'git_mcp_server.py',
        'oxy_mcp_bridge.py',
        'record_merge_plan_memory.py',
        'run_mcp_crew.py',
        'mcp_conversion_result.txt',
        'test_mcp_output.txt',
        'tmp_rovodev_add_cli_workaround_memory.py',
        'tmp_rovodev_test_mcp_agent_python.py'
    ]
    
    removed_dirs = 0
    failed_dirs = 0
    removed_files = 0
    failed_files = 0
    
    print("開始清理不需要的檔案和目錄...")
    
    # 刪除目錄
    for dir_name in dirs_to_remove:
        dir_path = Path(dir_name)
        if dir_path.exists():
            try:
                if dir_path.is_dir():
                    shutil.rmtree(dir_path)
                    print(f"刪除目錄: {dir_name}")
                    removed_dirs += 1
                else:
                    dir_path.unlink()
                    print(f"刪除檔案: {dir_name}")
                    removed_files += 1
            except Exception as e:
                print(f"刪除失敗 {dir_name}: {e}")
                failed_dirs += 1
        else:
            print(f"目錄不存在: {dir_name}")
    
    # 刪除檔案
    for file_name in files_to_remove:
        file_path = Path(file_name)
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"刪除檔案: {file_name}")
                removed_files += 1
            except Exception as e:
                print(f"刪除失敗 {file_name}: {e}")
                failed_files += 1
        else:
            print(f"檔案不存在: {file_name}")
    
    print(f"\n清理結果:")
    print(f"   刪除目錄: {removed_dirs} 個")
    print(f"   刪除檔案: {removed_files} 個")
    print(f"   失敗目錄: {failed_dirs} 個")
    print(f"   失敗檔案: {failed_files} 個")
    
    return {
        'removed_dirs': removed_dirs,
        'removed_files': removed_files,
        'failed_dirs': failed_dirs,
        'failed_files': failed_files
    }

if __name__ == "__main__":
    result = cleanup_unnecessary_files()
    print(f"\n清理完成！")