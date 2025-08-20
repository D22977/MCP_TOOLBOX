#!/usr/bin/env python3
"""
MCP 工具箱使用示例 (修訂版)
展示如何正確使用 MCP 工具箱中的各種工具，並演示新的標準接口和記憶系統。
確保在使用工具前調用 initialize 方法。
"""

import sys
import os
from pathlib import Path

# 添加路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

# 設置工具箱 (這會註冊所有工具)
from setup import register_all_tools
toolbox = register_all_tools()

def main():
    """主函數 - 演示工具使用"""
    print("\n=== MCP 工具箱使用示例 (標準接口 - 修訂版) ===")
    
    # 0. 列出所有工具
    print("\n0. 可用工具列表:")
    available_tools = toolbox.list_tools()
    for tool_id in available_tools:
        print(f"   - {tool_id}")

    # 1. Excel 處理示例
    print("\n1. Excel 處理示例 (標準接口):")
    excel_tool = toolbox.get_tool("excel_processor")
    if excel_tool:
        # 初始化工具
        if excel_tool.initialize():
            # 使用新的 execute 方法
            parse_result = excel_tool.execute("parse_excel", {"file_path": "sample_data.xlsx"})
            if parse_result["success"]:
                print(f"   解析結果: {parse_result['data']}")
            else:
                print(f"   解析失敗: {parse_result.get('error')}")
                
            report_result = excel_tool.execute("generate_report", {"data": parse_result.get("data", {})})
            if report_result["success"]:
                print(f"   生成報告: {report_result['data']}")
            else:
                print(f"   生成報告失敗: {report_result.get('error')}")
        else:
            print("   Excel 工具初始化失敗")

    # 2. 資料庫操作示例
    print("\n2. 資料庫操作示例 (標準接口):")
    db_tool = toolbox.get_tool("database_manager")
    if db_tool:
        # 初始化工具
        if db_tool.initialize():
            # 使用新的 execute 方法
            connect_result = db_tool.execute("connect", {"db_path": "example.db"})
            print(f"   連接結果: {connect_result.get('message')}")
            
            query_result = db_tool.execute("execute_query", {"query": "SELECT * FROM users"})
            if query_result["success"]:
                print(f"   查詢結果: {query_result['data']}")
            else:
                print(f"   查詢失敗: {query_result.get('error')}")
                
            store_result = db_tool.execute("store_data", {"table": "users", "data": {"name": "張三", "age": 30}})
            if store_result["success"]:
                print(f"   儲存結果: {store_result['data']}")
            else:
                print(f"   儲存失敗: {store_result.get('error')}")
        else:
            print("   資料庫工具初始化失敗")

    # 3. 模板引擎示例
    print("\n3. 模板引擎示例 (標準接口):")
    template_tool = toolbox.get_tool("template_engine")
    if template_tool:
        # 初始化工具
        if template_tool.initialize():
            load_result = template_tool.execute("load_template", {"template_path": "report_template.docx"})
            if load_result["success"]:
                template = load_result["data"]
                print(f"   載入模板: {template[:50]}...") # 只顯示前50個字符
                
                apply_result = template_tool.execute("apply_template", {"template": template, "data": {"title": "示例報告"}})
                if apply_result["success"]:
                    document = apply_result["data"]
                    print(f"   應用模板: {document[:50]}...") # 只顯示前50個字符
                    
                    save_result = template_tool.execute("save_template", {"template": document, "output_path": "output_report.docx"})
                    if save_result["success"]:
                        print(f"   保存結果: {save_result['data']}")
                    else:
                        print(f"   保存失敗: {save_result.get('error')}")
                else:
                    print(f"   應用模板失敗: {apply_result.get('error')}")
            else:
                print(f"   載入模板失敗: {load_result.get('error')}")
        else:
            print("   模板引擎初始化失敗")

    # 4. MCP 記憶系統示例 (新版 - 標準接口)
    print("\n4. MCP 記憶系統示例 (標準接口):")
    mcp_memory_tool = toolbox.get_tool("mcp_memory_system")
    if mcp_memory_tool:
        # 初始化工具
        if mcp_memory_tool.initialize():
            # 使用新的 execute 方法
            store_result1 = mcp_memory_tool.execute("store", {
                "category": "project", 
                "key": "name", 
                "value": "MCP 工具箱",
                "metadata": {"author": "開發團隊"},
                "importance": 8
            })
            print(f"   儲存記憶 'project/name': {store_result1.get('message')}")
            
            store_result2 = mcp_memory_tool.execute("store", {
                "category": "project", 
                "key": "version", 
                "value": "2.0.0",
                "metadata": {"release_date": "2025-08-20"},
                "importance": 9
            })
            print(f"   儲存記憶 'project/version': {store_result2.get('message')}")
            
            store_result3 = mcp_memory_tool.execute("store", {
                "category": "user", 
                "key": "preference", 
                "value": "dark_mode",
                "metadata": {"ui": "主題"},
                "importance": 3
            })
            print(f"   儲存記憶 'user/preference': {store_result3.get('message')}")
            
            # 檢索記憶
            retrieve_result = mcp_memory_tool.execute("retrieve", {"category": "project", "key": "name"})
            if retrieve_result["success"]:
                print(f"   檢索記憶 'project/name': {retrieve_result['data']}")
            else:
                print(f"   檢索失敗: {retrieve_result.get('error')}")
            
            # 搜尋記憶
            search_result = mcp_memory_tool.execute("search", {"query": "project"})
            if search_result["success"]:
                print(f"   搜尋 'project' 的結果: {len(search_result['data'])} 條")
                for item in search_result['data']:
                    print(f"     - {item['category']}/{item['key']}: {item['value']}")
            else:
                print(f"   搜尋失敗: {search_result.get('error')}")
                
            # 列出記憶
            list_result = mcp_memory_tool.execute("list")
            if list_result["success"]:
                print(f"   所有記憶條目: {len(list_result['data'])} 條")
            else:
                print(f"   列出記憶失敗: {list_result.get('error')}")
            
            # 刪除記憶
            delete_result = mcp_memory_tool.execute("delete", {"category": "user", "key": "preference"})
            if delete_result["success"]:
                print(f"   刪除記憶 'user/preference': {delete_result.get('message')}")
            else:
                print(f"   刪除失敗: {delete_result.get('error')}")
        else:
            print("   記憶系統初始化失敗")

    # 5. Ollama MCP 工具示例
    print("\n5. Ollama MCP 工具示例 (標準接口):")
    ollama_tool = toolbox.get_tool("ollama_mcp")
    if ollama_tool:
        # 初始化工具
        if ollama_tool.initialize():
            # 列出模型
            models_result = ollama_tool.execute("list_models")
            if models_result["success"]:
                models = models_result["data"]
                print(f"   可用模型 ({len(models)} 個):")
                for model in models[:3]: # 只顯示前3個
                    print(f"     - {model['name']}")
            else:
                print(f"   獲取模型列表失敗: {models_result.get('error')}")
        else:
            print("   Ollama 工具初始化失敗")

    print("\n=== MCP 工具箱演示完成 ===")

if __name__ == "__main__":
    main()