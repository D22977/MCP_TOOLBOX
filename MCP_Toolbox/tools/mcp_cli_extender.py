#!/usr/bin/env python3
"""
擴展 MCP CLI 功能腳本 (標準工具實現)
為 mcp-cli.py 添加調用工具和與 Qwen CLI 交互的功能。
"""

import sys
import argparse
import json
import subprocess
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent / "MCP_Toolbox"
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from setup import register_all_tools

class MCPCLIExtender(MCPStandardTool):
    """MCP CLI Extender，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "MCP CLI Extender", description: str = "擴展 MCP CLI 功能，添加調用工具和與 Qwen CLI 交互的功能", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：擴展 MCP CLI。
        
        參數:
            task (str): 要執行的任務，可以是 'call-tool' 或 'interact-with-qwen'。
            params (dict, optional): 執行參數。
                - 對於 'call-tool': 
                    - 'tool_id' (str): 工具 ID
                    - 'task' (str): 要執行的任務描述
                    - 'params' (list): 工具參數列表 (格式: ["key1=value1", "key2=value2"])
                - 對於 'interact-with-qwen':
                    - 'qwen_args' (list): 傳遞給 Qwen CLI 的參數列表
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            if task == "call-tool":
                return self._call_tool(params)
            elif task == "interact-with-qwen":
                return self._interact_with_qwen_cli(params)
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            error_msg = f"擴展 MCP CLI 時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _call_tool(self, params: dict) -> dict:
        """調用已註冊的工具"""
        tool_id = (params or {}).get('tool_id')
        task = (params or {}).get('task')
        tool_params = (params or {}).get('params', [])
        
        if not tool_id:
            return {"success": False, "error": "缺少 tool_id 參數"}
        if not task:
            return {"success": False, "error": "缺少 task 參數"}
            
        print(f"[TOOL] 調用工具: {tool_id}...")
        
        # 初始化工具箱
        toolbox = register_all_tools()
        
        # 獲取工具實例
        tool = toolbox.get_tool(tool_id)
        if not tool:
            return {"success": False, "error": f"錯誤: 找不到工具 '{tool_id}'"}
        
        if not tool.initialized and not tool.initialize():
            return {"success": False, "error": f"錯誤: 工具 '{tool_id}' 初始化失敗"}
        
        try:
            # 解析參數
            parsed_params = {}
            if tool_params:
                for param in tool_params:
                    if '=' in param:
                        key, value = param.split('=', 1)
                        # 嘗試將值解析為 JSON，失敗則視為字符串
                        try:
                            parsed_params[key] = json.loads(value)
                        except json.JSONDecodeError:
                            parsed_params[key] = value
                    else:
                        print(f"[TOOL] 警告: 參數 '{param}' 格式不正確，應為 key=value")
            
            print(f"[TOOL] 調用工具 '{tool_id}'，任務: {task}，參數: {parsed_params}")
            
            # 調用工具的 execute 方法
            result = tool.execute(task, parsed_params)
            
            print(f"[TOOL] 工具 '{tool_id}' 調用結果:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            return {
                "success": True,
                "data": {
                    "tool_id": tool_id,
                    "result": result
                }
            }
            
        except Exception as e:
            error_msg = f"調用工具 '{tool_id}' 時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _interact_with_qwen_cli(self, params: dict) -> dict:
        """與 Qwen CLI 交互"""
        qwen_args = (params or {}).get('qwen_args', [])
        
        print("[TOOL] 與 Qwen CLI 交互...")
        
        qwen_command = ["qwen"]
        
        # 添加 Qwen CLI 的參數
        if qwen_args:
            qwen_command.extend(qwen_args)
        
        try:
            print(f"[TOOL] 執行命令: {' '.join(qwen_command)}")
            # 執行 Qwen CLI 命令並將輸出返回
            result = subprocess.run(qwen_command, capture_output=True, text=True, check=True)
            
            output = {
                "stdout": result.stdout,
            }
            if result.stderr:
                output["stderr"] = result.stderr
                
            print("[TOOL] Qwen CLI 輸出:")
            print(result.stdout)
            if result.stderr:
                print("[TOOL] Qwen CLI 錯誤輸出:")
                print(result.stderr)
                
            return {
                "success": True,
                "data": output
            }
        except subprocess.CalledProcessError as e:
            error_output = {
                "returncode": e.returncode,
                "stdout": e.output
            }
            if e.stderr:
                error_output["stderr"] = e.stderr
                
            error_msg = f"Qwen CLI 執行失敗 (退出碼 {e.returncode})"
            print(f"[TOOL] {error_msg}")
            print(e.output)
            if e.stderr:
                print(e.stderr)
                
            return {
                "success": False,
                "error": error_msg,
                "data": error_output
            }
        except FileNotFoundError:
            error_msg = "錯誤: 找不到 'qwen' 命令。請確保 Qwen CLI 已正確安裝並在 PATH 中。"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
mcp_cli_extender = MCPCLIExtender()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    extender = MCPCLIExtender()
    if extender.initialize():
        # 測試調用工具
        result = extender.execute("call-tool", {
            "tool_id": "bmad_service_manager",
            "task": "status"
        })
        print("調用工具測試結果:", result)
        
        # 測試與 Qwen CLI 交互
        # result = extender.execute("interact-with-qwen", {
        #     "qwen_args": ["--help"]
        # })
        # print("與 Qwen CLI 交互測試結果:", result)
    else:
        print("工具初始化失敗")