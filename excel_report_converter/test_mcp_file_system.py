#!/usr/bin/env python3
"""
測試MCP檔案管理系統
"""

from mcp_file_management_system import MCPFileManagementSystem

def test_mcp_file_system():
    print("🚀 測試MCP檔案管理系統")
    
    try:
        file_manager = MCPFileManagementSystem()
        
        # 註冊一個測試檔案
        if os.path.exists("AI_HANDOVER_CONSTITUTION.md"):
            file_id = file_manager.register_file(
                "AI_HANDOVER_CONSTITUTION.md", 
                "config", 
                "mcp_integration"
            )
            print(f"✅ 測試檔案已註冊: {file_id}")
        
        # 生成報告
        report = file_manager.generate_file_report()
        print(f"📊 總檔案數: {report['summary']['total_files']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        return False

if __name__ == '__main__':
    import os
    test_mcp_file_system()