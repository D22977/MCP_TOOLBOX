#!/usr/bin/env python3
"""
MCP 資料庫管理器
"""

import sqlite3
from datetime import datetime

class DatabaseManager:
    """資料庫管理器 - 處理資料庫操作"""
    
    def __init__(self, conn):
        self.conn = conn
    
    def create_tables(self):
        """創建所有必要的表結構"""
        cursor = self.conn.cursor()
        
        # 創建 agents 表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                role_type TEXT,
                role_level TEXT,
                status TEXT DEFAULT 'available',
                last_heartbeat DATETIME
            )
        ''')
        
        # 創建 tasks_enhanced 表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks_enhanced (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                task_type TEXT,
                priority INTEGER,
                status TEXT DEFAULT 'pending',
                assigned_agent TEXT,
                project_id INTEGER,
                estimated_hours REAL,
                actual_hours REAL,
                result_file TEXT,
                created_at DATETIME,
                updated_at DATETIME,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')

        # 創建 projects 表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                status TEXT,
                priority INTEGER,
                project_manager TEXT,
                created_at DATETIME
            )
        ''')

        # 創建 project_progress_log 表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS project_progress_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                project_phase TEXT,
                current_status TEXT,
                log_date DATETIME,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')

        self.conn.commit()
        print("✅ 所有必要的表結構已創建或已存在。")

    def get_table_info(self):
        """獲取資料庫表格信息"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        table_info = {}
        for table in tables:
            table_name = table['name']
            cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
            count = cursor.fetchone()['count']
            table_info[table_name] = count
        
        return table_info
    
    def optimize_database(self):
        """優化資料庫性能"""
        cursor = self.conn.cursor()
        cursor.execute("VACUUM")
        cursor.execute("ANALYZE")
        self.conn.commit()
        return True

    def get_schema(self):
        """獲取資料庫的完整 schema"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table';")
        return [row['sql'] for row in cursor.fetchall()]