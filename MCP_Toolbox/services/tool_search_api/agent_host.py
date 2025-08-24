#!/usr/bin/env python3
"""
更新版 AgentHost 實現
基於 PROJECT_SUMMARY.md 中的描述，實現 AgentHost 類別以提供強大的 LLM 代理能力。
此版本移除了對 MCPStandardTool 的依賴，使其更易於獨立使用。
"""

from typing import Any, Dict, List, Optional
import json
import os

class AgentHost:
    """AgentHost: 強大的 LLM 代理核心"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化 AgentHost
        :param config: 配置參數
        """
        self.config = config or {}
        self.api_key = self.config.get("api_key") or os.getenv("GOOGLE_API_KEY")
        self.tools_registry_path = self.config.get("tools_registry_path", "data/project_tools_registry.json")
        print("[AGENT_HOST] AgentHost 初始化完成")
    
    def search_tools(self, query: str) -> List[Dict[str, Any]]:
        """
        根據查詢語句搜尋合適的工具
        :param query: 自然語言查詢
        :return: 工具列表
        """
        print(f"[AGENT_HOST] 搜尋工具: {query}")
        
        # 讀取工具註冊表
        try:
            # 構建完整的註冊表路徑
            if not os.path.isabs(self.tools_registry_path):
                # 如果是相對路徑，則基於當前工作目錄
                full_path = os.path.join(os.getcwd(), self.tools_registry_path)
            else:
                full_path = self.tools_registry_path
                
            print(f"[AGENT_HOST] 讀取工具註冊表: {full_path}")
            
            with open(full_path, 'r', encoding='utf-8') as f:
                registry_data = json.load(f)
                tools = registry_data.get("tools", [])
        except Exception as e:
            print(f"[AGENT_HOST] 讀取工具註冊表失敗: {e}")
            return []
        
        # 簡單的關鍵字匹配（未來可改為使用 LLM 進行語意匹配）
        matched_tools = []
        query_lower = query.lower()
        for tool in tools:
            # 檢查工具名稱、描述是否匹配查詢
            if (query_lower in tool.get("name", "").lower() or 
                query_lower in tool.get("description", "").lower()):
                matched_tools.append(tool)
        
        print(f"[AGENT_HOST] 找到 {len(matched_tools)} 個匹配的工具")
        return matched_tools
    
    def execute_tool(self, tool_info: Dict[str, Any], params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行指定的工具
        :param tool_info: 工具信息（來自註冊表）
        :param params: 執行參數
        :return: 執行結果
        """
        print(f"[AGENT_HOST] 執行工具: {tool_info.get('name')}")
        
        # 這是一個簡化的實現
        # 實際實現中需要根據 tool_info 中的 runtime 和 path 來執行對應的工具
        # 例如，對於 Python 工具，可以動態導入並執行
        # 對於外部服務，可以發送 HTTP 請求
        
        # 模擬執行結果
        return {
            "success": True,
            "tool": tool_info.get("name"),
            "result": f"模擬執行結果 for {tool_info.get('name')}",
            "params": params or {}
        }
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        處理自然語言查詢
        :param query: 自然語言查詢
        :return: 處理結果
        """
        print(f"[AGENT_HOST] 處理查詢: {query}")
        
        # 1. 搜尋匹配的工具
        matched_tools = self.search_tools(query)
        
        if not matched_tools:
            return {
                "success": False,
                "error": "未找到匹配的工具",
                "query": query
            }
        
        # 2. 執行工具（這裡簡化為只執行第一個匹配的工具）
        # 在實際實現中，可能需要更複雜的工具選擇和規劃邏輯
        tool_to_execute = matched_tools[0]
        execution_result = self.execute_tool(tool_to_execute)
        
        return {
            "success": True,
            "query": query,
            "matched_tools": [t.get("name") for t in matched_tools],
            "execution_result": execution_result
        }

# 為了兼容舊的導入方式
agent_host = AgentHost()