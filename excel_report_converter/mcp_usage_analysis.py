#!/usr/bin/env python3
"""
MCP使用情況分析
檢查MCP工具的使用情況和資料庫結構設計問題
"""

import sys
import os
from pathlib import Path

class MCPUsageAnalysis:
    """MCP使用情況分析"""
    
    def __init__(self):
        self.mcp_available = False
        self.mcp_tools = []
        self.database_issues = []
        
    def analyze_mcp_usage(self):
        """分析MCP使用情況"""
        
        print("🔍 MCP使用情況分析")
        print("=" * 50)
        
        # 1. 檢查MCP工具可用性
        self._check_mcp_availability()
        
        # 2. 檢查MCP工具使用情況
        self._check_mcp_tool_usage()
        
        # 3. 分析資料庫結構設計問題
        self._analyze_database_design_issues()
        
        # 4. 提供改進建議
        self._provide_improvement_suggestions()
    
    def _check_mcp_availability(self):
        """檢查MCP工具可用性"""
        
        print("\n1. 檢查MCP工具可用性")
        print("-" * 30)
        
        try:
            # 檢查MCP工具註冊表
            sys.path.append('excel_report_converter/src')
            from mcp_integration.mcp_tool_registry import MCPToolRegistry
            
            registry = MCPToolRegistry()
            tools = registry.list_tools()
            
            print(f"✅ MCP工具註冊表可用")
            print(f"📊 可用工具數量: {len(tools)}")
            
            for tool in tools:
                print(f"  - {tool['name']} ({tool['service']})")
                self.mcp_tools.append(tool['name'])
            
            self.mcp_available = True
            
            # 檢查工具統計
            stats = registry.get_tool_stats()
            print(f"\n📈 工具統計:")
            print(f"  Context7工具: {stats['context7_tools']} 個")
            print(f"  Excel工具: {stats['excel_tools']} 個")
            print(f"  服務狀態: {stats['services_status']}")
            
        except Exception as e:
            print(f"❌ MCP工具不可用: {e}")
            self.mcp_available = False
    
    def _check_mcp_tool_usage(self):
        """檢查MCP工具使用情況"""
        
        print("\n2. 檢查MCP工具使用情況")
        print("-" * 30)
        
        if not self.mcp_available:
            print("❌ MCP工具不可用，無法檢查使用情況")
            return
        
        # 檢查最近的程式碼中是否使用了MCP工具
        recent_files = [
            "excel_report_converter/fix_generated_template.py",
            "excel_report_converter/regenerate_correct_template.py",
            "excel_report_converter/database_template_comparison.py",
            "excel_report_converter/complete_format_data_validator.py"
        ]
        
        mcp_usage_found = False
        
        for file_path in recent_files:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # 檢查是否使用了MCP相關的導入或調用
                    mcp_indicators = [
                        'mcp_integration',
                        'MCPToolRegistry',
                        'Context7Service',
                        'call_tool',
                        'get_documentation',
                        'analyze_code'
                    ]
                    
                    used_indicators = [ind for ind in mcp_indicators if ind in content]
                    
                    if used_indicators:
                        print(f"✅ {file_path}: 使用了MCP功能")
                        print(f"    使用的功能: {', '.join(used_indicators)}")
                        mcp_usage_found = True
                    else:
                        print(f"❌ {file_path}: 未使用MCP功能")
        
        if not mcp_usage_found:
            print("⚠️ 最近的程式碼中沒有使用MCP工具")
            print("這可能是導致資料庫結構設計問題的原因之一")
    
    def _analyze_database_design_issues(self):
        """分析資料庫結構設計問題"""
        
        print("\n3. 分析資料庫結構設計問題")
        print("-" * 30)
        
        # 檢查當前資料庫結構
        import sqlite3
        
        try:
            conn = sqlite3.connect("excel_reports.db")
            cursor = conn.cursor()
            
            # 檢查表格結構
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            print(f"📊 當前資料庫表格: {len(tables)} 個")
            
            # 分析問題
            issues = []
            
            # 問題1: 缺乏正規化
            if 'complete_cell_data' in tables:
                cursor.execute("SELECT COUNT(DISTINCT file_name) FROM complete_cell_data")
                file_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(DISTINCT sheet_name) FROM complete_cell_data")
                sheet_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
                total_cells = cursor.fetchone()[0]
                
                print(f"  檔案數: {file_count}")
                print(f"  工作表數: {sheet_count}")
                print(f"  總儲存格數: {total_cells}")
                
                if total_cells > 1000 and file_count < 5:
                    issues.append("資料過度集中在少數檔案中，缺乏正規化")
            
            # 問題2: 缺乏資料類型分離
            construction_tables = [t for t in tables if 'construction' in t.lower() or '營造' in t]
            supervision_tables = [t for t in tables if 'supervision' in t.lower() or '監造' in t]
            
            if len(construction_tables) == 0:
                issues.append("缺乏營造資料專用表格")
            
            if len(supervision_tables) < 2:
                issues.append("監造資料結構不完整")
            
            # 問題3: 缺乏關聯性設計
            cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='complete_cell_data'")
            table_sql = cursor.fetchone()
            
            if table_sql and 'FOREIGN KEY' not in table_sql[0]:
                issues.append("缺乏外鍵約束，資料關聯性不足")
            
            self.database_issues = issues
            
            print(f"\n🚨 發現的問題:")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ 資料庫分析失敗: {e}")
    
    def _provide_improvement_suggestions(self):
        """提供改進建議"""
        
        print("\n4. 改進建議")
        print("-" * 30)
        
        suggestions = []
        
        # MCP相關建議
        if not self.mcp_available:
            suggestions.append("啟用MCP工具系統，利用Context7進行代碼分析和改進")
        elif len(self.mcp_tools) > 0:
            suggestions.append("使用MCP工具進行資料庫結構分析和優化")
            suggestions.append("利用Context7的代碼文檔功能改進資料庫設計")
        
        # 資料庫設計建議
        if self.database_issues:
            suggestions.append("重新設計資料庫結構，實現營造與監造資料分離")
            suggestions.append("建立正規化的資料表結構，避免資料冗餘")
            suggestions.append("添加外鍵約束，確保資料一致性")
            suggestions.append("建立索引優化查詢性能")
        
        # 具體實作建議
        suggestions.extend([
            "建立範本資料表 (templates) 和實例資料表 (instances) 的分離",
            "實作資料版本控制，追蹤資料變更歷史",
            "建立資料驗證機制，確保資料品質",
            "使用MCP工具自動化資料庫維護任務"
        ])
        
        print("💡 建議的改進措施:")
        for i, suggestion in enumerate(suggestions, 1):
            print(f"  {i}. {suggestion}")
        
        # 優先級建議
        print(f"\n🎯 優先級建議:")
        print(f"  🔴 高優先級: 啟用MCP工具，重新設計資料庫結構")
        print(f"  🟡 中優先級: 實作資料分離和正規化")
        print(f"  🟢 低優先級: 性能優化和自動化維護")

def main():
    """主程式"""
    
    analyzer = MCPUsageAnalysis()
    analyzer.analyze_mcp_usage()

if __name__ == '__main__':
    main()