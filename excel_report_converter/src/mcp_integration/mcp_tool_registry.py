#!/usr/bin/env python3
"""
MCP 工具註冊表
管理所有 MCP 工具的註冊和調用，包括 Context7 工具 和外部 MCP servers
"""

import sys
import os
from typing import Dict, List, Any
from datetime import datetime
from pathlib import Path

# 添加路徑
sys.path.append('.')
sys.path.append('src')

from mcp_integration.context7_service import Context7Service
from mcp_integration.external_mcp_registry import ExternalMCPRegistry

class MCPToolRegistry:
    """MCP 工具註冊表"""
    
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.context7_service = None
        self.tool_usage_stats: Dict[str, Any] = {}
        self.external_registry = ExternalMCPRegistry()
        
        # 初始化服務
        self._initialize_services()
        
        # 註冊工具
        self._register_all_tools()
    
    def _initialize_services(self):
        """初始化所有服務"""
        try:
            self.context7_service = Context7Service()
            print("✅ Context7 服務已初始化")
        except Exception as e:
            print(f"⚠️ Context7 服務初始化失敗: {e}")
            self.context7_service = None
    
    def _register_all_tools(self):
        """註冊所有 MCP 工具"""
        self._register_context7_tools()
        self._register_enhanced_excel_tools()
        self._register_external_servers_tools()
        print(f"✅ 已註冊 {len(self.tools)} 個 MCP 工具")
    
    def _register_context7_tools(self):
        if not self.context7_service:
            print("⚠️ Context7 服務不可用，跳過工具註冊")
            return
        # 省略：與原先相同的 Context7 工具註冊內容
        self.tools["get_project_overview"] = {
            "name": "get_project_overview",
            "description": "獲取項目整體概覽",
            "parameters": {},
            "handler": self._handle_get_project_overview,
            "service": "context7"
        }
    
    def _register_enhanced_excel_tools(self):
        self.tools["get_context7_documentation"] = {
            "name": "get_context7_documentation",
            "description": "獲取 Excel 處理相關的 Context7 文檔",
            "parameters": {"component": {"type": "string"}},
            "handler": self._handle_get_context7_documentation,
            "service": "enhanced-excel"
        }
    
    def _register_external_servers_tools(self):
        """將外部 MCP server 作為『可啟用的遠端工具』註冊"""
        servers = self.external_registry.list_servers(only_enabled=False)
        for s in servers:
            tool_name = f"ext_{s['id']}"
            self.tools[tool_name] = {
                "name": tool_name,
                "description": f"External MCP server: {s['name']} ({s['repo_url']})",
                "parameters": {
                    "action": {"type": "string", "enum": ["info", "enable", "disable"], "default": "info"}
                },
                "handler": self._make_external_server_handler(s['id']),
                "service": "external-mcp",
                "enabled": bool(s.get('enabled'))
            }
    
    def _make_external_server_handler(self, server_id: str):
        def handler(arguments: Dict[str, Any]) -> Dict[str, Any]:
            action = arguments.get("action", "info")
            server = self.external_registry.get_server(server_id)
            if not server:
                return {"error": f"Server {server_id} not found"}
            if action == "info":
                return {"success": True, "server": server}
            if action in ("enable", "disable"):
                self.external_registry.enable(server_id, action == "enable")
                return {"success": True, "server": self.external_registry.get_server(server_id)}
            return {"error": f"Unknown action: {action}"}
        return handler
    
    # 簡略的處理器（示例）
    def _handle_get_project_overview(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        return {"success": True, "overview": {"status": "ok"}}
    
    def _handle_get_context7_documentation(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        component = arguments.get("component")
        if not component:
            return {"error": "缺少 component 參數"}
        return {"success": True, "component": component}

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name not in self.tools:
            return {"error": f"未知工具: {tool_name}"}
        return self.tools[tool_name]["handler"](arguments)

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": cfg["name"],
                "description": cfg["description"],
                "service": cfg.get("service", "unknown"),
                "parameters": cfg.get("parameters", {}),
                "enabled": cfg.get("enabled", True)
            }
            for cfg in self.tools.values()
        ]

    def get_tool_stats(self) -> Dict[str, Any]:
        return {
            "total_tools": len(self.tools),
            "services": list({cfg.get("service", "unknown") for cfg in self.tools.values()}),
            "external_tools": [name for name, cfg in self.tools.items() if cfg.get("service") == "external-mcp"]
        }

if __name__ == '__main__':
    reg = MCPToolRegistry()
    print("📊 可用工具:")
    for t in reg.list_tools():
        print(f" - {t['name']} [{t['service']}] enabled={t.get('enabled')}")
