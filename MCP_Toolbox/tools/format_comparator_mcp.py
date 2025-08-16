# -*- coding: utf-8 -*-
"""
格式比較器 MCP 版本
符合 MCP 原則：100% MCP 工具驅動，0% Python 標準庫
"""

from typing import Dict, List, Any, Optional
from mcp_tool_registry import MCPToolRegistry

class FormatComparatorMCP:
    """符合 MCP 原則的格式比較器"""
    
    def __init__(self):
        """初始化格式比較器"""
        self.registry = MCPToolRegistry()
        self._log_info("FormatComparatorMCP 初始化完成")
    
    def _log_info(self, message: str) -> None:
        """記錄資訊日誌"""
        self.registry.call_tool("logging", {
            "level": "info",
            "message": message,
            "component": "FormatComparatorMCP"
        })
    
    def _log_error(self, message: str) -> None:
        """記錄錯誤日誌"""
        self.registry.call_tool("logging", {
            "level": "error",
            "message": message,
            "component": "FormatComparatorMCP"
        })
    
    def compare_structures(self, original_structure: Dict[str, Any], 
                          template_structure: Dict[str, Any]) -> Dict[str, Any]:
        """比較兩個結構的差異"""
        try:
            self._log_info("開始比較結構差異")
            
            # 使用數據分析工具進行結構比較
            comparison_result = self.registry.call_tool("data_analysis", {
                "operation": "compare_structures",
                "original": original_structure,
                "template": template_structure
            })
            
            if comparison_result.get("success"):
                result = comparison_result.get("comparison", {})
                
                # 分析差異類型
                differences = self._analyze_differences(
                    original_structure, 
                    template_structure
                )
                
                # 構建完整的比較結果
                final_result = {
                    "format_matched": result.get("matched", False),
                    "differences": differences,
                    "missing_fields": self._find_missing_fields(
                        original_structure, template_structure
                    ),
                    "extra_fields": self._find_extra_fields(
                        original_structure, template_structure
                    ),
                    "position_changes": self._find_position_changes(
                        original_structure, template_structure
                    ),
                    "type_mismatches": self._find_type_mismatches(
                        original_structure, template_structure
                    ),
                    "similarity_score": result.get("similarity", 0.0)
                }
                
                self._log_info(f"結構比較完成，相似度: {final_result['similarity_score']}")
                return final_result
            else:
                self._log_error(f"結構比較失敗: {comparison_result.get('error')}")
                return self._create_default_comparison_result()
                
        except Exception as e:
            self._log_error(f"結構比較異常: {str(e)}")
            return self._create_default_comparison_result()
    
    def _analyze_differences(self, original: Dict[str, Any], 
                           template: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分析具體差異"""
        differences = []
        
        try:
            # 使用數據分析工具分析差異
            analysis_result = self.registry.call_tool("data_analysis", {
                "operation": "analyze_differences",
                "data1": original,
                "data2": template
            })
            
            if analysis_result.get("success"):
                differences = analysis_result.get("differences", [])
            
            return differences
            
        except Exception as e:
            self._log_error(f"分析差異異常: {str(e)}")
            return []
    
    def _find_missing_fields(self, original: Dict[str, Any], 
                           template: Dict[str, Any]) -> List[str]:
        """找出缺失的欄位"""
        try:
            # 使用數據分析工具找出缺失欄位
            result = self.registry.call_tool("data_analysis", {
                "operation": "find_missing_fields",
                "source": original,
                "target": template
            })
            
            if result.get("success"):
                return result.get("missing_fields", [])
            else:
                return []
                
        except Exception as e:
            self._log_error(f"找出缺失欄位異常: {str(e)}")
            return []
    
    def _find_extra_fields(self, original: Dict[str, Any], 
                         template: Dict[str, Any]) -> List[str]:
        """找出額外的欄位"""
        try:
            # 使用數據分析工具找出額外欄位
            result = self.registry.call_tool("data_analysis", {
                "operation": "find_extra_fields",
                "source": original,
                "target": template
            })
            
            if result.get("success"):
                return result.get("extra_fields", [])
            else:
                return []
                
        except Exception as e:
            self._log_error(f"找出額外欄位異常: {str(e)}")
            return []
    
    def _find_position_changes(self, original: Dict[str, Any], 
                             template: Dict[str, Any]) -> List[Dict[str, Any]]:
        """找出位置變更"""
        try:
            # 使用數據分析工具找出位置變更
            result = self.registry.call_tool("data_analysis", {
                "operation": "find_position_changes",
                "source": original,
                "target": template
            })
            
            if result.get("success"):
                return result.get("position_changes", [])
            else:
                return []
                
        except Exception as e:
            self._log_error(f"找出位置變更異常: {str(e)}")
            return []
    
    def _find_type_mismatches(self, original: Dict[str, Any], 
                            template: Dict[str, Any]) -> List[Dict[str, Any]]:
        """找出類型不匹配"""
        try:
            # 使用數據分析工具找出類型不匹配
            result = self.registry.call_tool("data_analysis", {
                "operation": "find_type_mismatches",
                "source": original,
                "target": template
            })
            
            if result.get("success"):
                return result.get("type_mismatches", [])
            else:
                return []
                
        except Exception as e:
            self._log_error(f"找出類型不匹配異常: {str(e)}")
            return []
    
    def _create_default_comparison_result(self) -> Dict[str, Any]:
        """創建預設的比較結果"""
        return {
            "format_matched": False,
            "differences": [],
            "missing_fields": [],
            "extra_fields": [],
            "position_changes": [],
            "type_mismatches": [],
            "similarity_score": 0.0
        }
    
    def calculate_similarity_score(self, original: Dict[str, Any], 
                                 template: Dict[str, Any]) -> float:
        """計算相似度分數"""
        try:
            self._log_info("計算結構相似度分數")
            
            # 使用數據分析工具計算相似度
            result = self.registry.call_tool("data_analysis", {
                "operation": "calculate_similarity",
                "data1": original,
                "data2": template
            })
            
            if result.get("success"):
                score = result.get("similarity_score", 0.0)
                self._log_info(f"相似度分數: {score}")
                return score
            else:
                self._log_error(f"計算相似度失敗: {result.get('error')}")
                return 0.0
                
        except Exception as e:
            self._log_error(f"計算相似度異常: {str(e)}")
            return 0.0
    
    def generate_adaptation_suggestions(self, comparison_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成適應性調整建議"""
        try:
            self._log_info("生成適應性調整建議")
            
            # 使用數據分析工具生成建議
            result = self.registry.call_tool("data_analysis", {
                "operation": "generate_adaptation_suggestions",
                "comparison_result": comparison_result
            })
            
            if result.get("success"):
                suggestions = result.get("suggestions", [])
                self._log_info(f"生成了 {len(suggestions)} 個調整建議")
                return suggestions
            else:
                self._log_error(f"生成建議失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"生成建議異常: {str(e)}")
            return []