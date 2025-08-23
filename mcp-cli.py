#!/usr/bin/env python3
"""
MCP CLI 主入口點
整合用戶查詢、命令與監控功能的命令行界面。
"""

import sys
import argparse
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入核心模組
from MCP_Toolbox.setup import register_all_tools
from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

def load_context():
    """載入專案上下文"""
    print("[CLI] 載入專案上下文...")
    # 這裡可以載入配置文件、環境變數等
    # 例如，從記憶系統讀取專案名稱
    memory_system = MCPMemorySystem()
    if memory_system.initialize():
        project_name_result = memory_system.execute("retrieve", {
            "category": "project_info",
            "key": "name"
        })
        project_name = project_name_result.get("data", "Unknown Project") if project_name_result.get("success") else "Unknown Project"
        print(f"[CLI] 當前專案: {project_name}")
        return {"project_name": project_name}
    else:
        print("[CLI] 無法初始化記憶系統，使用默認上下文")
        return {"project_name": "Default Project"}

def query_status(args):
    """查詢專案狀態"""
    print("[CLI] 查詢專案狀態...")
    context = load_context()
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool("mcp_memory_system")
    if not memory_system or not memory_system.initialize():
        print("[CLI] 無法訪問記憶系統")
        return
    
    task_manager = TaskManager(memory_system)
    
    # 獲取任務摘要
    all_tasks = task_manager.list_tasks()
    pending_tasks = task_manager.list_tasks(status_filter="pending")
    in_progress_tasks = task_manager.list_tasks(status_filter="in_progress")
    completed_tasks = task_manager.list_tasks(status_filter="completed")
    
    print(f"\n=== {context['project_name']} 狀態 ===")
    print(f"總任務數: {len(all_tasks)}")
    print(f"待處理: {len(pending_tasks)}")
    print(f"進行中: {len(in_progress_tasks)}")
    print(f"已完成: {len(completed_tasks)}")
    
    if args.verbose:
        print("\n=== 最近的任務 ===")
        # 顯示最近幾個任務
        for task in all_tasks[-5:]: # 顯示最後5個任務
            print(f"  - {task['task_id']}: {task['description']} [{task['status']}]")

def query_tasks(args):
    """查詢任務列表"""
    print("[CLI] 查詢任務列表...")
    context = load_context()
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool("mcp_memory_system")
    if not memory_system or not memory_system.initialize():
        print("[CLI] 無法訪問記憶系統")
        return
    
    task_manager = TaskManager(memory_system)
    
    # 根據參數過濾任務
    if args.status:
        tasks = task_manager.list_tasks(status_filter=args.status)
        print(f"\n=== {args.status} 任務 ===")
    elif args.assignee:
        tasks = task_manager.list_tasks(assignee_filter=args.assignee)
        print(f"\n=== 分配給 {args.assignee} 的任務 ===")
    else:
        tasks = task_manager.list_tasks()
        print(f"\n=== 所有任務 ===")
        
    if tasks:
        for task in tasks:
            print(f"  - {task['task_id']}: {task['description']} [{task['status']}] (分配給: {task['assigned_agent']})")
    else:
        print("  (無任務)")

def create_task(args):
    """創建新任務"""
    print(f"[CLI] 創建新任務: '{args.description}'...")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool("mcp_memory_system")
    if not memory_system or not memory_system.initialize():
        print("[CLI] 無法訪問記憶系統")
        return
    
    task_manager = TaskManager(memory_system)
    
    try:
        task_id = task_manager.create_task(
            description=args.description,
            assigned_agent=args.assignee or "unassigned",
            initial_status=args.status or "pending"
        )
        print(f"[CLI] 任務創建成功: {task_id}")
    except Exception as e:
        print(f"[CLI] 任務創建失敗: {e}")

def update_task(args):
    """更新任務狀態"""
    print(f"[CLI] 更新任務 {args.task_id} 狀態為 '{args.status}'...")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool("mcp_memory_system")
    if not memory_system or not memory_system.initialize():
        print("[CLI] 無法訪問記憶系統")
        return
    
    task_manager = TaskManager(memory_system)
    
    success = task_manager.update_task_status(args.task_id, args.status)
    if success:
        print(f"[CLI] 任務狀態更新成功")
    else:
        print(f"[CLI] 任務狀態更新失敗")

def assign_task(args):
    """分配任務"""
    print(f"[CLI] 分配任務 {args.task_id} 給 '{args.assignee}'...")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取記憶系統和任務管理器
    memory_system = toolbox.get_tool("mcp_memory_system")
    if not memory_system or not memory_system.initialize():
        print("[CLI] 無法訪問記憶系統")
        return
    
    task_manager = TaskManager(memory_system)
    
    success = task_manager.assign_task(args.task_id, args.assignee)
    if success:
        print(f"[CLI] 任務分配成功")
    else:
        print(f"[CLI] 任務分配失敗")

def main():
    """主函數"""
    parser = argparse.ArgumentParser(
        description="MCP CLI: 整合用戶查詢、命令與監控的命令行界面",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  mcp-cli status                          # 查看專案整體狀態
  mcp-cli status -v                       # 查看詳細狀態
  mcp-cli tasks                           # 列出所有任務
  mcp-cli tasks --status pending          # 列出待處理任務
  mcp-cli tasks --assignee Developer_Agent # 列出分配給 Developer_Agent 的任務
  mcp-cli create-task "實現用戶認證模組"    # 創建新任務
  mcp-cli update-task task_12345 --status completed # 更新任務狀態
  mcp-cli assign-task task_12345 --assignee QA_Agent # 分配任務
        """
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

if __name__ == "__main__":
    main()