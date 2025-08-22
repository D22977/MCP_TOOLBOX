#!/usr/bin/env python3
"""
專案進度助手腳本
使用 MCP 工具箱與本地 AI (Ollama) 交互，根據記憶系統中的任務狀態提供進度報告和任務建議。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入 MCP 工具箱
from MCP_Toolbox.setup import register_all_tools

def get_project_status(toolbox):
    """獲取當前項目狀態，包括任務列表和記憶系統中的關鍵信息"""
    print("\n=== 獲取項目狀態 ===")
    
    # 獲取記憶系統工具
    memory_tool = toolbox.get_tool("mcp_memory_system")
    if not memory_tool or not memory_tool.initialize():
        print("記憶系統工具不可用")
        return None
        
    # 獲取所有任務
    tasks_result = memory_tool.execute("search", {"query": "task_", "category": "project/tasks"})
    tasks = tasks_result.get("data", []) if tasks_result["success"] else []
    
    # 獲取項目基本信息
    project_name_result = memory_tool.execute("retrieve", {"category": "project", "key": "name"})
    project_version_result = memory_tool.execute("retrieve", {"category": "project", "key": "version"})
    
    project_info = {
        "name": project_name_result.get("data") if project_name_result["success"] else "未知",
        "version": project_version_result.get("data") if project_version_result["success"] else "未知",
        "tasks": tasks
    }
    
    return project_info

def analyze_with_ai(toolbox, project_info):
    """使用本地 AI 分析項目狀態並生成建議"""
    print("\n=== 調用本地 AI 分析 ===")
    
    # 獲取 Ollama 工具
    ollama_tool = toolbox.get_tool("ollama_mcp")
    if not ollama_tool:
        print("Ollama 工具不可用")
        return None
        
    if not ollama_tool.initialize():
        print("Ollama 工具初始化失敗")
        return None
    
    # 準備發送給 AI 的項目信息
    task_summary = "\n".join([
        f"- {task['value']['name']} (重要性: {task['metadata'].get('importance', 'N/A')}, "
        f"狀態: {task['value'].get('status', 'N/A')})"
        for task in project_info["tasks"]
    ])
    
    prompt = f"""
你是一個項目管理專家。請分析以下項目信息，並以清晰、簡潔的中文提供一份進度報告和後續建議。

項目名稱: {project_info['name']}
項目版本: {project_info['version']}

任務列表:
{task_summary}

請回答以下問題：
1. 項目的整體進度如何？哪些里程碑已完成，哪些即將到來？
2. 目前有哪些高優先級或高重要性的任務需要關注？
3. 基於任務的依賴關係和當前狀態，建議下一步應該執行哪個任務？為什麼？
4. 有沒有識別出任何潛在的風險或瓶頸？
5. 對於團隊成員（如 Developer, QA Engineer），有什麼具體的建議？

請以結構化的方式回答，例如使用列表或編號點。
""".strip()
    
    print("正在向本地 AI 發送請求...")
    response = ollama_tool.execute("generate_response", {
        "prompt": prompt,
        "options": {"temperature": 0.7}
    })
    
    print(f"AI 回應原始數據: {response}") # 調試信息
    
    if response["success"]:
        print("AI 分析完成")
        # 根據 ollama_mcp.py 的返回格式，回應在 response['data']['response'] 中
        # 但實際上 response 是 execute 的直接返回值，裡面的 'data' 就是 _generate_response_sync 的返回值
        # 所以應該直接取 response['data']['response']
        # 但從調試輸出看，response 字典本身就包含了 'response' 鍵
        # 讓我們直接檢查 response 的結構
        if 'data' in response and 'response' in response['data']:
             # 這種情況是 execute 返回 {'success': True, 'data': {...}}
             # 而 data 裡面是 _generate_response_sync 的結果 {'response': '...', ...}
            return response['data']['response']
        elif 'response' in response:
            # 這種情況是 execute 直接返回了 _generate_response_sync 的結果
            return response['response']
        else:
            print("無法從 AI 回應中提取文本")
            return None
    else:
        print(f"AI 分析失敗: {response.get('error')}")
        return None

def main():
    """主函數"""
    print("=== 專案進度助手 ===")
    
    # 註冊所有工具
    toolbox = register_all_tools()
    
    # 獲取項目狀態
    project_info = get_project_status(toolbox)
    if not project_info:
        print("無法獲取項目狀態")
        sys.exit(1)
        
    print(f"項目: {project_info['name']} (v{project_info['version']})")
    print(f"總任務數: {len(project_info['tasks'])}")
    
    # 使用 AI 分析並生成建議
    analysis = analyze_with_ai(toolbox, project_info)
    
    if analysis:
        print("\n=== AI 生成的項目進度報告與建議 ===")
        print(analysis)
    else:
        print("\n無法生成 AI 分析報告")

if __name__ == "__main__":
    main()