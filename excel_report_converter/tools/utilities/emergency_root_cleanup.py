#!/usr/bin/env python3
"""
緊急根目錄清理工具
清理違反MCP規定在根目錄創建的文件
"""

import os
import shutil
from pathlib import Path

def emergency_cleanup():
    """緊急清理根目錄違規文件"""
    
    print("🚨 緊急根目錄清理 - 修正MCP規定違反")
    print("=" * 60)
    
    # 應該保留在根目錄的核心文件
    keep_files = {
        '.gitignore',
        '.mcp_memory.json', 
        'excel_reports.db',
        'FORMAT_REMEDIATION_PLAN.md',
        'memory_cleanup_tool.py',
        'record_progress.py'
    }
    
    # 應該保留的目錄
    keep_dirs = {
        '__pycache__',
        '.git',
        '.kiro', 
        '.venv',
        'data',
        'excel_report_converter',
        'MCP_Toolbox',
        'output',
        'PluginMover',
        'RovoDev_Workspace',
        'sqlite-tools',
        'temp',
        'temp_trash',
        'templates',
        'workspace'
    }
    
    root_path = Path('.')
    moved_count = 0
    deleted_count = 0
    
    # 創建臨時目錄存放要移動的文件
    temp_dir = root_path / 'temp_cleanup'
    temp_dir.mkdir(exist_ok=True)
    
    print("🔍 掃描根目錄文件...")
    
    for item in root_path.iterdir():
        if item.name.startswith('.'):
            continue
            
        if item.is_dir() and item.name in keep_dirs:
            continue
            
        if item.is_file() and item.name in keep_files:
            continue
            
        # 移動其他文件到臨時目錄
        try:
            if item.is_file():
                # 檢查是否是Python腳本
                if item.suffix == '.py':
                    dest = temp_dir / 'scripts' / item.name
                    dest.parent.mkdir(exist_ok=True)
                    shutil.move(str(item), str(dest))
                    print(f"📁 移動腳本: {item.name} → temp_cleanup/scripts/")
                    moved_count += 1
                    
                # 檢查是否是文檔
                elif item.suffix == '.md':
                    dest = temp_dir / 'docs' / item.name
                    dest.parent.mkdir(exist_ok=True)
                    shutil.move(str(item), str(dest))
                    print(f"📁 移動文檔: {item.name} → temp_cleanup/docs/")
                    moved_count += 1
                    
                # 其他文件
                else:
                    dest = temp_dir / 'misc' / item.name
                    dest.parent.mkdir(exist_ok=True)
                    shutil.move(str(item), str(dest))
                    print(f"📁 移動文件: {item.name} → temp_cleanup/misc/")
                    moved_count += 1
                    
        except Exception as e:
            print(f"❌ 無法移動 {item.name}: {e}")
    
    print(f"\n📊 清理統計:")
    print(f"  📁 移動文件: {moved_count}")
    print(f"  🗑️ 刪除文件: {deleted_count}")
    print(f"  📂 臨時存放: temp_cleanup/")
    
    print(f"\n✅ 緊急清理完成!")
    print(f"📋 所有違規文件已移動到 temp_cleanup/ 目錄")
    print(f"🔍 請檢查後決定是否需要這些文件")

if __name__ == '__main__':
    emergency_cleanup()