"""
資料庫模型
定義所有資料表的 Python 類別和操作方法
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

# 匯入新的資料庫管理器
from .database_manager import DatabaseManager as NewDatabaseManager

# 為了向後相容，保留原有的類別名稱
DatabaseManager = NewDatabaseManager


class LegacyDatabaseManager:
    """資料庫管理器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化資料庫結構"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 報表資料表
            cursor.execute("""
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
                    template_id INTEGER,
                    format_matched BOOLEAN DEFAULT FALSE,
                    inserted_fields TEXT,
                    raw_data TEXT,
                    cell_data TEXT,
                    is_cover_sheet BOOLEAN DEFAULT FALSE,
                    file_hash TEXT
                )
            """)
            
            # 範本管理表
            cursor.execute("""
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
            """)
            
            # 格式差異記錄表
            cursor.execute("""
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
            """)
            
            # 契約版本表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contract_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_name TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE,
                    amount DECIMAL(15,2) NOT NULL,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 監造報表資料表 (新增)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS supervision_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file_name TEXT NOT NULL,
                    report_date DATE NOT NULL,
                    supervising_engineer TEXT,
                    weather TEXT,
                    project_progress REAL,
                    key_work_items TEXT,
                    inspections_and_audits TEXT,
                    linked_construction_report_id INTEGER,
                    file_hash TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (linked_construction_report_id) REFERENCES report_data(id)
                )
            """)
            
            # 插入預設契約版本
            cursor.execute("SELECT COUNT(*) FROM contract_versions")
            if cursor.fetchone()[0] == 0:
                cursor.executemany("""
                    INSERT INTO contract_versions (version_name, start_date, end_date, amount, description)
                    VALUES (?, ?, ?, ?, ?)
                """, [
                    ('V1', '1900-01-01', '2024-03-26', 259250000, '第一版契約'),
                    ('V2', '2024-03-27', '2025-05-19', 259055906, '第二版契約'),
                    ('V3', '2025-05-20', '2099-12-31', 259250000, '第三版契約')
                ])
            
            conn.commit()


class SupervisionReport:
    """監造報表模型"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create(self, data: Dict[str, Any]) -> int:
        """建立新的監造報表記錄"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO supervision_reports 
                (source_file_name, report_date, supervising_engineer, weather, 
                 project_progress, key_work_items, inspections_and_audits, 
                 linked_construction_report_id, file_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('source_file_name'),
                data.get('report_date'),
                data.get('supervising_engineer'),
                data.get('weather'),
                data.get('project_progress'),
                json.dumps(data.get('key_work_items', [])),
                json.dumps(data.get('inspections_and_audits', [])),
                data.get('linked_construction_report_id'),
                data.get('file_hash')
            ))
            
            return cursor.lastrowid
            
    def get_by_date(self, report_date: str) -> Optional[Dict[str, Any]]:
        """根據日期獲取監造報表"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM supervision_reports WHERE report_date = ? ORDER BY created_at DESC LIMIT 1", (report_date,))
            row = cursor.fetchone()
            
            if row:
                columns = [description[0] for description in cursor.description]
                result = dict(zip(columns, row))
                
                # 解析 JSON 欄位
                for field in ['key_work_items', 'inspections_and_audits']:
                    if result.get(field):
                        result[field] = json.loads(result[field])
                
                return result
            return None


class ReportData:
    """報表資料模型"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create(self, data: Dict[str, Any]) -> int:
        """建立新的報表資料記錄"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO report_data 
                (source_file_name, original_file_name, report_type, sheet_name, 
                 sheet_index, report_date, fill_date, completion_date, actual_cost, 
                 contract_version, contract_amount, template_id, format_matched, 
                 inserted_fields, raw_data, cell_data, is_cover_sheet, file_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('source_file_name'),
                data.get('original_file_name'),
                data.get('report_type'),
                data.get('sheet_name'),
                data.get('sheet_index'),
                data.get('report_date'),
                data.get('fill_date'),
                data.get('completion_date'),
                data.get('actual_cost'),
                data.get('contract_version'),
                data.get('contract_amount'),
                data.get('template_id'),
                data.get('format_matched', False),
                json.dumps(data.get('inserted_fields', {})),
                json.dumps(data.get('raw_data', {})),
                json.dumps(data.get('cell_data', {})),
                data.get('is_cover_sheet', False),
                data.get('file_hash')
            ))
            
            return cursor.lastrowid
    
    def get_by_id(self, report_id: int) -> Optional[Dict[str, Any]]:
        """根據 ID 獲取報表資料"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM report_data WHERE id = ?", (report_id,))
            row = cursor.fetchone()
            
            if row:
                columns = [description[0] for description in cursor.description]
                result = dict(zip(columns, row))
                
                # 解析 JSON 欄位
                for field in ['inserted_fields', 'raw_data', 'cell_data']:
                    if result.get(field):
                        result[field] = json.loads(result[field])
                
                return result
            return None
    
    def query(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """查詢報表資料"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM report_data WHERE 1=1"
            params = []
            
            if filters:
                if filters.get('report_type'):
                    query += " AND report_type = ?"
                    params.append(filters['report_type'])
                
                if filters.get('start_date'):
                    query += " AND fill_date >= ?"
                    params.append(filters['start_date'])
                
                if filters.get('end_date'):
                    query += " AND fill_date <= ?"
                    params.append(filters['end_date'])
                
                if filters.get('file_hash'):
                    query += " AND file_hash = ?"
                    params.append(filters['file_hash'])
            
            query += " ORDER BY imported_at DESC"
            
            cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            
            results = []
            for row in cursor.fetchall():
                result = dict(zip(columns, row))
                
                # 解析 JSON 欄位
                for field in ['inserted_fields', 'raw_data', 'cell_data']:
                    if result.get(field):
                        try:
                            result[field] = json.loads(result[field])
                        except:
                            result[field] = {}
                
                results.append(result)
            
            return results


class ReportTemplate:
    """報表範本模型"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create(self, data: Dict[str, Any]) -> int:
        """建立新的範本記錄"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO report_templates 
                (template_name, report_type, template_path, template_hash, 
                 template_structure, field_positions, style_template, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('template_name'),
                data.get('report_type'),
                data.get('template_path'),
                data.get('template_hash'),
                json.dumps(data.get('template_structure', {})),
                json.dumps(data.get('field_positions', {})),
                json.dumps(data.get('style_template', {})),
                data.get('is_active', True)
            ))
            
            return cursor.lastrowid
    
    def get_by_type(self, report_type: str) -> Optional[Dict[str, Any]]:
        """根據報表類型獲取活躍的範本"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM report_templates 
                WHERE report_type = ? AND is_active = 1 
                ORDER BY created_at DESC LIMIT 1
            """, (report_type,))
            row = cursor.fetchone()
            
            if row:
                columns = [description[0] for description in cursor.description]
                result = dict(zip(columns, row))
                
                # 解析 JSON 欄位
                for field in ['template_structure', 'field_positions', 'style_template']:
                    if result.get(field):
                        result[field] = json.loads(result[field])
                
                return result
            return None
    
    def get_all_active(self) -> List[Dict[str, Any]]:
        """獲取所有活躍範本"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM report_templates WHERE is_active = 1 ORDER BY report_type, created_at DESC")
            columns = [description[0] for description in cursor.description]
            
            results = []
            for row in cursor.fetchall():
                result = dict(zip(columns, row))
                
                # 解析 JSON 欄位
                for field in ['template_structure', 'field_positions', 'style_template']:
                    if result.get(field):
                        try:
                            result[field] = json.loads(result[field])
                        except:
                            result[field] = {}
                
                results.append(result)
            
            return results


class FormatDifference:
    """格式差異模型"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create(self, data: Dict[str, Any]) -> int:
        """記錄格式差異"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO format_differences 
                (source_file_id, template_id, difference_type, field_name, 
                 expected_position, actual_position, action_taken)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('source_file_id'),
                data.get('template_id'),
                data.get('difference_type'),
                data.get('field_name'),
                data.get('expected_position'),
                data.get('actual_position'),
                data.get('action_taken')
            ))
            
            return cursor.lastrowid
    
    def get_by_file(self, source_file_id: int) -> List[Dict[str, Any]]:
        """獲取檔案的所有格式差異"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM format_differences WHERE source_file_id = ?", (source_file_id,))
            columns = [description[0] for description in cursor.description]
            
            return [dict(zip(columns, row)) for row in cursor.fetchall()]


class ContractVersion:
    """契約版本模型"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def get_by_date(self, date_str: str) -> Optional[Dict[str, Any]]:
        """根據日期獲取契約版本"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM contract_versions
                WHERE ? BETWEEN start_date AND end_date
            """, (date_str,))
            row = cursor.fetchone()
            
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            return None
    
    def get_all(self) -> List[Dict[str, Any]]:
        """獲取所有契約版本"""
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM contract_versions ORDER BY start_date")
            columns = [description[0] for description in cursor.description]
            
            return [dict(zip(columns, row)) for row in cursor.fetchall()]