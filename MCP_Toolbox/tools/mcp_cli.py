#!/usr/bin/env python3
"""
MCP CLI 主入口點 (標準工具實現)
整合用戶查詢、命令與監控功能的命令行界面。
此版本已轉換為標準的 MCP 工具，並保留了 CLI 功能。
"""

import sys
import argparse
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from setup import register_all_tools
from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

class MCPCLI(MCPStandardTool):
    \"\"\"MCP CLI，實現 MCP 標準工具接口\"\"\"

    def __init__(self, name: str = \"MCP CLI\", description: str = \"整合用戶查詢、命令與監控的命令行界面\", config: dict = None):
        \"\"\"
        初始化工具。
        \"\"\"
        super().__init__(name, description, config)
        print(f\"[TOOL] {self.name} 已創建\")

    def initialize(self) -> bool:
        \"\"\"
        初始化工具。對於此工具，初始化總是成功。
        \"\"\"
        if self.initialized:
            print(f\"[TOOL] {self.name} 已經初始化\")
            return True
            
        self.initialized = True
        print(f\"[TOOL] {self.name} 初始化成功\")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        \"\"\"
        執行工具的主要功能：運行 MCP CLI。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數 (此工具忽略此參數)。
                
        返回:
            dict: 包含操作結果的字典。
        \"\"\"
        if not self.initialized:
            return {\"success\": False, \"error\": \"工具尚未初始化\"}
            
        try:
            print(\"[TOOL] 運行 MCP CLI...\")
            
            # 這裡我們不直接運行 CLI，因為這會阻塞當前進程
            # 而是返回一個指示，說明可以運行 CLI
            return {
                \"success\": True,
                \"message\": \"MCP CLI 可以運行。請使用 'python mcp-cli.py' 命令來啟動 CLI。\",
                \"data\": {
                    \"instructions\": [
                        \"1. 打開一個新的終端窗口\",
                        \"2. 切換到項目根目錄 (C:\\\\dev)\",
                        \"3. 執行命令: python mcp-cli.py\",
                        \"4. 使用 --help 參數查看可用命令\"
                    ]
                }
            }
                
        except Exception as e:
            error_msg = f\"運行 MCP CLI 時發生錯誤: {e}\"
            print(f\"[TOOL] {error_msg}\")
            return {\"success\": False, \"error\": error_msg}

    def cleanup(self) -> bool:
        \"\"\"
        清理工具資源。
        \"\"\"
        self.initialized = False
        print(f\"[TOOL] {self.name} 資源已清理\")
        return True

# 為了兼容性，創建一個全局實例 (可選)
mcp_cli = MCPCLI()

# 保留原有的 CLI 功能
def load_context():
    \"\"\"載入專案上下文\"\"\"
    print(\"[CLI] 載入專案上下文...\")
    # 這裡可以載入配置文件、環境變數等
    # 例如，從記憶系統讀取專案名稱
    memory_system = MCPMemorySystem()
    if memory_system.initialize():
        project_name_result = memory_system.execute(\"retrieve\", {
            \"category\": \"project_info\",
            \"key\": \"name\"
        })
        project_name = project_name_result.get(\"data\", \"Unknown Project\") if project_name_result.get(\"success\") else \"Unknown Project\"
        print(f\"[CLI] 當前專案: {project_name}\")
        return {\"project_name\": project_name}
    else:
        print(\"[CLI] 無法初始化記憶系統，使用默認上下文\")
        return {\"project_name\": \"Default Project\"}

def query_status(args):
    \"\"\"查詢專案狀態\"\"\"
    print(\"[CLI] 查詢專案狀態...\")
    context = load_context()
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool(\"mcp_memory_system\")
    if not memory_system or not memory_system.initialize():
        print(\"[CLI] 無法訪問記憶系統\")
        return
    
    task_manager = TaskManager(memory_system)
    
    # 獲取任務摘要
    all_tasks = task_manager.list_tasks()
    pending_tasks = task_manager.list_tasks(status_filter=\"pending\")
    in_progress_tasks = task_manager.list_tasks(status_filter=\"in_progress\")
    completed_tasks = task_manager.list_tasks(status_filter=\"completed\")
    
    print(f\"\\n=== {context['project_name']} 狀態 ===\")
    print(f\"總任務數: {len(all_tasks)}\")
    print(f\"待處理: {len(pending_tasks)}\")
    print(f\"進行中: {len(in_progress_tasks)}\")
    print(f\"已完成: {len(completed_tasks)}\")
    
    if args.verbose:
        print(\"\\n=== 最近的任務 ===\")
        # 顯示最近幾個任務
        for task in all_tasks[-5:]: # 顯示最後5個任務
            print(f\"  - {task['task_id']}: {task['description']} [{task['status']}][]\")

def query_tasks(args):
    \"\"\"查詢任務列表\"\"\"
    print(\"[CLI] 查詢任務列表...\")
    context = load_context()
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool(\"mcp_memory_system\")
    if not memory_system or not memory_system.initialize():
        print(\"[CLI] 無法訪問記憶系統\")
        return
    
    task_manager = TaskManager(memory_system)
    
    # 根據參數過濾任務
    if args.status:
        tasks = task_manager.list_tasks(status_filter=args.status)
        print(f\"\\n=== {args.status} 任務 ===\")
    elif args.assignee:
        tasks = task_manager.list_tasks(assignee_filter=args.assignee)
        print(f\"\\n=== 分配給 {args.assignee} 的任務 ===\")
    else:
        tasks = task_manager.list_tasks()
        print(f\"\\n=== 所有任務 ===\")
        
    if tasks:
        for task in tasks:
            print(f\"  - {task['task_id']}: {task['description']} [{task['status']}] (分配給: {task['assigned_agent']})\")
    else:
        print(\"  (無任務)\")

def create_task(args):
    \"\"\"創建新任務\"\"\"
    print(f\"[CLI] 創建新任務: '{args.description}'...\")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool(\"mcp_memory_system\")
    if not memory_system or not memory_system.initialize():
        print(\"[CLI] 無法訪問記憶系統\")
        return
    
    task_manager = TaskManager(memory_system)
    
    try:
        task_id = task_manager.create_task(
            description=args.description,
            assigned_agent=args.assignee or \"unassigned\",
            initial_status=args.status or \"pending\"
        )
        print(f\"[CLI] 任務創建成功: {task_id}\")
    except Exception as e:
        print(f\"[CLI] 任務創建失敗: {e}\")

def update_task(args):
    \"\"\"更新任務狀態\"\"\"
    print(f\"[CLI] 更新任務 {args.task_id} 狀態為 '{args.status}'...\")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool(\"mcp_memory_system\")
    if not memory_system or not memory_system.initialize():
        print(\"[CLI] 無法訪問記憶系統\")
        return
    
    task_manager = TaskManager(memory_system)
    
    success = task_manager.update_task_status(args.task_id, args.status)
    if success:
        print(f\"[CLI] 任務狀態更新成功\")
    else:
        print(f\"[CLI] 任務狀態更新失敗\")

def assign_task(args):
    \"\"\"分配任務\"\"\"
    print(f\"[CLI] 分配任務 {args.task_id} 給 '{args.assignee}'...\")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool(\"mcp_memory_system\")
    if not memory_system or not memory_system.initialize():
        print(\"[CLI] 無法訪問記憶系統\")
        return
    
    task_manager = TaskManager(memory_system)
    
    success = task_manager.assign_task(args.task_id, args.assignee)
    if success:
        print(f\"[CLI] 任務分配成功\")
    else:
        print(f\"[CLI] 任務分配失敗\")

def main():
    \"\"\"主函數\"\"\"
    parser = argparse.ArgumentParser(
        description=\"MCP CLI: 整合用戶查詢、命令與監控的命令行界面\",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=\"\"\"
使用示例:
  mcp-cli status                          # 查看專案整體狀態
  mcp-cli status -v                       # 查看詳細狀態
  mcp-cli tasks                           # 列出所有任務
  mcp-cli tasks --status pending          # 列出待處理任務
  mcp-cli tasks --assignee Developer_Agent # 列出分配給 Developer_Agent 的任務
  mcp-cli create-task \"實現用戶認證模組\"    # 創建新任務
  mcp-cli update-task task_12345 --status completed # 更新任務狀態
  mcp-cli assign-task task_12345 --assignee QA_Agent # 分配任務
        \"\"\"
    )
    
    # 創建子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # status 命令
    status_parser = subparsers.add_parser('status', help='查詢專案狀態')
    status_parser.add_argument('-v', '--verbose', action='store_true', help='顯示詳細信息')
    status_parser.set_defaults(func=query_status)
    
    # tasks 命令
    tasks_parser = subparsers.add_parser('tasks', help='查詢任務列表')
    tasks_parser.add_argument('--status', choices=['pending', 'in_progress', 'completed'], help='按狀態過濾')
    tasks_parser.add_argument('--assignee', help='按分配者過濾')
    tasks_parser.set_defaults(func=query_tasks)
    
    # create-task 命令
    create_task_parser = subparsers.add_parser('create-task', help='創建新任務')
    create_task_parser.add_argument('description', help='任務描述')
    create_task_parser.add_argument('--assignee', help='分配給誰 (默認: unassigned)')
    create_task_parser.add_argument('--status', choices=['pending', 'in_progress', 'completed'], default='pending', help='初始狀態 (默認: pending)')
    create_task_parser.set_defaults(func=create_task)
    
    # update-task 命令
    update_task_parser = subparsers.add_parser('update-task', help='更新任務狀態')
    update_task_parser.add_argument('task_id', help='任務 ID')
    update_task_parser.add_argument('--status', choices=['pending', 'in_progress', 'completed'], required=True, help='新狀態')
    update_task_parser.set_defaults(func=update_task)
    
    # assign-task 命令
    assign_task_parser = subparsers.add_parser('assign-task', help='分配任務')
    assign_task_parser.add_argument('task_id', help='任務 ID')
    assign_task_parser.add_argument('--assignee', required=True, help='分配給誰')
    assign_task_parser.set_defaults(func=assign_task)
    
    # 解析命令行參數
    args = parser.parse_args()
    
    # 執行對應的函數
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

# 測試入口點
if __name__ == \"__main__\":
    # 僅用於獨立測試此模組或運行 CLI
    # 檢查是否是直接運行 CLI
    if len(sys.argv) > 1 and sys.argv[1] != \"test\":
        # 運行 CLI
        main()
    else:
        # 測試工具功能
        cli = MCPCLI()
        if cli.initialize():
            result = cli.execute(\"\")
            print(\"測試結果:\", result)
        else:
            print(\"工具初始化失敗\")