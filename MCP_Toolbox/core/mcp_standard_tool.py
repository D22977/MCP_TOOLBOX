#!/usr/bin/env python3
"""
MCP 標準工具基類
為所有 MCP 工具提供統一的接口和生命週期管理。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class MCPStandardTool(ABC):
    """
    MCP 標準工具接口 (抽象基類)。
    所有工具都應繼承此基類。
    """

    def __init__(self, name: str, description: str = "", config: Optional[Dict[str, Any]] = None):
        """
        初始化工具。
        
        參數:
            name (str): 工具的名稱。
            description (str, optional): 工具的描述。預設為 ""。
            config (dict, optional): 工具的配置參數。預設為 None。
        """
        self.name = name
        self.description = description
        self.config = config or {}
        self.initialized = False
        print(f"[MCPStandardTool] 工具 '{self.name}' 已創建")

    @abstractmethod
    def initialize(self) -> bool:
        """
        初始化工具的內部資源或連接。
        這在工具註冊後、首次使用前調用。
        
        返回:
            bool: 初始化成功返回 True，否則返回 False。
        """
        pass

    @abstractmethod
    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行工具的主要功能。
        
        參數:
            task (str): 要執行的任務描述。
            params (dict, optional): 執行任務所需的參數。預設為 None。
            
        返回:
            dict: 執行結果，通常包含 'success' (bool), 'data' (Any), 'error' (str, optional) 等鍵。
        """
        pass

    @abstractmethod
    def cleanup(self) -> bool:
        """
        清理工具佔用的資源或連接。
        這在工具被取消註冊或應用程式關閉前調用。
        
        返回:
            bool: 清理成功返回 True，否則返回 False。
        """
        pass

    def get_info(self) -> Dict[str, Any]:
        """
        獲取工具的基本資訊。
        
        返回:
            dict: 包含工具名稱、描述、配置等資訊的字典。
        """
        return {
            "name": self.name,
            "description": self.description,
            "config": self.config,
            "initialized": self.initialized
        }

    def log_action(self, action: str, details: Optional[str] = None):
        """
        記錄工具的操作日誌到記憶系統。
        這是一個輔助方法，用於強制執行記憶系統憲法中的規則。
        
        參數:
            action (str): 操作類型 (e.g., 'execute_start', 'execute_end', 'error')。
            details (str, optional): 操作的詳細信息。
        """
        # 這個方法的實現會依賴於全局的記憶系統實例
        # 這裡只提供接口定義
        pass