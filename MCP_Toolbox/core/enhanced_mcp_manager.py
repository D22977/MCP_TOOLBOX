#!/usr/bin/env python3
"""
增強版 MCP 工具箱管理器
整合 Mem0 OpenMemory 記憶功能
"""

import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

# 添加路徑
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir.parent))

# 導入原始管理器
from mcp_toolbox_manager import MCPToolboxManager

# 導入記憶系統
from systems.mcp_memory_system import get_mcp_memory_system


class EnhancedMCPManager(MCPToolboxManager):
    """增強版 MCP 工具箱管理器 - 整合記憶功能"""
    
    def __init__(self):
        # 初始化父類
        super().__init__()
        
        # 初始化記憶系統
        self.memory_system = get_mcp_memory_system()
        
        # 記錄初始化
        self.memory_system.add_memory(
            f"MCP 工具箱管理器已啟動 - {datetime.now().isoformat()}",
            metadata={"type": "system_startup", "component": "enhanced_mcp_manager"}
        )
        
        print(f"🧠 增強版 MCP 管理器已啟動 (含記憶功能)")
    
    def load_tool_instance(self, tool_id: str) -> Optional[Any]:
        """載入工具實例"""
        tool_info = self.get_tool(tool_id)
        if not tool_info:
            return None
        
        if 'module_path' not in tool_info:
            self.log_usage('load_instance', tool_id, 'error', f'工具 {tool_id} 沒有模組路徑')
            return None
        
        try:
            # 動態載入模組
            import importlib.util
            module_path = tool_info['module_path']
            class_name = tool_info['class_name']
            
            # 添加路徑到 sys.path
            module_dir = os.path.dirname(os.path.abspath(module_path))
            if module_dir not in sys.path:
                sys.path.append(module_dir)
            
            # 載入模組
            spec = importlib.util.spec_from_file_location(f"{tool_id}_module", module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # 獲取類別
            tool_class = getattr(module, class_name)
            instance = tool_class()
            
            self.log_usage('load_instance', tool_id, 'success', f'成功載入工具實例: {tool_info["name"]}')
            return instance
            
        except Exception as e:
            self.log_usage('load_instance', tool_id, 'error', f'載入工具實例失敗: {str(e)}')
            return None
    
    def load_tool_instance_with_memory(self, tool_id: str) -> Optional[Any]:
        """載入工具實例並記錄到記憶"""
        # 載入工具
        instance = self.load_tool_instance(tool_id)
        
        if instance:
            # 記錄成功載入
            self.memory_system.add_memory(
                f"成功載入工具: {tool_id}",
                metadata={
                    "type": "tool_loading",
                    "tool_id": tool_id,
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                }
            )
        else:
            # 記錄載入失敗
            self.memory_system.add_memory(
                f"載入工具失敗: {tool_id}",
                metadata={
                    "type": "tool_loading",
                    "tool_id": tool_id,
                    "status": "failed",
                    "timestamp": datetime.now().isoformat()
                }
            )
        
        return instance
    
    def validate_ai_compliance_with_memory(self, ai_operations: List[str]) -> Dict[str, Any]:
        """驗證 AI 合規性並記錄到記憶"""
        # 執行合規檢查
        compliance_report = self.validate_ai_compliance(ai_operations)
        
        # 記錄合規檢查結果
        memory_content = f"""
AI 合規檢查結果:
- 總操作數: {compliance_report['total_operations']}
- MCP 操作: {compliance_report['mcp_operations']}
- 違規操作: {compliance_report['non_mcp_operations']}
- 合規分數: {compliance_report['compliance_score']:.2%}
- 檢查時間: {datetime.now().isoformat()}
"""
        
        self.memory_system.add_memory(
            memory_content,
            metadata={
                "type": "compliance_check",
                "compliance_score": compliance_report['compliance_score'],
                "total_operations": compliance_report['total_operations'],
                "violations": compliance_report['violations'],
                "timestamp": datetime.now().isoformat()
            }
        )
        
        return compliance_report
    
    def log_excel_processing_with_memory(self, file_path: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """記錄 Excel 處理結果到記憶"""
        # 添加 Excel 處理記憶
        memory_result = self.memory_system.add_excel_processing_memory(
            file_path, result
        )
        
        # 同時記錄到使用日誌
        self.log_usage(
            'excel_processing',
            file_path,
            result.get('status', 'unknown'),
            f"品質分數: {result.get('quality_score', 'N/A')}"
        )
        
        return memory_result
    
    def search_tool_usage_history(self, tool_id: str) -> List[Dict[str, Any]]:
        """搜尋工具使用歷史"""
        return self.memory_system.search_memories(
            f"工具: {tool_id}",
            limit=20
        )
    
    def search_excel_processing_history(self, file_pattern: str = "") -> List[Dict[str, Any]]:
        """搜尋 Excel 處理歷史"""
        query = f"Excel 處理 {file_pattern}".strip()
        return self.memory_system.search_memories(
            query,
            user_id="excel_processor",
            limit=50
        )
    
    def get_ai_learning_insights(self) -> Dict[str, Any]:
        """獲取 AI 學習洞察"""
        # 搜尋合規檢查記憶
        compliance_memories = self.memory_system.search_memories(
            "合規檢查",
            limit=100
        )
        
        # 搜尋工具載入記憶
        tool_loading_memories = self.memory_system.search_memories(
            "載入工具",
            limit=100
        )
        
        # 分析洞察
        insights = {
            "compliance_trends": self._analyze_compliance_trends(compliance_memories),
            "tool_usage_patterns": self._analyze_tool_usage(tool_loading_memories),
            "recommendations": self._generate_recommendations(compliance_memories, tool_loading_memories),
            "memory_stats": self.memory_system.get_memory_statistics()
        }
        
        return insights
    
    def _analyze_compliance_trends(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析合規趨勢"""
        if not memories:
            return {"trend": "無數據", "average_score": 0.0}
        
        scores = []
        for memory in memories:
            metadata = memory.get("metadata", {})
            if "compliance_score" in metadata:
                scores.append(metadata["compliance_score"])
        
        if scores:
            avg_score = sum(scores) / len(scores)
            trend = "改善" if len(scores) > 1 and scores[-1] > scores[0] else "穩定"
            
            return {
                "trend": trend,
                "average_score": avg_score,
                "total_checks": len(scores),
                "latest_score": scores[-1] if scores else 0.0
            }
        
        return {"trend": "無數據", "average_score": 0.0}
    
    def _analyze_tool_usage(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析工具使用模式"""
        if not memories:
            return {"most_used_tools": [], "success_rate": 0.0}
        
        tool_usage = {}
        success_count = 0
        
        for memory in memories:
            metadata = memory.get("metadata", {})
            tool_id = metadata.get("tool_id")
            status = metadata.get("status")
            
            if tool_id:
                if tool_id not in tool_usage:
                    tool_usage[tool_id] = {"total": 0, "success": 0}
                
                tool_usage[tool_id]["total"] += 1
                if status == "success":
                    tool_usage[tool_id]["success"] += 1
                    success_count += 1
        
        # 排序最常用的工具
        most_used = sorted(
            tool_usage.items(),
            key=lambda x: x[1]["total"],
            reverse=True
        )[:5]
        
        success_rate = success_count / len(memories) if memories else 0.0
        
        return {
            "most_used_tools": [
                {
                    "tool_id": tool_id,
                    "usage_count": data["total"],
                    "success_rate": data["success"] / data["total"] if data["total"] > 0 else 0.0
                }
                for tool_id, data in most_used
            ],
            "overall_success_rate": success_rate
        }
    
    def _generate_recommendations(self, compliance_memories: List[Dict[str, Any]], 
                                tool_memories: List[Dict[str, Any]]) -> List[str]:
        """生成建議"""
        recommendations = []
        
        # 分析合規性
        compliance_analysis = self._analyze_compliance_trends(compliance_memories)
        if compliance_analysis["average_score"] < 0.8:
            recommendations.append("建議加強 MCP 工具使用培訓，提升合規分數")
        
        # 分析工具使用
        tool_analysis = self._analyze_tool_usage(tool_memories)
        if tool_analysis["overall_success_rate"] < 0.9:
            recommendations.append("建議檢查工具載入配置，提升成功率")
        
        # 檢查記憶統計
        memory_stats = self.memory_system.get_memory_statistics()
        if memory_stats["total_memories"] > 1000:
            recommendations.append("建議定期清理舊記憶，保持系統性能")
        
        if not recommendations:
            recommendations.append("系統運作良好，繼續保持當前使用模式")
        
        return recommendations
    
    def export_learning_data(self, output_path: str) -> Dict[str, Any]:
        """匯出學習資料"""
        try:
            # 獲取洞察
            insights = self.get_ai_learning_insights()
            
            # 獲取所有記憶
            all_memories = self.memory_system.get_all_memories()
            
            # 生成使用報告
            usage_report = self.generate_usage_report()
            
            # 組合匯出資料
            export_data = {
                "export_info": {
                    "timestamp": datetime.now().isoformat(),
                    "version": self.__class__.__name__,
                    "total_memories": len(all_memories)
                },
                "ai_insights": insights,
                "usage_report": usage_report,
                "memories": all_memories
            }
            
            # 儲存到檔案
            import json
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "output_path": output_path,
                "total_memories": len(all_memories),
                "insights_included": True
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "output_path": output_path
            }


# 全域增強管理器實例
_global_enhanced_manager = None

def get_enhanced_mcp_manager() -> EnhancedMCPManager:
    """獲取全域增強 MCP 管理器實例"""
    global _global_enhanced_manager
    if _global_enhanced_manager is None:
        _global_enhanced_manager = EnhancedMCPManager()
    return _global_enhanced_manager


if __name__ == '__main__':
    # 測試增強管理器
    manager = EnhancedMCPManager()
    
    print("\n🧪 測試增強版 MCP 管理器...")
    
    # 測試工具載入
    print("\n1️⃣ 測試記憶功能的工具載入...")
    excel_parser = manager.load_tool_instance_with_memory('excel_parser')
    print(f"Excel 解析器載入: {'成功' if excel_parser else '失敗'}")
    
    # 測試合規檢查
    print("\n2️⃣ 測試記憶功能的合規檢查...")
    test_operations = ['mcp_sqlite_query', 'pandas_read_excel']
    compliance = manager.validate_ai_compliance_with_memory(test_operations)
    print(f"合規分數: {compliance['compliance_score']:.2%}")
    
    # 測試 AI 學習洞察
    print("\n3️⃣ 測試 AI 學習洞察...")
    insights = manager.get_ai_learning_insights()
    print(f"洞察報告: {insights['recommendations']}")
    
    # 測試搜尋功能
    print("\n4️⃣ 測試搜尋功能...")
    tool_history = manager.search_tool_usage_history('excel_parser')
    print(f"工具使用歷史: {len(tool_history)} 筆記錄")
    
    print("\n✅ 增強版 MCP 管理器測試完成！")