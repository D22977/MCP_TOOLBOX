#!/usr/bin/env python3
"""
MCP工具模板
用於創建符合MCP協議的工具
"""

from typing import Dict, Any, Optional
import json

class MCPToolTemplate:
    """MCP工具模板基類"""
    
    def __init__(self, tool_name: str, version: str = "1.0.0"):
        self.tool_name = tool_name
        self.version = version
        self.mcp_compatible = True
    
    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """執行工具功能"""
        result = {
            "success": False,
            "tool_name": self.tool_name,
            "version": self.version,
            "output": None,
            "error": None
        }
        
        try:
            # 在這裡實現具體功能
            output = self._process(parameters)
            result["success"] = True
            result["output"] = output
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def _process(self, parameters: Dict[str, Any]) -> Any:
        """子類需要實現的處理邏輯"""
        raise NotImplementedError("子類必須實現_process方法")
    
    def get_mcp_schema(self) -> Dict[str, Any]:
        """獲取MCP工具模式定義"""
        return {
            "name": self.tool_name,
            "version": self.version,
            "description": "MCP工具模板",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": []
            },
            "mcp_compatible": True
        }

# 使用示例
class ExampleTool(MCPToolTemplate):
    """示例工具"""
    
    def __init__(self):
        super().__init__("example_tool", "1.0.0")
    
    def _process(self, parameters: Dict[str, Any]) -> Any:
        return {"message": "Hello from MCP tool!", "parameters": parameters}

if __name__ == "__main__":
    tool = ExampleTool()
    result = tool.execute({"test": "data"})
    print(json.dumps(result, indent=2, ensure_ascii=False))
