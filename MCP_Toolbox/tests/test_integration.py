#!/usr/bin/env python3
"""
測試昨天 AI 成果的整合狀態
"""

from MCP_Toolbox.core.mcp_toolbox_manager import get_mcp_toolbox

def test_integration():
    print("🔧 測試昨天 AI 成果的整合狀態...")
    
    # 獲取工具箱
    toolbox = get_mcp_toolbox()
    
    # 檢查 Excel 處理工具
    excel_tools = toolbox.list_available_tools(category='excel_processing')
    print(f"\n📊 Excel 處理工具 ({len(excel_tools)} 個):")
    for tool in excel_tools:
        status = "🔴 強制" if tool['mandatory'] else "🟢 可選"
        print(f"  {status} {tool['id']}: {tool['name']}")
    
    # 檢查昨天 AI 的核心組件是否已註冊
    key_components = [
        'excel_parser',           # 我的增強解析器
        'construction_converter', # 我的營造報表轉換器
        'database_manager',       # 我的資料庫管理器
        'integrated_excel_system' # 昨天AI的整合系統
    ]
    
    print(f"\n🎯 昨天 AI 核心組件整合檢查:")
    for component in key_components:
        tool_info = toolbox.get_tool(component)
        if tool_info:
            print(f"  ✅ {component}: {tool_info['name']}")
        else:
            print(f"  ❌ {component}: 未找到")
    
    # 檢查檔案是否存在
    import os
    key_files = [
        'excel_report_converter/src/template_engine/adaptive_table_inserter.py',
        'excel_report_converter/src/business_logic/output_processor.py',
        'excel_report_converter/enhanced_mcp_excel_system.py',
        'excel_report_converter/README_完整專案說明.md',
        'excel_report_converter/專案完成總結.md'
    ]
    
    print(f"\n📁 昨天 AI 創建的檔案檢查:")
    for file_path in key_files:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path}")
    
    # 生成整合報告
    print(f"\n📊 整合狀態總結:")
    print(f"  - 工具箱已註冊工具: {len(toolbox.tools_registry)} 個")
    print(f"  - 系統級工具: {len(toolbox.systems_registry)} 個")
    print(f"  - Excel 專業工具: {len(excel_tools)} 個")
    print(f"  - 強制使用模式: {'啟用' if toolbox.enforcement_mode else '停用'}")
    
    return True

if __name__ == "__main__":
    test_integration()