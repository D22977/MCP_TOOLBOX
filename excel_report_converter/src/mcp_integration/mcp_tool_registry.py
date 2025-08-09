#!/usr/bin/env python3
"""
MCP 工具註冊表
管理所有 MCP 工具的註冊和調用，包括 Context7 工具
"""

import sys
import os
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from pathlib import Path

# 添加路徑
sys.path.append('.')
sys.path.append('src')

from mcp_integration.context7_service import Context7Service

class MCPToolRegistry:
    """MCP 工具註冊表"""
    
    def __init__(self):
        self.tools = {}
        self.context7_service = None
        self.tool_usage_stats = {}
        
        # 初始化服務
        self._initialize_services()
        
        # 註冊工具
        self._register_all_tools()
    
    def _initialize_services(self):
        """初始化所有服務"""
        try:
            # 初始化 Context7 服務
            self.context7_service = Context7Service()
            print("✅ Context7 服務已初始化")
        except Exception as e:
            print(f"⚠️ Context7 服務初始化失敗: {e}")
            self.context7_service = None
    
    def _register_all_tools(self):
        """註冊所有 MCP 工具"""
        # 註冊 Context7 工具
        self._register_context7_tools()
        
        # 註冊增強版 Excel 工具
        self._register_enhanced_excel_tools()
        
        print(f"✅ 已註冊 {len(self.tools)} 個 MCP 工具")
    
    def _register_context7_tools(self):
        """註冊 Context7 相關工具"""
        if not self.context7_service:
            print("⚠️ Context7 服務不可用，跳過工具註冊")
            return
        
        # 獲取代碼文檔工具
        self.tools["get_documentation"] = {
            "name": "get_documentation",
            "description": "獲取指定文件的代碼文檔",
            "parameters": {
                "file_path": {
                    "type": "string",
                    "description": "要獲取文檔的文件路徑"
                }
            },
            "handler": self._handle_get_documentation,
            "service": "context7"
        }
        
        # 分析代碼結構工具
        self.tools["analyze_code"] = {
            "name": "analyze_code",
            "description": "分析代碼結構和複雜度",
            "parameters": {
                "module_name": {
                    "type": "string",
                    "description": "要分析的模組名稱"
                }
            },
            "handler": self._handle_analyze_code,
            "service": "context7"
        }
        
        # 改進建議工具
        self.tools["suggest_improvements"] = {
            "name": "suggest_improvements",
            "description": "為代碼片段提供改進建議",
            "parameters": {
                "code_snippet": {
                    "type": "string",
                    "description": "要分析的代碼片段"
                }
            },
            "handler": self._handle_suggest_improvements,
            "service": "context7"
        }
        
        # 項目概覽工具
        self.tools["get_project_overview"] = {
            "name": "get_project_overview",
            "description": "獲取項目整體概覽",
            "parameters": {},
            "handler": self._handle_get_project_overview,
            "service": "context7"
        }
        
        # 代碼搜索工具
        self.tools["search_code"] = {
            "name": "search_code",
            "description": "在代碼庫中搜索特定內容",
            "parameters": {
                "query": {
                    "type": "string",
                    "description": "搜索查詢字符串"
                }
            },
            "handler": self._handle_search_code,
            "service": "context7"
        }
        
        # 函數解釋工具
        self.tools["explain_function"] = {
            "name": "explain_function",
            "description": "解釋指定函數的功能",
            "parameters": {
                "function_name": {
                    "type": "string",
                    "description": "要解釋的函數名稱"
                },
                "file_path": {
                    "type": "string",
                    "description": "函數所在的文件路徑（可選）",
                    "required": False
                }
            },
            "handler": self._handle_explain_function,
            "service": "context7"
        }
        
        print("✅ Context7 工具已註冊")
    
    def _register_enhanced_excel_tools(self):
        """註冊增強版 Excel 工具"""
        # Context7 文檔整合工具
        self.tools["get_context7_documentation"] = {
            "name": "get_context7_documentation",
            "description": "獲取 Excel 處理相關的 Context7 文檔",
            "parameters": {
                "component": {
                    "type": "string",
                    "description": "要獲取文檔的組件名稱"
                }
            },
            "handler": self._handle_get_context7_documentation,
            "service": "enhanced-excel"
        }
        
        print("✅ 增強版 Excel 工具已註冊")
    
    # Context7 工具處理器
    def _handle_get_documentation(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理獲取文檔請求"""
        try:
            file_path = arguments.get("file_path")
            if not file_path:
                return {"error": "缺少 file_path 參數"}
            
            doc = self.context7_service.get_code_documentation(file_path)
            if doc:
                return {
                    "success": True,
                    "documentation": {
                        "file_path": doc.file_path,
                        "module_name": doc.module_name,
                        "functions": doc.functions,
                        "classes": doc.classes,
                        "dependencies": doc.dependencies,
                        "confidence_score": doc.confidence_score,
                        "last_updated": doc.last_updated.isoformat()
                    }
                }
            else:
                return {"error": "無法獲取文檔"}
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_analyze_code(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理代碼分析請求"""
        try:
            module_name = arguments.get("module_name")
            if not module_name:
                return {"error": "缺少 module_name 參數"}
            
            analysis = self.context7_service.analyze_code_structure(module_name)
            if analysis:
                return {
                    "success": True,
                    "analysis": {
                        "complexity_score": analysis.complexity_score,
                        "maintainability_index": analysis.maintainability_index,
                        "suggested_improvements": analysis.suggested_improvements,
                        "related_modules": analysis.related_modules,
                        "documentation_coverage": analysis.documentation_coverage
                    }
                }
            else:
                return {"error": "無法分析代碼結構"}
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_suggest_improvements(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理改進建議請求"""
        try:
            code_snippet = arguments.get("code_snippet")
            if not code_snippet:
                return {"error": "缺少 code_snippet 參數"}
            
            suggestions = self.context7_service.suggest_improvements(code_snippet)
            return {
                "success": True,
                "suggestions": suggestions
            }
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_get_project_overview(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理項目概覽請求"""
        try:
            overview = self.context7_service.get_project_overview()
            return {
                "success": True,
                "overview": overview
            }
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_search_code(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理代碼搜索請求"""
        try:
            query = arguments.get("query")
            if not query:
                return {"error": "缺少 query 參數"}
            
            results = self.context7_service.search_code(query)
            return {
                "success": True,
                "results": results
            }
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_explain_function(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理函數解釋請求"""
        try:
            function_name = arguments.get("function_name")
            file_path = arguments.get("file_path")
            
            if not function_name:
                return {"error": "缺少 function_name 參數"}
            
            explanation = self.context7_service.explain_function(function_name, file_path)
            if explanation:
                return {
                    "success": True,
                    "explanation": explanation
                }
            else:
                return {"error": "無法解釋函數"}
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_get_context7_documentation(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理 Context7 文檔整合請求"""
        try:
            component = arguments.get("component")
            if not component:
                return {"error": "缺少 component 參數"}
            
            # 根據組件名稱獲取相關文檔
            component_map = {
                "supervision_processor": "src/supervision_report_processor_v2.py",
                "database_manager": "src/database/database_manager.py",
                "excel_parser": "src/input_layer/enhanced_excel_parser.py",
                "adaptive_inserter": "src/template_engine/adaptive_table_inserter.py"
            }
            
            file_path = component_map.get(component)
            if not file_path:
                return {"error": f"未知組件: {component}"}
            
            doc = self.context7_service.get_code_documentation(file_path)
            if doc:
                return {
                    "success": True,
                    "component": component,
                    "documentation": {
                        "file_path": doc.file_path,
                        "module_name": doc.module_name,
                        "functions": doc.functions,
                        "classes": doc.classes,
                        "dependencies": doc.dependencies
                    }
                }
            else:
                return {"error": f"無法獲取 {component} 的文檔"}
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """調用指定的 MCP 工具"""
        if tool_name not in self.tools:
            return {"error": f"未知工具: {tool_name}"}
        
        tool = self.tools[tool_name]
        
        # 記錄使用統計
        if tool_name not in self.tool_usage_stats:
            self.tool_usage_stats[tool_name] = {
                "call_count": 0,
                "last_called": None,
                "success_count": 0,
                "error_count": 0
            }
        
        self.tool_usage_stats[tool_name]["call_count"] += 1
        self.tool_usage_stats[tool_name]["last_called"] = datetime.now().isoformat()
        
        try:
            # 調用工具處理器
            result = tool["handler"](arguments)
            
            if result.get("success", False):
                self.tool_usage_stats[tool_name]["success_count"] += 1
            else:
                self.tool_usage_stats[tool_name]["error_count"] += 1
            
            return result
            
        except Exception as e:
            self.tool_usage_stats[tool_name]["error_count"] += 1
            return {"error": f"工具調用失敗: {str(e)}"}
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有可用工具"""
        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "service": tool["service"],
                "parameters": tool["parameters"]
            }
            for tool in self.tools.values()
        ]
    
    def get_tool_stats(self) -> Dict[str, Any]:
        """獲取工具使用統計"""
        return {
            "total_tools": len(self.tools),
            "context7_tools": len([t for t in self.tools.values() if t["service"] == "context7"]),
            "excel_tools": len([t for t in self.tools.values() if t["service"] == "enhanced-excel"]),
            "usage_stats": self.tool_usage_stats,
            "services_status": {
                "context7": self.context7_service is not None and self.context7_service.connection_healthy
            }
        }

def main():
    """測試 MCP 工具註冊表"""
    print("🔧 測試 MCP 工具註冊表")
    print("=" * 50)
    
    # 初始化註冊表
    registry = MCPToolRegistry()
    
    # 列出所有工具
    tools = registry.list_tools()
    print(f"📊 可用工具 ({len(tools)} 個):")
    for tool in tools:
        print(f"  - {tool['name']} ({tool['service']}): {tool['description']}")
    
    # 測試工具調用
    print("\n🧪 測試工具調用:")
    
    # 測試項目概覽
    result = registry.call_tool("get_project_overview", {})
    if result.get("success"):
        print("✅ get_project_overview 調用成功")
    else:
        print(f"❌ get_project_overview 調用失敗: {result.get('error')}")
    
    # 測試代碼文檔
    result = registry.call_tool("get_documentation", {"file_path": "src/supervision_report_processor_v2.py"})
    if result.get("success"):
        print("✅ get_documentation 調用成功")
    else:
        print(f"❌ get_documentation 調用失敗: {result.get('error')}")
    
    # 顯示統計信息
    print("\n📊 工具統計:")
    stats = registry.get_tool_stats()
    for key, value in stats.items():
        if key != "usage_stats":
            print(f"  {key}: {value}")

if __name__ == '__main__':
    main()