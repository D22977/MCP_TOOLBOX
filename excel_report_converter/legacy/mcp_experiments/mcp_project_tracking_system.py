#!/usr/bin/env python3
"""
MCP專案追蹤系統
建立MCP工具使用記錄和專案關聯追蹤
"""

import os
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class MCPUsageRecord:
    """MCP工具使用記錄"""
    id: Optional[int] = None
    project_name: str = ""
    tool_id: str = ""
    tool_name: str = ""
    usage_type: str = ""  # 'analysis', 'conversion', 'validation', 'enhancement'
    input_data: str = ""
    output_data: str = ""
    execution_time: float = 0.0
    success: bool = True
    error_message: str = ""
    user_context: str = ""
    created_at: str = ""

@dataclass
class ProjectInfo:
    """專案資訊"""
    project_id: str = ""
    project_name: str = ""
    description: str = ""
    status: str = "active"
    created_at: str = ""
    last_used: str = ""
    total_mcp_usage: int = 0
    primary_tools: List[str] = None

class MCPProjectTrackingSystem:
    """MCP專案追蹤系統"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.init_tracking_tables()
        print("🔍 MCP專案追蹤系統已初始化")
    
    def init_tracking_tables(self):
        """初始化追蹤表"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. MCP工具使用記錄表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_usage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name TEXT NOT NULL,
                tool_id TEXT NOT NULL,
                tool_name TEXT NOT NULL,
                usage_type TEXT NOT NULL,
                input_data TEXT,
                output_data TEXT,
                execution_time REAL DEFAULT 0.0,
                success BOOLEAN DEFAULT TRUE,
                error_message TEXT,
                user_context TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 2. 專案資訊表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_projects (
                project_id TEXT PRIMARY KEY,
                project_name TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'active',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_used DATETIME,
                total_mcp_usage INTEGER DEFAULT 0,
                primary_tools TEXT  -- JSON格式儲存主要工具清單
            )
        ''')
        
        # 3. 工具專案關聯表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_tool_project_relations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                usage_count INTEGER DEFAULT 0,
                last_used DATETIME,
                success_rate REAL DEFAULT 1.0,
                average_execution_time REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(tool_id, project_id)
            )
        ''')
        
        # 4. MCP工具效能統計表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_tool_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_id TEXT NOT NULL,
                date DATE NOT NULL,
                total_usage INTEGER DEFAULT 0,
                success_count INTEGER DEFAULT 0,
                failure_count INTEGER DEFAULT 0,
                average_execution_time REAL DEFAULT 0.0,
                total_execution_time REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(tool_id, date)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        print("  ✅ MCP追蹤表已初始化")
    
    def register_project(self, project_id: str, project_name: str, 
                        description: str = "") -> bool:
        """註冊專案"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO mcp_projects 
                (project_id, project_name, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (project_id, project_name, description, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            
            print(f"  ✅ 專案已註冊: {project_name} ({project_id})")
            return True
            
        except Exception as e:
            print(f"  ❌ 專案註冊失敗: {e}")
            return False
    
    def log_mcp_usage(self, usage_record: MCPUsageRecord) -> int:
        """記錄MCP工具使用"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 插入使用記錄
            cursor.execute('''
                INSERT INTO mcp_usage_log 
                (project_name, tool_id, tool_name, usage_type, input_data, 
                 output_data, execution_time, success, error_message, user_context)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                usage_record.project_name,
                usage_record.tool_id,
                usage_record.tool_name,
                usage_record.usage_type,
                usage_record.input_data,
                usage_record.output_data,
                usage_record.execution_time,
                usage_record.success,
                usage_record.error_message,
                usage_record.user_context
            ))
            
            usage_id = cursor.lastrowid
            
            # 更新專案統計
            self._update_project_stats(cursor, usage_record.project_name)
            
            # 更新工具專案關聯
            self._update_tool_project_relation(cursor, usage_record)
            
            # 更新工具效能統計
            self._update_tool_performance(cursor, usage_record)
            
            conn.commit()
            conn.close()
            
            print(f"  📝 MCP使用記錄已儲存: ID={usage_id}")
            return usage_id
            
        except Exception as e:
            print(f"  ❌ MCP使用記錄失敗: {e}")
            return -1
    
    def _update_project_stats(self, cursor, project_name: str):
        """更新專案統計"""
        
        cursor.execute('''
            UPDATE mcp_projects 
            SET total_mcp_usage = total_mcp_usage + 1,
                last_used = CURRENT_TIMESTAMP
            WHERE project_name = ?
        ''', (project_name,))
    
    def _update_tool_project_relation(self, cursor, usage_record: MCPUsageRecord):
        """更新工具專案關聯"""
        
        # 查找專案ID
        cursor.execute('SELECT project_id FROM mcp_projects WHERE project_name = ?', 
                      (usage_record.project_name,))
        result = cursor.fetchone()
        
        if result:
            project_id = result[0]
            
            # 更新或插入關聯記錄
            cursor.execute('''
                INSERT OR IGNORE INTO mcp_tool_project_relations 
                (tool_id, project_id, usage_count, last_used, success_rate, average_execution_time)
                VALUES (?, ?, 0, CURRENT_TIMESTAMP, 1.0, 0.0)
            ''', (usage_record.tool_id, project_id))
            
            # 更新統計
            cursor.execute('''
                UPDATE mcp_tool_project_relations 
                SET usage_count = usage_count + 1,
                    last_used = CURRENT_TIMESTAMP,
                    average_execution_time = (
                        (average_execution_time * (usage_count - 1) + ?) / usage_count
                    )
                WHERE tool_id = ? AND project_id = ?
            ''', (usage_record.execution_time, usage_record.tool_id, project_id))
    
    def _update_tool_performance(self, cursor, usage_record: MCPUsageRecord):
        """更新工具效能統計"""
        
        today = datetime.now().date().isoformat()
        
        # 插入或更新今日統計
        cursor.execute('''
            INSERT OR IGNORE INTO mcp_tool_performance 
            (tool_id, date, total_usage, success_count, failure_count, 
             average_execution_time, total_execution_time)
            VALUES (?, ?, 0, 0, 0, 0.0, 0.0)
        ''', (usage_record.tool_id, today))
        
        # 更新統計
        success_increment = 1 if usage_record.success else 0
        failure_increment = 0 if usage_record.success else 1
        
        cursor.execute('''
            UPDATE mcp_tool_performance 
            SET total_usage = total_usage + 1,
                success_count = success_count + ?,
                failure_count = failure_count + ?,
                total_execution_time = total_execution_time + ?,
                average_execution_time = total_execution_time / total_usage
            WHERE tool_id = ? AND date = ?
        ''', (success_increment, failure_increment, usage_record.execution_time,
              usage_record.tool_id, today))
    
    def get_project_mcp_usage(self, project_name: str) -> Dict[str, Any]:
        """獲取專案MCP使用統計"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 專案基本資訊
        cursor.execute('''
            SELECT project_id, project_name, description, status, 
                   created_at, last_used, total_mcp_usage, primary_tools
            FROM mcp_projects 
            WHERE project_name = ?
        ''', (project_name,))
        
        project_info = cursor.fetchone()
        
        if not project_info:
            conn.close()
            return {'error': f'專案 {project_name} 不存在'}
        
        # 工具使用統計
        cursor.execute('''
            SELECT tool_id, tool_name, usage_type, COUNT(*) as usage_count,
                   AVG(execution_time) as avg_time,
                   SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as success_count,
                   SUM(CASE WHEN success = 0 THEN 1 ELSE 0 END) as failure_count
            FROM mcp_usage_log 
            WHERE project_name = ?
            GROUP BY tool_id, tool_name, usage_type
            ORDER BY usage_count DESC
        ''', (project_name,))
        
        tool_usage = cursor.fetchall()
        
        # 最近使用記錄
        cursor.execute('''
            SELECT tool_name, usage_type, success, execution_time, created_at
            FROM mcp_usage_log 
            WHERE project_name = ?
            ORDER BY created_at DESC
            LIMIT 10
        ''', (project_name,))
        
        recent_usage = cursor.fetchall()
        
        conn.close()
        
        return {
            'project_info': {
                'project_id': project_info[0],
                'project_name': project_info[1],
                'description': project_info[2],
                'status': project_info[3],
                'created_at': project_info[4],
                'last_used': project_info[5],
                'total_mcp_usage': project_info[6],
                'primary_tools': json.loads(project_info[7]) if project_info[7] else []
            },
            'tool_usage_stats': [
                {
                    'tool_id': row[0],
                    'tool_name': row[1],
                    'usage_type': row[2],
                    'usage_count': row[3],
                    'avg_execution_time': row[4],
                    'success_count': row[5],
                    'failure_count': row[6],
                    'success_rate': row[5] / (row[5] + row[6]) if (row[5] + row[6]) > 0 else 0
                }
                for row in tool_usage
            ],
            'recent_usage': [
                {
                    'tool_name': row[0],
                    'usage_type': row[1],
                    'success': bool(row[2]),
                    'execution_time': row[3],
                    'created_at': row[4]
                }
                for row in recent_usage
            ]
        }
    
    def get_all_projects_summary(self) -> List[Dict[str, Any]]:
        """獲取所有專案摘要"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.project_id, p.project_name, p.description, p.status,
                   p.total_mcp_usage, p.last_used,
                   COUNT(DISTINCT ul.tool_id) as unique_tools_used,
                   AVG(ul.execution_time) as avg_execution_time
            FROM mcp_projects p
            LEFT JOIN mcp_usage_log ul ON p.project_name = ul.project_name
            GROUP BY p.project_id, p.project_name, p.description, p.status,
                     p.total_mcp_usage, p.last_used
            ORDER BY p.total_mcp_usage DESC
        ''')
        
        projects = cursor.fetchall()
        conn.close()
        
        return [
            {
                'project_id': row[0],
                'project_name': row[1],
                'description': row[2],
                'status': row[3],
                'total_mcp_usage': row[4],
                'last_used': row[5],
                'unique_tools_used': row[6] or 0,
                'avg_execution_time': row[7] or 0.0
            }
            for row in projects
        ]
    
    def setup_current_project(self):
        """設定當前專案"""
        
        print("🏗️ 設定當前專案MCP追蹤")
        
        # 註冊主要專案
        projects = [
            {
                'project_id': 'excel_report_converter',
                'project_name': 'Excel報表轉換系統',
                'description': '監造與營造報表處理和分析系統'
            },
            {
                'project_id': 'template_based_converter',
                'project_name': 'Template-Based Converter',
                'description': '基於範本的高效轉換系統'
            },
            {
                'project_id': 'mcp_integration',
                'project_name': 'MCP工具箱整合',
                'description': 'Model Context Protocol工具整合和管理'
            }
        ]
        
        for project in projects:
            self.register_project(
                project['project_id'],
                project['project_name'],
                project['description']
            )
        
        print("  ✅ 當前專案MCP追蹤已設定")

def main():
    """主函數"""
    
    print("🚀 MCP專案追蹤系統")
    print("=" * 40)
    print("🎯 目標: 建立MCP工具使用記錄和專案關聯追蹤")
    
    tracking_system = MCPProjectTrackingSystem()
    
    # 設定當前專案
    tracking_system.setup_current_project()
    
    # 示範使用記錄
    print("\n📝 示範MCP使用記錄")
    
    sample_usage = MCPUsageRecord(
        project_name="Excel報表轉換系統",
        tool_id="fixed_content_analyzer",
        tool_name="固定內容分析器",
        usage_type="analysis",
        input_data="監造日報範本分析",
        output_data="識別8個動態占位符",
        execution_time=2.5,
        success=True,
        user_context="範本內容分析階段"
    )
    
    usage_id = tracking_system.log_mcp_usage(sample_usage)
    
    # 查看專案統計
    print("\n📊 專案MCP使用統計")
    stats = tracking_system.get_project_mcp_usage("Excel報表轉換系統")
    
    if 'error' not in stats:
        project_info = stats['project_info']
        print(f"  專案: {project_info['project_name']}")
        print(f"  總使用次數: {project_info['total_mcp_usage']}")
        print(f"  最後使用: {project_info['last_used']}")
        
        if stats['tool_usage_stats']:
            print(f"  工具使用統計:")
            for tool_stat in stats['tool_usage_stats']:
                print(f"    • {tool_stat['tool_name']}: {tool_stat['usage_count']}次")
    
    # 所有專案摘要
    print("\n📋 所有專案摘要")
    all_projects = tracking_system.get_all_projects_summary()
    
    for project in all_projects:
        print(f"  • {project['project_name']}: {project['total_mcp_usage']}次使用")
    
    print("\n🎉 MCP專案追蹤系統建立完成！")
    
    return tracking_system

if __name__ == '__main__':
    main()