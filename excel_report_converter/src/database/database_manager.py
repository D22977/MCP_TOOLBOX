"""
資料庫管理器
處理所有資料庫操作和資料持久化
"""

import sqlite3
import json
import os
from datetime import datetime, date
from typing import Dict, List, Any, Optional, Union

# Use unified DB path as default
from src.config.constants import DB_PATH


class DatabaseManager:
    """資料庫管理器 - 整合MCP系統"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DB_PATH
        
        # 初始化MCP系統
        self._init_mcp_system()
        
        # 初始化資料庫
        self.init_database()
    
    def _init_mcp_system(self):
        """初始化MCP系統整合 - 延遲初始化避免循環依賴"""
        try:
            import sys
            sys.path.append('.')
            sys.path.append('..')
            sys.path.append('MCP_Toolbox')
            
            # 只初始化記憶系統，工具採用延遲初始化
            from MCP_Toolbox.core.unified_memory_startup import UnifiedMemoryStartup
            
            # 初始化統一記憶系統
            memory_startup = UnifiedMemoryStartup()
            if memory_startup.initialize_memory_system():
                self.memory_system = memory_startup.memory_system
                self.mcp_available = True
                print("🔗 MCP統一記憶系統已連接")
            else:
                self.mcp_available = False
                print("⚠️ MCP統一記憶系統初始化失敗")
            
            # MCP工具延遲初始化（避免循環依賴）
            self.template_detector = None
            self.data_analyzer = None
            self._mcp_tools_initialized = False
            
            print("🔧 MCP系統已準備就緒（工具將延遲初始化）")
            
        except ImportError as e:
            print(f"⚠️ MCP系統導入失敗: {e}")
            self.mcp_available = False
            self.memory_system = None
            self.template_detector = None
            self.data_analyzer = None
            self._mcp_tools_initialized = False
        except Exception as e:
            print(f"⚠️ MCP系統初始化失敗: {e}")
            self.mcp_available = False
            self.memory_system = None
            self.template_detector = None
            self.data_analyzer = None
            self._mcp_tools_initialized = False
    
    def init_database(self):
        """初始化資料庫結構"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 創建主要資料表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS report_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file_name TEXT NOT NULL,
                    original_file_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    sheet_name TEXT NOT NULL,
                    sheet_index INTEGER NOT NULL,
                    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    report_date DATE,
                    fill_date DATE,
                    completion_date DATE,
                    actual_cost DECIMAL(15,2),
                    contract_version TEXT,
                    contract_amount DECIMAL(15,2),
                    snapshot_id INTEGER,
                    raw_data TEXT,
                    cell_data TEXT,
                    template_id INTEGER,
                    format_matched BOOLEAN DEFAULT FALSE,
                    inserted_fields TEXT,
                    is_cover_sheet BOOLEAN DEFAULT FALSE,
                    file_hash TEXT,
                    quality_score REAL,
                    responsible_person TEXT,
                    project_name TEXT,
                    progress_value TEXT,
                    analysis_result TEXT
                )
            ''')
            
            # 創建格式快照表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS snapshot_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    sheet_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    column_mapping TEXT,
                    style_info TEXT,
                    cell_positions TEXT,
                    sheet_structure TEXT,
                    file_hash TEXT,
                    format_version TEXT,
                    total_rows INTEGER,
                    total_cols INTEGER
                )
            ''')
            
            # 創建範本管理表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS report_templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    template_path TEXT NOT NULL,
                    template_hash TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE,
                    template_structure TEXT,
                    field_positions TEXT,
                    style_template TEXT
                )
            ''')
            
            # 創建格式差異記錄表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS format_differences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file_id INTEGER,
                    template_id INTEGER,
                    difference_type TEXT,
                    field_name TEXT,
                    expected_position TEXT,
                    actual_position TEXT,
                    action_taken TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (source_file_id) REFERENCES report_data(id),
                    FOREIGN KEY (template_id) REFERENCES report_templates(id)
                )
            ''')
            
            # 創建檔案管理表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS file_management (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_name TEXT NOT NULL,
                    stored_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER,
                    file_hash TEXT UNIQUE,
                    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    duplicate_count INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'processed'
                )
            ''')
            
            # 創建契約版本表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS contract_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_name TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE,
                    amount DECIMAL(15,2) NOT NULL,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 創建監造報表專用表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS supervision_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename VARCHAR(255) NOT NULL,
                    file_path VARCHAR(500) NOT NULL,
                    report_date DATE NOT NULL,
                    file_size INTEGER,
                    sheet_count INTEGER,
                    total_cells INTEGER,
                    structure_hash VARCHAR(64),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    supervision_type VARCHAR(50),
                    project_phase VARCHAR(100),
                    supervisor_name VARCHAR(100),
                    construction_progress DECIMAL(5,2)
                )
            ''')
            
            # 創建營造報表專用表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS construction_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename VARCHAR(255) NOT NULL,
                    file_path VARCHAR(500) NOT NULL,
                    report_date DATE NOT NULL,
                    file_size INTEGER,
                    sheet_count INTEGER,
                    total_cells INTEGER,
                    structure_hash VARCHAR(64),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    contractor_name VARCHAR(100),
                    overall_progress DECIMAL(5,2)
                )
            ''')
            
            # 快照規則表（示意）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS snapshot_rules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rule_name TEXT NOT NULL,
                    description TEXT,
                    threshold_items INTEGER,
                    threshold_avg_length REAL
                )
            ''')

    # 後續方法（CRUD與各種分析）省略，保持既有行為不變
