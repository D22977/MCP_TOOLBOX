#!/usr/bin/env python3
"""
記錄用戶對檔案管理的重要批評
"""

import sys
from pathlib import Path
sys.path.append(str(Path("MCP_Toolbox")))
from systems.mcp_memory_system import get_mcp_memory_system

def record_criticism():
    memory = get_mcp_memory_system()
    
    # 記錄用戶的重要批評
    result = memory.add_memory(
        "用戶批評：AI 習慣把檔案建立在 C:\\dev 根目錄，不放在相關專案的資料夾中，缺乏檔案組織邏輯",
        metadata={
            'type': 'user_criticism',
            'category': 'file_management',
            'severity': 'high',
            'issue': 'poor_file_organization',
            'suggestion': 'create_mcp_file_management_tool'
        }
    )
    print(f"✅ 記錄用戶批評 (ID: {result['memory_id']})")
    
    # 記錄 AI 的反思
    result2 = memory.add_memory(
        "AI 反思：確實存在檔案管理問題，應該根據專案結構組織檔案，而不是隨意放在根目錄",
        metadata={
            'type': 'ai_reflection',
            'acknowledgment': 'valid_criticism',
            'action_needed': 'create_file_management_system'
        }
    )
    print(f"✅ 記錄 AI 反思 (ID: {result2['memory_id']})")
    
    return True

if __name__ == '__main__':
    record_criticism()