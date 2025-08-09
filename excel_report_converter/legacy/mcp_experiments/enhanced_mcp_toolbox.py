#!/usr/bin/env python3
"""
增強版MCP工具箱
整合專案追蹤和使用記錄功能
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

# 導入專案追蹤系統
from mcp_project_tracking_system import MCPProjectTrackingSystem, MCPUsageRecord

class EnhancedMCPToolbox:
    """增強版MCP工具箱"""
    
    def __init__(self, project_name: str = "Excel報表轉換系統"):
        self.project_name = project_name
        self.tracking_system = MCPProjectTrackingSystem()
        self.tools_registry = self._load_tools_registry()
        self.available_tools = self._get_available_tools()
        
        print(f"🧰 增強版MCP工具箱已初始化 - 專案: {project_name}")
        print(f"  📋 可用工具: {len(self.available_tools)} 個")
    
    def _load_tools_registry(self) -> dict:
        """載入工具註冊表"""
        
        registry_path = 'MCP_Toolbox/data/project_tools_registry.json'
        
        if os.path.exists(registry_path):
            with open(registry_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return {'tools': [], 'projects': {}, 'categories': []}
    
    def _get_available_tools(self) -> List[dict]:
        """獲取可用工具清單"""
        
        available_tools = []
        
        for tool in self.tools_registry.get('tools', []):
            if tool.get('verified', False) and tool.get('status') == 'active':
                available_tools.append(tool)
        
        return available_tools
    
    def use_tool(self, tool_id: str, usage_type: str, input_data: str = "", 
                 user_context: str = "") -> Dict[str, Any]:
        """使用MCP工具並記錄"""
        
        print(f"🔧 使用工具: {tool_id}")
        
        # 查找工具
        tool_info = self._find_tool(tool_id)
        if not tool_info:
            return {
                'success': False,
                'error': f'工具 {tool_id} 不存在或不可用',
                'tool_id': tool_id
            }
        
        start_time = time.time()
        
        try:
            # 執行工具
            result = self._execute_tool(tool_info, input_data, user_context)
            
            execution_time = time.time() - start_time
            
            # 記錄使用
            usage_record = MCPUsageRecord(
                project_name=self.project_name,
                tool_id=tool_id,
                tool_name=tool_info['name'],
                usage_type=usage_type,
                input_data=input_data[:500],  # 限制長度
                output_data=str(result)[:500] if result else "",
                execution_time=execution_time,
                success=result.get('success', True) if isinstance(result, dict) else True,
                error_message=result.get('error', '') if isinstance(result, dict) else '',
                user_context=user_context
            )
            
            usage_id = self.tracking_system.log_mcp_usage(usage_record)
            
            # 返回結果
            return {
                'success': True,
                'tool_id': tool_id,
                'tool_name': tool_info['name'],
                'result': result,
                'execution_time': execution_time,
                'usage_id': usage_id
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            # 記錄失敗
            usage_record = MCPUsageRecord(
                project_name=self.project_name,
                tool_id=tool_id,
                tool_name=tool_info['name'],
                usage_type=usage_type,
                input_data=input_data[:500],
                output_data="",
                execution_time=execution_time,
                success=False,
                error_message=str(e),
                user_context=user_context
            )
            
            usage_id = self.tracking_system.log_mcp_usage(usage_record)
            
            return {
                'success': False,
                'tool_id': tool_id,
                'tool_name': tool_info['name'],
                'error': str(e),
                'execution_time': execution_time,
                'usage_id': usage_id
            }
    
    def _find_tool(self, tool_id: str) -> Optional[dict]:
        """查找工具"""
        
        for tool in self.available_tools:
            if tool['id'] == tool_id or tool['name'] == tool_id:
                return tool
        
        return None
    
    def _execute_tool(self, tool_info: dict, input_data: str, user_context: str) -> Any:
        """執行工具"""
        
        tool_path = tool_info['path']
        tool_category = tool_info['category']
        
        print(f"  📂 執行: {tool_path}")
        
        # 根據工具類別執行不同邏輯
        if tool_category == 'excel_processing':
            return self._execute_excel_tool(tool_path, input_data)
        elif tool_category == 'data_analysis':
            return self._execute_analysis_tool(tool_path, input_data)
        elif tool_category == 'template_analysis':
            return self._execute_template_tool(tool_path, input_data)
        elif tool_category == 'mcp_integration':
            return self._execute_mcp_tool(tool_path, input_data)
        else:
            return self._execute_generic_tool(tool_path, input_data)
    
    def _execute_excel_tool(self, tool_path: str, input_data: str) -> dict:
        """執行Excel處理工具"""
        
        # 這裡可以實際執行工具
        # 目前返回模擬結果
        return {
            'success': True,
            'tool_type': 'excel_processing',
            'processed_files': 1,
            'output_path': 'output/processed_excel.xlsx',
            'message': f'Excel工具執行成功: {tool_path}'
        }
    
    def _execute_analysis_tool(self, tool_path: str, input_data: str) -> dict:
        """執行分析工具"""
        
        return {
            'success': True,
            'tool_type': 'data_analysis',
            'analysis_results': {
                'records_analyzed': 100,
                'patterns_found': 5,
                'anomalies_detected': 2
            },
            'message': f'分析工具執行成功: {tool_path}'
        }
    
    def _execute_template_tool(self, tool_path: str, input_data: str) -> dict:
        """執行範本工具"""
        
        return {
            'success': True,
            'tool_type': 'template_analysis',
            'template_results': {
                'fixed_content_ratio': 0.75,
                'dynamic_placeholders': 8,
                'optimization_potential': '70-80%'
            },
            'message': f'範本工具執行成功: {tool_path}'
        }
    
    def _execute_mcp_tool(self, tool_path: str, input_data: str) -> dict:
        """執行MCP整合工具"""
        
        return {
            'success': True,
            'tool_type': 'mcp_integration',
            'mcp_results': {
                'service_status': 'available',
                'analysis_quality': 0.85,
                'recommendations': 3
            },
            'message': f'MCP工具執行成功: {tool_path}'
        }
    
    def _execute_generic_tool(self, tool_path: str, input_data: str) -> dict:
        """執行通用工具"""
        
        return {
            'success': True,
            'tool_type': 'generic',
            'message': f'通用工具執行成功: {tool_path}'
        }
    
    def get_project_usage_stats(self) -> Dict[str, Any]:
        """獲取專案使用統計"""
        
        return self.tracking_system.get_project_mcp_usage(self.project_name)
    
    def list_available_tools(self) -> List[Dict[str, Any]]:
        """列出可用工具"""
        
        tools_list = []
        
        for tool in self.available_tools:
            tools_list.append({
                'id': tool['id'],
                'name': tool['name'],
                'category': tool['category'],
                'description': tool['description'],
                'features': tool.get('features', []),
                'path': tool['path'],
                'verified': tool.get('verified', False)
            })
        
        return tools_list
    
    def get_tool_usage_history(self, tool_id: str) -> List[Dict[str, Any]]:
        """獲取工具使用歷史"""
        
        # 這裡可以查詢資料庫獲取特定工具的使用歷史
        # 目前返回模擬資料
        return [
            {
                'usage_id': 1,
                'usage_type': 'analysis',
                'execution_time': 2.5,
                'success': True,
                'created_at': datetime.now().isoformat()
            }
        ]
    
    def generate_usage_report(self) -> Dict[str, Any]:
        """生成使用報告"""
        
        stats = self.get_project_usage_stats()
        
        if 'error' in stats:
            return stats
        
        project_info = stats['project_info']
        tool_stats = stats['tool_usage_stats']
        
        # 計算統計指標
        total_usage = project_info['total_mcp_usage']
        unique_tools = len(set(tool['tool_id'] for tool in tool_stats))
        avg_execution_time = sum(tool['avg_execution_time'] for tool in tool_stats) / len(tool_stats) if tool_stats else 0
        overall_success_rate = sum(tool['success_count'] for tool in tool_stats) / sum(tool['success_count'] + tool['failure_count'] for tool in tool_stats) if tool_stats else 1.0
        
        return {
            'project_name': self.project_name,
            'report_generated_at': datetime.now().isoformat(),
            'summary': {
                'total_mcp_usage': total_usage,
                'unique_tools_used': unique_tools,
                'average_execution_time': avg_execution_time,
                'overall_success_rate': overall_success_rate
            },
            'tool_rankings': sorted(tool_stats, key=lambda x: x['usage_count'], reverse=True)[:5],
            'recent_activity': stats['recent_usage'][:5]
        }

def main():
    """主函數"""
    
    print("🚀 增強版MCP工具箱")
    print("=" * 40)
    print("🎯 目標: 整合專案追蹤的MCP工具使用系統")
    
    # 初始化工具箱
    toolbox = EnhancedMCPToolbox("Excel報表轉換系統")
    
    # 列出可用工具
    print("\n📋 可用工具清單:")
    available_tools = toolbox.list_available_tools()
    
    for tool in available_tools:
        print(f"  • {tool['name']} ({tool['category']})")
        print(f"    ID: {tool['id']}")
        print(f"    功能: {', '.join(tool['features'][:3])}...")
        print()
    
    # 示範工具使用
    print("🔧 示範工具使用:")
    
    # 使用固定內容分析器
    result1 = toolbox.use_tool(
        tool_id="固定內容分析器",
        usage_type="analysis",
        input_data="監造日報範本結構分析",
        user_context="範本內容分析階段"
    )
    
    print(f"  結果1: {result1['success']}, 執行時間: {result1['execution_time']:.2f}秒")
    
    # 使用日期比對分析器
    result2 = toolbox.use_tool(
        tool_id="日期比對分析器",
        usage_type="comparison",
        input_data="營造vs監造日期比對",
        user_context="差異分析階段"
    )
    
    print(f"  結果2: {result2['success']}, 執行時間: {result2['execution_time']:.2f}秒")
    
    # 生成使用報告
    print("\n📊 專案使用報告:")
    report = toolbox.generate_usage_report()
    
    if 'error' not in report:
        summary = report['summary']
        print(f"  專案: {report['project_name']}")
        print(f"  總使用次數: {summary['total_mcp_usage']}")
        print(f"  使用工具數: {summary['unique_tools_used']}")
        print(f"  平均執行時間: {summary['average_execution_time']:.2f}秒")
        print(f"  整體成功率: {summary['overall_success_rate']:.1%}")
        
        if report['tool_rankings']:
            print(f"\n  🏆 最常用工具:")
            for i, tool in enumerate(report['tool_rankings'][:3], 1):
                print(f"    {i}. {tool['tool_name']}: {tool['usage_count']}次")
    
    print("\n🎉 增強版MCP工具箱示範完成！")
    
    return toolbox

if __name__ == '__main__':
    main()