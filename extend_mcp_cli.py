#!/usr/bin/env python3
"""
擴展 MCP CLI 功能腳本
為 mcp-cli.py 添加調用工具和與 Qwen CLI 交互的功能。
此版本添加了對 BMAD Service Manager 的支持。
"""

import sys
import argparse
import json
import subprocess
import os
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

def call_tool(args):
    """調用已註冊的工具"""
    print(f"[CLI] 調用工具: {args.tool_id}...")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取工具實例
    tool = toolbox.get_tool(args.tool_id)
    if not tool:
        print(f"[CLI] 錯誤: 找不到工具 '{args.tool_id}'")
        return
    
    if not tool.initialized and not tool.initialize():
        print(f"[CLI] 錯誤: 工具 '{args.tool_id}' 初始化失敗")
        return
    
    try:
        # 解析參數
        params = {}
        if args.params:
            for param in args.params:
                if '=' in param:
                    key, value = param.split('=', 1)
                    # 嘗試將值解析為 JSON，失敗則視為字符串
                    try:
                        params[key] = json.loads(value)
                    except json.JSONDecodeError:
                        params[key] = value
                else:
                    print(f"[CLI] 警告: 參數 '{param}' 格式不正確，應為 key=value")
        
        print(f"[CLI] 調用工具 '{args.tool_id}'，任務: {args.task}，參數: {params}")
        
        # 調用工具的 execute 方法
        result = tool.execute(args.task, params)
        
        print(f"[CLI] 工具 '{args.tool_id}' 調用結果:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"[CLI] 調用工具 '{args.tool_id}' 時發生錯誤: {e}")

def interact_with_qwen_cli(args):
    """與 Qwen CLI 交互"""
    print("[CLI] 與 Qwen CLI 交互...")
    
    qwen_command = ["qwen"]
    
    # 添加 Qwen CLI 的參數
    if args.qwen_args:
        qwen_command.extend(args.qwen_args)
    
    try:
        print(f"[CLI] 執行命令: {' '.join(qwen_command)}")
        # 執行 Qwen CLI 命令並將輸出返回
        result = subprocess.run(qwen_command, capture_output=True, text=True, check=True)
        print("[CLI] Qwen CLI 輸出:")
        print(result.stdout)
        if result.stderr:
            print("[CLI] Qwen CLI 錯誤輸出:")
            print(result.stderr)
    except subprocess.CalledProcessError as e:
        print(f"[CLI] Qwen CLI 執行失敗 (退出碼 {e.returncode}):")
        print(e.output)
        if e.stderr:
            print(e.stderr)
    except FileNotFoundError:
        print("[CLI] 錯誤: 找不到 'qwen' 命令。請確保 Qwen CLI 已正確安裝並在 PATH 中。")

def main():
    """主函數"""
    # 原有的 mcp-cli.py 代碼...
    # (這裡為了簡潔省略，實際應用中應該包含完整的 mcp-cli.py 代碼)
    
    # 為了演示，我們只實現新增的功能
    parser = argparse.ArgumentParser(
        description="擴展的 MCP CLI: 整合工具調用和 Qwen CLI 交互",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # 創建子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # call-tool 命令
    call_tool_parser = subparsers.add_parser('call-tool', help='調用已註冊的工具')
    call_tool_parser.add_argument('tool_id', help='工具 ID')
    call_tool_parser.add_argument('task', help='要執行的任務描述')
    call_tool_parser.add_argument('--params', nargs='*', help='工具參數 (格式: key1=value1 key2=value2)')
    call_tool_parser.set_defaults(func=call_tool)
    
    # interact-with-qwen 命令
    qwen_parser = subparsers.add_parser('interact-with-qwen', help='與 Qwen CLI 交互')
    qwen_parser.add_argument('qwen_args', nargs=argparse.REMAINDER, help='傳遞給 Qwen CLI 的參數')
    qwen_parser.set_defaults(func=interact_with_qwen_cli)
    
    # 解析命令行參數
    args = parser.parse_args()
    
    # 執行對應的函數
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()