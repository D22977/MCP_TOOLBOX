#!/usr/bin/env python3
"""
創建 .qwen 目錄和基本配置文件 (標準工具實現)
"""

import os
import sys
from pathlib import Path
import json

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class QwenConfigCreator(MCPStandardTool):
    """Qwen Config Creator，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Qwen Config Creator", description: str = "創建 .qwen 目錄和基本配置文件", config: dict = None):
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
        執行工具的主要功能：創建 .qwen 配置。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 創建 .qwen 目錄
            current_dir = Path(__file__).resolve().parent.parent.parent
            qwen_dir = current_dir / ".qwen"
            qwen_dir.mkdir(exist_ok=True)
            
            print(f"[TOOL] 創建目錄: {qwen_dir}")
            
            # 創建基本的 settings.json 配置文件
            settings = {
                "cli": {
                    "debug": True,
                    "logLevel": "info"
                },
                "plugins": [
                    {
                        "name": "bmad-mcp-plugin",
                        "path": "./bmad-mcp-plugin",
                        "enabled": True
                    }
                ],
                "agents": [
                    {
                        "id": "bmad-api-service",
                        "name": "BMAD API Service",
                        "description": "A RESTful API wrapper for the BMAD-METHOD framework",
                        "path": "./bmad-api-service",
                        "entrypoint": "server.js",
                        "runtime": "nodejs",
                        "port": 3000,
                        "status_endpoint": "/status",
                        "enabled": True
                    }
                ]
            }
            
            settings_file = qwen_dir / "settings.json"
            with open(settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            
            print(f"[TOOL] 創建配置文件: {settings_file}")
            
            # 創建空的 log 文件
            log_file = qwen_dir / "qwen.log"
            log_file.touch()
            print(f"[TOOL] 創建日誌文件: {log_file}")
            
            return {
                "success": True,
                "message": ".qwen 目錄和基本配置文件創建完成!",
                "data": {
                    "qwen_dir": str(qwen_dir),
                    "settings_file": str(settings_file),
                    "log_file": str(log_file)
                }
            }
                
        except Exception as e:
            error_msg = f"創建 .qwen 配置時發生錯誤: {e}"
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
qwen_config_creator = QwenConfigCreator()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    creator = QwenConfigCreator()
    if creator.initialize():
        result = creator.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")