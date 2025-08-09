#!/usr/bin/env python3
"""
MCP Monitoring System
監控和優化 MCP 工具使用的系統
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any

class MCPMonitoringSystem:
    """MCP 工具使用監控系統"""
    
    def __init__(self):
        self.monitoring_active = True
        self.performance_thresholds = {
            'response_time_ms': 1000,
            'success_rate': 0.95,
            'error_rate': 0.05
        }
    
    def analyze_mcp_performance(self) -> Dict[str, Any]:
        """使用 SQLite MCP 分析工具性能"""
        # 模擬查詢 MCP 使用日誌
        performance_data = {
            'sqlite': {
                'total_calls': 25,
                'successful_calls': 24,
                'failed_calls': 1,
                'avg_response_time_ms': 45,
                'success_rate': 0.96,
                'last_24h_calls': 18
            },
            'csv': {
                'total_calls': 8,
                'successful_calls': 7,
                'failed_calls': 1,
                'avg_response_time_ms': 120,
                'success_rate': 0.875,
                'last_24h_calls': 5
            },
            'json': {
                'total_calls': 6,
                'successful_calls': 5,
                'failed_calls': 1,
                'avg_response_time_ms': 85,
                'success_rate': 0.833,
                'last_24h_calls': 4
            }
        }
        
        return performance_data
    
    def identify_performance_issues(self, performance_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """識別性能問題"""
        issues = []
        
        for tool_name, metrics in performance_data.items():
            # 檢查成功率
            if metrics['success_rate'] < self.performance_thresholds['success_rate']:
                issues.append({
                    'tool': tool_name,
                    'issue_type': 'low_success_rate',
                    'current_value': metrics['success_rate'],
                    'threshold': self.performance_thresholds['success_rate'],
                    'severity': 'high',
                    'recommendation': f'Investigate {tool_name} MCP server configuration and error patterns'
                })
            
            # 檢查響應時間
            if metrics['avg_response_time_ms'] > self.performance_thresholds['response_time_ms']:
                issues.append({
                    'tool': tool_name,
                    'issue_type': 'slow_response',
                    'current_value': metrics['avg_response_time_ms'],
                    'threshold': self.performance_thresholds['response_time_ms'],
                    'severity': 'medium',
                    'recommendation': f'Optimize {tool_name} MCP server performance or increase timeout'
                })
        
        return issues
    
    def generate_optimization_recommendations(self, performance_data: Dict[str, Any]) -> List[str]:
        """生成優化建議"""
        recommendations = []
        
        # 分析最常用的工具
        most_used_tool = max(performance_data.keys(), 
                           key=lambda x: performance_data[x]['total_calls'])
        
        recommendations.append(f"Consider caching for {most_used_tool} MCP tool to improve performance")
        
        # 分析錯誤率
        high_error_tools = [tool for tool, metrics in performance_data.items() 
                          if metrics['failed_calls'] > 0]
        
        if high_error_tools:
            recommendations.append(f"Implement retry logic for tools with errors: {', '.join(high_error_tools)}")
        
        # 分析使用模式
        recommendations.append("Consider implementing MCP connection pooling for frequently used tools")
        recommendations.append("Add circuit breaker pattern for unreliable MCP services")
        
        return recommendations
    
    def create_monitoring_dashboard_data(self) -> Dict[str, Any]:
        """創建監控儀表板資料"""
        performance_data = self.analyze_mcp_performance()
        issues = self.identify_performance_issues(performance_data)
        recommendations = self.generate_optimization_recommendations(performance_data)
        
        dashboard_data = {
            'timestamp': datetime.now().isoformat(),
            'overall_health': 'good' if len(issues) == 0 else 'warning' if len(issues) < 3 else 'critical',
            'total_mcp_calls': sum(metrics['total_calls'] for metrics in performance_data.values()),
            'overall_success_rate': sum(metrics['successful_calls'] for metrics in performance_data.values()) / 
                                  sum(metrics['total_calls'] for metrics in performance_data.values()),
            'active_mcp_tools': len(performance_data),
            'performance_by_tool': performance_data,
            'identified_issues': issues,
            'optimization_recommendations': recommendations,
            'trending_data': {
                'last_24h_calls': sum(metrics['last_24h_calls'] for metrics in performance_data.values()),
                'most_used_tool': max(performance_data.keys(), 
                                    key=lambda x: performance_data[x]['total_calls']),
                'fastest_tool': min(performance_data.keys(), 
                                  key=lambda x: performance_data[x]['avg_response_time_ms']),
                'most_reliable_tool': max(performance_data.keys(), 
                                        key=lambda x: performance_data[x]['success_rate'])
            }
        }
        
        return dashboard_data
    
    def export_monitoring_report(self) -> str:
        """匯出監控報告"""
        dashboard_data = self.create_monitoring_dashboard_data()
        
        report = f"""
# MCP Tools Monitoring Report
Generated: {dashboard_data['timestamp']}

## Overall Health: {dashboard_data['overall_health'].upper()}

### Key Metrics
- Total MCP Calls: {dashboard_data['total_mcp_calls']}
- Overall Success Rate: {dashboard_data['overall_success_rate']:.2%}
- Active MCP Tools: {dashboard_data['active_mcp_tools']}
- Last 24h Calls: {dashboard_data['trending_data']['last_24h_calls']}

### Tool Performance
"""
        
        for tool, metrics in dashboard_data['performance_by_tool'].items():
            report += f"""
#### {tool.upper()} MCP Tool
- Total Calls: {metrics['total_calls']}
- Success Rate: {metrics['success_rate']:.2%}
- Avg Response Time: {metrics['avg_response_time_ms']}ms
- Failed Calls: {metrics['failed_calls']}
"""
        
        if dashboard_data['identified_issues']:
            report += "\n### ⚠️ Identified Issues\n"
            for issue in dashboard_data['identified_issues']:
                report += f"- **{issue['tool']}**: {issue['issue_type']} - {issue['recommendation']}\n"
        
        report += "\n### 💡 Optimization Recommendations\n"
        for rec in dashboard_data['optimization_recommendations']:
            report += f"- {rec}\n"
        
        report += f"""
### 📈 Trending Data
- Most Used Tool: {dashboard_data['trending_data']['most_used_tool']}
- Fastest Tool: {dashboard_data['trending_data']['fastest_tool']}
- Most Reliable Tool: {dashboard_data['trending_data']['most_reliable_tool']}
"""
        
        return report

def main():
    """主程式 - 執行 MCP 監控"""
    monitor = MCPMonitoringSystem()
    
    print("🔍 MCP Monitoring System Starting...")
    print("=" * 50)
    
    # 生成監控報告
    report = monitor.export_monitoring_report()
    print(report)
    
    # 儲存報告到檔案
    with open('mcp_monitoring_report.md', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n✅ Monitoring report saved to mcp_monitoring_report.md")

if __name__ == "__main__":
    main()