#!/usr/bin/env python3
"""
MCP API 測試工具
提供 REST API 測試、文檔生成和 API 管理功能
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional
import aiohttp
import sys
from pathlib import Path

# 確保能找到 MCP 模組
try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, ServerCapabilities, ToolsCapability
except ImportError as e:
    print(f"MCP 導入錯誤: {e}", file=sys.stderr)
    sys.exit(1)

# 建立伺服器
server = Server("mcp-api-tester")

class APITester:
    """API 測試器"""
    
    def __init__(self):
        self.test_history = []
        self.api_collections = {}
    
    async def test_api(self, method: str, url: str, headers: Dict = None, 
                      data: Any = None, timeout: int = 30) -> Dict[str, Any]:
        """測試 API 端點"""
        if headers is None:
            headers = {}
        
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,
                    json=data if data else None,
                    timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    
                    response_time = time.time() - start_time
                    response_text = await response.text()
                    
                    # 嘗試解析 JSON
                    try:
                        response_data = json.loads(response_text)
                    except:
                        response_data = response_text
                    
                    result = {
                        "status": "success",
                        "method": method.upper(),
                        "url": url,
                        "status_code": response.status,
                        "response_time": round(response_time, 3),
                        "headers": dict(response.headers),
                        "data": response_data,
                        "request_headers": headers,
                        "request_data": data,
                        "timestamp": time.time()
                    }
                    
                    self.test_history.append(result)
                    return result
                    
        except Exception as e:
            error_result = {
                "status": "error",
                "method": method.upper(),
                "url": url,
                "error": str(e),
                "response_time": time.time() - start_time,
                "request_headers": headers,
                "request_data": data,
                "timestamp": time.time()
            }
            
            self.test_history.append(error_result)
            return error_result
    
    def generate_api_docs(self, collection_name: str) -> str:
        """生成 API 文檔"""
        if collection_name not in self.api_collections:
            return f"API 集合 '{collection_name}' 不存在"
        
        collection = self.api_collections[collection_name]
        
        docs = f"# {collection['name']} API 文檔\n\n"
        docs += f"**描述**: {collection.get('description', 'N/A')}\n"
        docs += f"**基礎 URL**: {collection.get('base_url', 'N/A')}\n\n"
        
        for endpoint in collection.get('endpoints', []):
            docs += f"## {endpoint['method']} {endpoint['path']}\n\n"
            docs += f"**描述**: {endpoint.get('description', 'N/A')}\n\n"
            
            if endpoint.get('parameters'):
                docs += "### 參數\n\n"
                for param in endpoint['parameters']:
                    docs += f"- **{param['name']}** ({param['type']}): {param.get('description', 'N/A')}\n"
                docs += "\n"
            
            if endpoint.get('example_request'):
                docs += "### 請求範例\n\n"
                docs += f"```json\n{json.dumps(endpoint['example_request'], indent=2, ensure_ascii=False)}\n```\n\n"
            
            if endpoint.get('example_response'):
                docs += "### 回應範例\n\n"
                docs += f"```json\n{json.dumps(endpoint['example_response'], indent=2, ensure_ascii=False)}\n```\n\n"
        
        return docs
    
    def get_test_report(self, limit: int = 10) -> Dict[str, Any]:
        """獲取測試報告"""
        recent_tests = self.test_history[-limit:] if self.test_history else []
        
        success_count = sum(1 for test in recent_tests if test['status'] == 'success')
        error_count = len(recent_tests) - success_count
        
        avg_response_time = 0
        if recent_tests:
            total_time = sum(test.get('response_time', 0) for test in recent_tests)
            avg_response_time = round(total_time / len(recent_tests), 3)
        
        return {
            "total_tests": len(self.test_history),
            "recent_tests": len(recent_tests),
            "success_rate": round(success_count / len(recent_tests) * 100, 2) if recent_tests else 0,
            "success_count": success_count,
            "error_count": error_count,
            "avg_response_time": avg_response_time,
            "recent_results": recent_tests
        }

# 全域 API 測試器實例
api_tester = APITester()

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="test_api",
            description="測試 REST API 端點",
            inputSchema={
                "type": "object",
                "properties": {
                    "method": {
                        "type": "string",
                        "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"],
                        "description": "HTTP 方法"
                    },
                    "url": {
                        "type": "string",
                        "description": "API URL"
                    },
                    "headers": {
                        "type": "object",
                        "description": "請求標頭",
                        "default": {}
                    },
                    "data": {
                        "type": "object",
                        "description": "請求資料 (JSON)",
                        "default": None
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "超時時間 (秒)",
                        "default": 30
                    }
                },
                "required": ["method", "url"]
            }
        ),
        Tool(
            name="create_api_collection",
            description="創建 API 集合",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "集合名稱"},
                    "description": {"type": "string", "description": "集合描述"},
                    "base_url": {"type": "string", "description": "基礎 URL"},
                    "endpoints": {
                        "type": "array",
                        "description": "API 端點列表",
                        "items": {
                            "type": "object",
                            "properties": {
                                "method": {"type": "string"},
                                "path": {"type": "string"},
                                "description": {"type": "string"},
                                "parameters": {"type": "array"},
                                "example_request": {"type": "object"},
                                "example_response": {"type": "object"}
                            }
                        }
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="generate_api_docs",
            description="生成 API 文檔",
            inputSchema={
                "type": "object",
                "properties": {
                    "collection_name": {
                        "type": "string",
                        "description": "API 集合名稱"
                    }
                },
                "required": ["collection_name"]
            }
        ),
        Tool(
            name="get_test_report",
            description="獲取 API 測試報告",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "最近測試數量限制",
                        "default": 10
                    }
                }
            }
        ),
        Tool(
            name="batch_test_apis",
            description="批次測試多個 API",
            inputSchema={
                "type": "object",
                "properties": {
                    "tests": {
                        "type": "array",
                        "description": "測試列表",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "method": {"type": "string"},
                                "url": {"type": "string"},
                                "headers": {"type": "object"},
                                "data": {"type": "object"}
                            }
                        }
                    }
                },
                "required": ["tests"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    try:
        if name == "test_api":
            result = await api_tester.test_api(
                method=arguments["method"],
                url=arguments["url"],
                headers=arguments.get("headers", {}),
                data=arguments.get("data"),
                timeout=arguments.get("timeout", 30)
            )
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, ensure_ascii=False)
            )]
        
        elif name == "create_api_collection":
            collection_name = arguments["name"]
            api_tester.api_collections[collection_name] = arguments
            
            return [TextContent(
                type="text",
                text=json.dumps({
                    "status": "success",
                    "message": f"API 集合 '{collection_name}' 創建成功",
                    "collection": arguments
                }, indent=2, ensure_ascii=False)
            )]
        
        elif name == "generate_api_docs":
            docs = api_tester.generate_api_docs(arguments["collection_name"])
            
            return [TextContent(
                type="text",
                text=docs
            )]
        
        elif name == "get_test_report":
            report = api_tester.get_test_report(arguments.get("limit", 10))
            
            return [TextContent(
                type="text",
                text=json.dumps(report, indent=2, ensure_ascii=False)
            )]
        
        elif name == "batch_test_apis":
            results = []
            for test in arguments["tests"]:
                result = await api_tester.test_api(
                    method=test["method"],
                    url=test["url"],
                    headers=test.get("headers", {}),
                    data=test.get("data")
                )
                result["test_name"] = test.get("name", "未命名測試")
                results.append(result)
            
            return [TextContent(
                type="text",
                text=json.dumps({
                    "batch_results": results,
                    "total_tests": len(results),
                    "success_count": sum(1 for r in results if r["status"] == "success")
                }, indent=2, ensure_ascii=False)
            )]
        
        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"工具執行錯誤: {str(e)}")]

async def main():
    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="mcp-api-tester",
                    server_version="1.0.0",
                    capabilities=ServerCapabilities(
                        tools=ToolsCapability(listChanged=False)
                    )
                )
            )
    except Exception as e:
        print(f"伺服器啟動錯誤: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())