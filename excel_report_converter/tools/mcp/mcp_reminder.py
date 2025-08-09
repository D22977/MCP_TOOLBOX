#!/usr/bin/env python3
"""
MCP使用提醒系統
在每次啟動時檢查MCP工具使用情況
"""

import os
import sys
from datetime import datetime

def check_mcp_usage():
    """檢查MCP使用情況"""
    
    print("🔧 MCP使用提醒檢查")
    print("=" * 40)
    
    # 檢查MCP相關檔案
    mcp_files = [
        "src/mcp_integration/context7_service.py",
        "MCP_USAGE_CHECKLIST.md"
    ]
    
    missing_files = []
    for file_path in mcp_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("⚠️ 缺少MCP相關檔案:")
        for file_path in missing_files:
            print(f"  - {file_path}")
    else:
        print("✅ MCP相關檔案完整")
    
    # 檢查是否在使用MCP
    recent_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if 'Context7Service' in content or 'mcp_integration' in content:
                            recent_files.append(file_path)
                except:
                    pass
    
    if recent_files:
        print(f"✅ 發現 {len(recent_files)} 個檔案使用MCP工具")
    else:
        print("⚠️ 沒有發現使用MCP工具的檔案")
        print("💡 建議：在開發過程中使用MCP工具提升效率")
    
    print("📋 請檢查 MCP_USAGE_CHECKLIST.md 確保正確使用MCP工具")

if __name__ == '__main__':
    check_mcp_usage()
