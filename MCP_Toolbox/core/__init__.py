#!/usr/bin/env python3
"""
MCP 工具箱核心管理器
統一管理所有 MCP 工具，遵循標準工具接口。
"""

import sys
import os
from typing import Any, Dict, List, Optional

# 添加工具目錄到路徑
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'tools'))

# 導入標準工具接口
try:
    from core.mcp_standard_tool import MCPStandardTool
    STANDARD_TOOL_INTERFACE_AVAILABLE = True
except ImportError:
    # 如果標準接口不可用，則使用通用對象
    MCPStandardTool = object
    STANDARD_TOOL_INTERFACE_AVAILABLE = False
    print("[MCP] 警告: 未找到 MCPStandardTool 接口，將使用通用對象。")

class MCPToolboxManager:
    """MCP 工具箱管理器"""
    
    def __init__(self):
        self.tools: Dict[str, Any] = {}
        self.initialized = True
        print("[MCP] MCP 工具箱管理器已啟動")
        
        # 自動註冊內建工具
        self._register_builtin_tools()
    
    def _register_builtin_tools(self):
        """註冊內建工具"""
        try:
            # 動態導入工具模組
            from tools.database_manager import DatabaseManager
            from tools.excel_processor import ExcelProcessor
            from tools.mcp_memory_system import MCPMemorySystem
            from tools.template_engine import TemplateEngine
            from tools.ollama_mcp import OllamaMCP
            
            # 註冊工具
            self.register_tool("database", DatabaseManager())
            self.register_tool("excel", ExcelProcessor())
            self.register_tool("memory", MCPMemorySystem())
            self.register_tool("template", TemplateEngine())
            self.register_tool("ollama", OllamaMCP())
            
            print("[MCP] 內建工具註冊完成")
        except ImportError as e:
            print(f"[MCP] 部分工具導入失敗: {e}")
        except Exception as e:
            print(f"[MCP] 工具註冊過程中發生錯誤: {e}")
    
    def register_tool(self, tool_id: str, tool_instance: Any) -> bool:
        """
        註冊一個工具實例。
        
        參數:
            tool_id (str): 工具的唯一識別符。
            tool_instance (object): 工具的實例對象。
            
        返回:
            bool: 註冊成功返回 True，否則返回 False。
        """
        if not isinstance(tool_id, str) or not tool_id:
            print(f"[MCP] 註冊失敗: tool_id 必須是非空字串。")
            return False
            
        if tool_instance is None:
            print(f"[MCP] 註冊失敗: tool_instance 不能為 None。")
            return False

        # 如果標準接口可用，則進行檢查
        if STANDARD_TOOL_INTERFACE_AVAILABLE and not isinstance(tool_instance, MCPStandardTool):
            print(f"[MCP] 警告: 工具 '{tool_id}' 未實現標準接口 MCPStandardTool。")

        self.tools[tool_id] = tool_instance
        print(f"[MCP] 工具已註冊: {tool_id}")
        return True
    
    def get_tool(self, tool_id: str) -> Any:
        """
        根據工具 ID 獲取工具實例。
        
        參數:
            tool_id (str): 工具的唯一識別符。
            
        返回:
            object | None: 工具實例，如果未找到則返回 None。
        """
        return self.tools.get(tool_id)
    
    def list_tools(self) -> List[str]:
        """
        列出所有已註冊的工具 ID。
        
        返回:
            list[str]: 已註冊工具的 ID 列表。
        """
        return list(self.tools.keys())
        
    def unregister_tool(self, tool_id: str) -> bool:
        """
        取消註冊一個工具。
        
        參數:
            tool_id (str): 工具的唯一識別符。
            
        返回:
            bool: 取消註冊成功返回 True，否則返回 False。
        """
        if tool_id in self.tools:
            # 嘗試調用工具的 cleanup 方法
            tool = self.tools[tool_id]
            if STANDARD_TOOL_INTERFACE_AVAILABLE and isinstance(tool, MCPStandardTool):
                try:
                    tool.cleanup()
                except Exception as e:
                    print(f"[MCP] 調用工具 '{tool_id}' 的 cleanup 方法時出錯: {e}")
            
            del self.tools[tool_id]
            print(f"[MCP] 工具已取消註冊: {tool_id}")
            return True
        else:
            print(f"[MCP] 取消註冊失敗: 未找到工具 '{tool_id}'")
            return False
    
    def list_available_tools(self) -> Dict[str, str]:
        """
        列出所有可用的工具及其描述。
        
        返回:
            dict: 工具 ID 到描述的映射。
        """
        return {
            "database": "資料庫管理工具",
            "excel": "Excel處理工具",
            "memory": "記憶系統工具",
            "template": "模板引擎工具",
            "ollama": "Ollama LLM集成工具"
        }

# 全局工具箱實例
toolbox_manager = MCPToolboxManager()