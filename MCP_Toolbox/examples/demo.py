#!/usr/bin/env python3
"""
MCP 工具箱使用示例
展示如何使用 MCP 工具箱中的各種工具
"""

import sys
import os
from pathlib import Path

# 添加路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

# 設置工具箱
from setup import register_all_tools
toolbox = register_all_tools()

def main():
    """主函數 - 演示工具使用"""
    print("\n=== MCP 工具箱使用示例 ===")
    
    # 1. Excel 處理示例
    print("\n1. Excel 處理示例:")
    excel_tool = toolbox.get_tool("excel_processor")
    if excel_tool:
        parsed_data = excel_tool.parse_excel("sample_data.xlsx")
        print(f"   解析結果: {parsed_data}")
        report = excel_tool.generate_report(parsed_data)
        print(f"   生成報告: {report}")
    
    # 2. 資料庫操作示例
    print("\n2. 資料庫操作示例:")
    db_tool = toolbox.get_tool("database_manager")
    if db_tool:
        connection = db_tool.connect("example.db")
        print(f"   連接結果: {connection}")
        query_result = db_tool.execute_query("SELECT * FROM users")
        print(f"   查詢結果: {query_result}")
        store_result = db_tool.store_data("users", {"name": "張三", "age": 30})
        print(f"   儲存結果: {store_result}")
    
    # 3. 記憶系統示例 (舊版)
    print("\n3. 記憶系統示例 (舊版):")
    memory_tool = toolbox.get_tool("memory_system")
    if memory_tool:
        memory_tool.store_memory("project_name", "MCP 工具箱")
        memory_tool.store_memory("version", "1.0.0")
        project_name = memory_tool.retrieve_memory("project_name")
        print(f"   專案名稱: {project_name}")
        version = memory_tool.retrieve_memory("version")
        print(f"   版本: {version}")
        memories = memory_tool.list_memories()
        print(f"   所有記憶: {memories}")
    
    # 4. 模板引擎示例
    print("\n4. 模板引擎示例:")
    template_tool = toolbox.get_tool("template_engine")
    if template_tool:
        template = template_tool.load_template("report_template.docx")
        print(f"   載入模板: {template}")
        document = template_tool.apply_template(template, {"title": "示例報告"})
        print(f"   應用模板: {document}")
        save_result = template_tool.save_template(document, "output_report.docx")
        print(f"   保存結果: {save_result}")
        
    # 5. MCP 記憶系統示例 (新版)
    print("\n5. MCP 記憶系統示例 (新版):")
    mcp_memory_tool = toolbox.get_tool("mcp_memory_system")
    if mcp_memory_tool:
        # 儲存記憶
        mcp_memory_tool.store_memory("project", "name", "MCP 工具箱", {"author": "開發團隊"}, 8)
        mcp_memory_tool.store_memory("project", "version", "2.0.0", {"release_date": "2025-08-19"}, 9)
        mcp_memory_tool.store_memory("user", "preference", "dark_mode", {"ui": "主題"}, 3)
        
        # 檢索記憶
        project_name = mcp_memory_tool.retrieve_memory("project", "name")
        print(f"   專案名稱: {project_name}")
        
        version_info = mcp_memory_tool.retrieve_memory("project", "version")
        print(f"   版本資訊: {version_info}")
        
        # 搜尋記憶
        search_results = mcp_memory_tool.search_memories("project")
        print(f"   搜尋 'project' 的結果: {len(search_results)} 條")
        for item in search_results:
            print(f"     - {item['category']}/{item['key']}: {item['value']}")
            
        # 列出記憶
        all_memories = mcp_memory_tool.list_memories()
        print(f"   所有記憶條目: {len(all_memories)} 條")
        
        # 刪除記憶
        mcp_memory_tool.delete_memory("user", "preference")
        print(f"   已刪除 user/preference 記憶")
    
    print("\n=== MCP 工具箱演示完成 ===")

if __name__ == "__main__":
    main()