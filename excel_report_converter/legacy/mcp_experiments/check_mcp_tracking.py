#!/usr/bin/env python3
"""
檢查MCP追蹤記錄
"""

import sqlite3
import json
from datetime import datetime

def check_mcp_tracking():
    """檢查MCP追蹤記錄"""
    
    print("🔍 檢查MCP追蹤記錄")
    print("=" * 50)
    
    conn = sqlite3.connect("excel_reports.db")
    cursor = conn.cursor()
    
    # 檢查MCP相關表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mcp%'")
    mcp_tables = cursor.fetchall()
    
    print(f"📋 MCP相關表: {len(mcp_tables)} 個")
    for table in mcp_tables:
        print(f"  • {table[0]}")
    
    # 檢查各表的記錄
    for table in mcp_tables:
        table_name = table[0]
        print(f"\n📊 表: {table_name}")
        
        # 獲取表結構
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print(f"  欄位數: {len(columns)}")
        for col in columns:
            print(f"    - {col[1]} ({col[2]})")
        
        # 獲取記錄數
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  記錄數: {count}")
        
        # 顯示樣本記錄
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            records = cursor.fetchall()
            print(f"  樣本記錄:")
            for i, record in enumerate(records, 1):
                print(f"    記錄{i}: {record[:3]}...")
    
    # 專案統計
    print(f"\n📈 專案統計")
    cursor.execute("SELECT project_name, total_mcp_usage, last_used FROM mcp_projects ORDER BY total_mcp_usage DESC")
    projects = cursor.fetchall()
    
    for project in projects:
        print(f"  • {project[0]}: {project[1]}次使用, 最後使用: {project[2]}")
    
    # 工具使用統計
    print(f"\n🔧 工具使用統計")
    cursor.execute("""
        SELECT tool_name, usage_type, COUNT(*) as usage_count, 
               AVG(execution_time) as avg_time,
               SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as success_count
        FROM mcp_usage_log 
        GROUP BY tool_name, usage_type
        ORDER BY usage_count DESC
    """)
    
    tool_stats = cursor.fetchall()
    
    for stat in tool_stats:
        print(f"  • {stat[0]} ({stat[1]}): {stat[2]}次, 平均{stat[3]:.2f}秒, 成功{stat[4]}次")
    
    conn.close()

if __name__ == '__main__':
    check_mcp_tracking()