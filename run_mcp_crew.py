#!/usr/bin/env python3
"""
演示如何通過 MCP 工具箱，以監督式工作流程來運行 CrewAI。
"""

import sys
import os
import time
import subprocess
import psutil

# 確保路徑正確
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 確保 simple_database_system 在 sys.path 中
try:
    from simple_database_system import SimpleDatabaseSystem, db
except ImportError:
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'workspace', 'projects', 'mcp_enforcement_system')))
    from simple_database_system import SimpleDatabaseSystem, db

from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
from MCP_Toolbox.core.mcp_llm import MCP_LLM
from MCP_Toolbox.tools.crewai_mcp_tools import MCPMemoryTool, MCPFileSystemTool, MCPDatabaseTool

def find_and_kill_process_by_port(port):
    """查找並終止佔用指定端口的進程"""
    for conn in psutil.net_connections(kind='inet'):
        if conn.laddr.port == port and conn.status == 'LISTEN' and conn.pid:
            try:
                proc = psutil.Process(conn.pid)
                print(f"🔫 找到佔用端口 {port} 的進程: {proc.name()} (PID: {conn.pid})，正在終止...")
                proc.terminate()
                proc.wait(timeout=3)
                print(f"✅ 進程 {proc.name()} 已終止。")
            except (psutil.NoSuchProcess, psutil.TimeoutExpired, psutil.AccessDenied, psutil.ZombieProcess) as e:
                print(f"❌ 無法終止進程 {conn.pid}: {e}")

def main():
    """主函數：執行監督式 AI 工作流程"""
    # --- 環境設定 ---
    find_and_kill_process_by_port(3456)
    TARGET_OLLAMA_MODEL = "llama3"
    FILE_TO_FIX = os.path.abspath("C:\\dev\\MCP_Toolbox\\core\\mcp_toolbox_manager.py")

    # --- 服務啟動 ---
    print("🔧 初始化 MCP 工具箱管理器...")
    toolbox = MCPToolboxManager()
    print("🚀 啟動 Ollama MCP 伺服器...")
    ollama_mcp_handler = toolbox.load_tool_instance('ollama_mcp')
    if not ollama_mcp_handler:
        print("❌ 無法載入 Ollama MCP 工具。")
        return
    ollama_mcp_process = ollama_mcp_handler()
    time.sleep(5)

    # --- LLM 和 Crew 系統設定 ---
    print(f"🤖 指定使用模型: {TARGET_OLLAMA_MODEL}")
    llm = MCP_LLM(mcp_server_url="http://localhost:3456", model_name=TARGET_OLLAMA_MODEL)
    crewai_system = toolbox.load_tool_instance('crewai_system')
    if not crewai_system:
        print("❌ 無法載入 CrewAI 系統工具。")
        ollama_mcp_process.terminate()
        return

    # --- AI 團隊與工具設定 ---
    print("👥 組建 AI 團隊...")
    file_system_tool = MCPFileSystemTool()
    database_tool = MCPDatabaseTool()
    
    agents_config = [
        {
            'role': 'Project Manager',
            'goal': 'Oversee project execution and ensure timely delivery',
            'backstory': """You're an organized and efficient project manager with a strong track record of successfully leading teams and delivering projects on time and within budget. You excel at planning, coordination, and problem-solving.""",
            'verbose': True,
            'allow_delegation': False,
            'tools': [file_system_tool, database_tool]  # 經理有權限操作檔案系統和資料庫
        },
        {
            'role': 'Software Engineer',
            'goal': 'Develop and maintain high-quality software applications',
            'backstory': """You're a passionate software engineer with a strong understanding of software development principles, data structures, and algorithms. You're committed to writing clean, efficient, and maintainable code.""",
            'verbose': True,
            'allow_delegation': False,
            'tools': []  # 開發者沒有工具，確保沙箱環境
        }
    ]

    tasks_config = [
        {
            'description': f"""
            1. 讀取檔案 '{FILE_TO_FIX}' 的完整內容。
            2. 分析其內容，找到 `ollama_mcp` 工具設定中的 `cwd` 路徑字串。
            3. 撰寫一個清晰的指令，要求 'Python 開發者' 將這個硬編碼的路徑替換為使用 `pathlib` 模組的動態路徑生成方式。
            4. 你的最終輸出必須是這個完整的、包含原始碼和修改要求的指令 (prompt)。
            """,
            'expected_output': '一份給開發者的、包含完整程式碼和修改要求的清晰指令。',
            'agent_role': 'Project Manager'
        },
        {
            'description': """
            你將從經理那裡收到一份包含程式碼和修改要求的指令。
            你的任務是嚴格按照指令修改程式碼。
            你的最終輸出必須是修改後的、完整的 Python 程式碼**純文字**。不要添加任何解釋、註解或 markdown 標記。
            """,
            'expected_output': '完整的、已被修改的 Python 程式碼字串。',
            'agent_role': 'Software Engineer'
        },
        {
            'description': f"""
            你將從開發者那裡收到修改後的程式碼。
            1. 驗證程式碼是否正確地使用了 `pathlib` 來處理 `cwd` 路徑。
            2. 確認程式碼的語法和邏輯沒有明顯錯誤。
            3. 使用你的檔案系統工具，將這份已驗證的、完整的程式碼內容，覆寫回原始檔案 '{FILE_TO_FIX}'。
            """,
            'expected_output': f'成功將已驗證的程式碼寫回檔案 {FILE_TO_FIX} 的確認訊息。',
            'agent_role': 'Project Manager'
        }
    ]

    # --- 執行 Crew ---
    crewai_system.setup_crew('code_fix_crew', agents_config, tasks_config, llm)
    print("✅ CrewAI 團隊與任務設置完成！")

    print("\n🚀 啟動監督式工作流程...")
    result = crewai_system.kickoff_crew('code_fix_crew')
    
    print("\n✅ 工作流程完成！")
    print("最終結果:")
    print(result)

    # --- 清理 ---
    print("\n🚀 關閉 Ollama MCP 伺服器...")
    ollama_mcp_process.terminate()
    print("✅ Ollama MCP 伺服器已關閉。")

if __name__ == "__main__":
    main()