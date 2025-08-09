"""
資料庫管理器
處理所有資料庫操作和資料持久化
"""

import sqlite3
import json
import os
from datetime import datetime, date
from typing import Dict, List, Any, Optional, Union


class DatabaseManager:
    """資料庫管理器 - 整合MCP系統"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        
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
                    construction_progress DECIMAL(5,2),
                    quality_rating INTEGER,
                    related_construction_report_id INTEGER,
                    raw_data TEXT,
                    cell_data TEXT,
                    analysis_result TEXT,
                    FOREIGN KEY (related_construction_report_id) REFERENCES report_data(id)
                )
            ''')
            
            # 創建監造與營造報表差異分析表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS supervision_construction_diff (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    target_date DATE NOT NULL,
                    supervision_report_id INTEGER,
                    construction_report_id INTEGER,
                    diff_type VARCHAR(50),
                    diff_severity INTEGER,
                    diff_details TEXT,
                    similarity_score DECIMAL(5,4),
                    structure_changes TEXT,
                    field_differences TEXT,
                    data_inconsistencies TEXT,
                    FOREIGN KEY (supervision_report_id) REFERENCES supervision_reports(id),
                    FOREIGN KEY (construction_report_id) REFERENCES report_data(id)
                )
            ''')
            
            # 創建監造報表範本分類表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS supervision_template_classifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_name VARCHAR(255) NOT NULL,
                    template_hash VARCHAR(64) UNIQUE,
                    supervision_type VARCHAR(50),
                    structure_pattern TEXT,
                    representative_report_id INTEGER,
                    similar_reports_count INTEGER DEFAULT 1,
                    first_seen_date DATE,
                    last_seen_date DATE,
                    related_construction_template_id INTEGER,
                    FOREIGN KEY (representative_report_id) REFERENCES supervision_reports(id),
                    FOREIGN KEY (related_construction_template_id) REFERENCES report_templates(id)
                )
            ''')
            
            # 創建日期差異統計表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS date_diff_statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_date DATE NOT NULL,
                    supervision_reports_count INTEGER DEFAULT 0,
                    construction_reports_count INTEGER DEFAULT 0,
                    total_comparisons INTEGER DEFAULT 0,
                    significant_diffs INTEGER DEFAULT 0,
                    new_templates_found INTEGER DEFAULT 0,
                    avg_similarity_score DECIMAL(5,4),
                    daily_report_diffs INTEGER DEFAULT 0,
                    weekly_report_diffs INTEGER DEFAULT 0,
                    monthly_report_diffs INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # === 新增：完整資料驗證支援表格 ===
            
            # 完整儲存格資料表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS complete_cell_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    sheet_name TEXT NOT NULL,
                    row_index INTEGER NOT NULL,
                    column_index INTEGER NOT NULL,
                    cell_address TEXT NOT NULL,
                    cell_value TEXT,
                    cell_type TEXT,
                    cell_format TEXT,
                    cell_style TEXT,
                    font_info TEXT,
                    alignment_info TEXT,
                    border_info TEXT,
                    fill_info TEXT,
                    is_merged BOOLEAN DEFAULT FALSE,
                    merge_range TEXT,
                    formula TEXT,
                    hyperlink TEXT,
                    comment TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(file_name, sheet_name, row_index, column_index)
                )
            ''')
            
            # 工作表結構資訊表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sheet_structure (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    sheet_name TEXT NOT NULL,
                    sheet_index INTEGER NOT NULL,
                    total_rows INTEGER NOT NULL,
                    total_columns INTEGER NOT NULL,
                    used_range TEXT,
                    max_row INTEGER,
                    max_column INTEGER,
                    sheet_properties TEXT,
                    print_settings TEXT,
                    protection_info TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(file_name, sheet_name)
                )
            ''')
            
            # 檔案完整元資料表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS file_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL UNIQUE,
                    file_path TEXT NOT NULL,
                    file_size INTEGER,
                    file_hash TEXT,
                    file_type TEXT,
                    created_date TIMESTAMP,
                    modified_date TIMESTAMP,
                    total_sheets INTEGER,
                    total_cells INTEGER,
                    workbook_properties TEXT,
                    custom_properties TEXT,
                    report_type TEXT,
                    report_date DATE,
                    processing_status TEXT DEFAULT 'pending',
                    validation_status TEXT DEFAULT 'not_validated',
                    accuracy_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 驗證結果表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS validation_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    validation_type TEXT NOT NULL,
                    original_file_path TEXT,
                    rebuilt_file_path TEXT,
                    total_cells INTEGER,
                    different_cells INTEGER,
                    accuracy_score REAL,
                    processing_time REAL,
                    validation_details TEXT,
                    differences_summary TEXT,
                    validation_status TEXT,
                    error_message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_name) REFERENCES file_metadata(file_name)
                )
            ''')
            
            # 儲存格差異記錄表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cell_differences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    validation_id INTEGER NOT NULL,
                    sheet_name TEXT NOT NULL,
                    row_index INTEGER NOT NULL,
                    column_index INTEGER NOT NULL,
                    cell_address TEXT NOT NULL,
                    original_value TEXT,
                    rebuilt_value TEXT,
                    original_format TEXT,
                    rebuilt_format TEXT,
                    difference_type TEXT,
                    severity TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (validation_id) REFERENCES validation_results(id)
                )
            ''')
            
            # 插入預設契約版本資料
            cursor.execute('''
                INSERT OR IGNORE INTO contract_versions (version_name, start_date, end_date, amount, description) VALUES
                ('V1', '1900-01-01', '2024-03-26', 259250000, '第一版契約'),
                ('V2', '2024-03-27', '2025-05-19', 259055906, '第二版契約'),
                ('V3', '2025-05-20', '2099-12-31', 259250000, '第三版契約')
            ''')
            
            # 創建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_report_type ON report_data(report_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_fill_date ON report_data(fill_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_file_name ON report_data(source_file_name)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_file_hash ON report_data(file_hash)')
            
            # 創建監造報表相關索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_supervision_report_date ON supervision_reports(report_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_supervision_type ON supervision_reports(supervision_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_supervision_structure_hash ON supervision_reports(structure_hash)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_diff_target_date ON supervision_construction_diff(target_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_diff_type ON supervision_construction_diff(diff_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_date_stats_analysis_date ON date_diff_statistics(analysis_date)')
            
            # === 新增：完整資料驗證索引 ===
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cell_file_sheet ON complete_cell_data(file_name, sheet_name)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cell_position ON complete_cell_data(row_index, column_index)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cell_address ON complete_cell_data(cell_address)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sheet_file ON sheet_structure(file_name)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_file_metadata_hash ON file_metadata(file_hash)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_file_metadata_type ON file_metadata(report_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_validation_file ON validation_results(file_name)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_validation_status ON validation_results(validation_status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_diff_validation ON cell_differences(validation_id)')
            
            conn.commit()
    
    def save_analysis_result(self, analysis_result: Dict[str, Any]) -> int:
        """儲存分析結果到資料庫"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            file_info = analysis_result.get('file_info', {})
            key_data = analysis_result.get('key_data', {})
            contract_info = analysis_result.get('contract_info', {})
            
            # 先儲存檔案管理記錄
            cursor.execute('''
                INSERT OR REPLACE INTO file_management 
                (original_name, stored_name, file_path, file_size, file_hash, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                file_info.get('filename', ''),
                file_info.get('filename', ''),
                file_info.get('filepath', ''),
                file_info.get('file_size', 0),
                file_info.get('file_hash', ''),
                'processed'
            ))
            
            # 為每個工作表創建記錄
            record_ids = []
            for sheet in analysis_result.get('sheets_analysis', []):
                # 擷取關鍵資料值
                fill_date = self._extract_field_value(key_data.get('fill_date'))
                completion_date = self._extract_field_value(key_data.get('completion_date'))
                actual_cost = self._extract_numeric_value(key_data.get('actual_cost'))
                responsible_person = self._extract_field_value(key_data.get('responsible_person'))
                project_name = self._extract_field_value(key_data.get('project_name'))
                progress_value = self._extract_field_value(key_data.get('progress'))
                
                cursor.execute('''
                    INSERT INTO report_data (
                        source_file_name, original_file_name, report_type, sheet_name, sheet_index,
                        report_date, fill_date, completion_date, actual_cost, contract_version, contract_amount,
                        raw_data, cell_data, is_cover_sheet, file_hash, quality_score,
                        responsible_person, project_name, progress_value, analysis_result
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    file_info.get('filename', ''),
                    file_info.get('filename', ''),
                    analysis_result.get('report_type', ''),
                    sheet.get('sheet_name', ''),
                    sheet.get('sheet_index', 0),
                    fill_date,  # report_date 使用 fill_date
                    fill_date,
                    completion_date,
                    actual_cost,
                    contract_info.get('version', ''),
                    contract_info.get('amount', 0),
                    json.dumps(sheet.get('cell_data', {}), ensure_ascii=False),
                    json.dumps(sheet.get('cell_data', {}), ensure_ascii=False),
                    sheet.get('is_cover', False),
                    file_info.get('file_hash', ''),
                    analysis_result.get('quality_score', 0),
                    responsible_person,
                    project_name,
                    progress_value,
                    json.dumps(analysis_result, ensure_ascii=False, default=str)
                ))
                
                record_ids.append(cursor.lastrowid)
                
                # 儲存格式快照
                cursor.execute('''
                    INSERT INTO snapshot_log (
                        file_name, sheet_name, report_type, column_mapping, style_info,
                        cell_positions, sheet_structure, file_hash, total_rows, total_cols
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    file_info.get('filename', ''),
                    sheet.get('sheet_name', ''),
                    analysis_result.get('report_type', ''),
                    json.dumps(sheet.get('cell_data', {}), ensure_ascii=False),
                    json.dumps(sheet.get('style_data', {}), ensure_ascii=False),
                    json.dumps(sheet.get('key_fields', {}), ensure_ascii=False),
                    json.dumps(sheet.get('dimensions', {}), ensure_ascii=False),
                    file_info.get('file_hash', ''),
                    sheet.get('dimensions', {}).get('max_row', 0),
                    sheet.get('dimensions', {}).get('max_column', 0)
                ))
            
            conn.commit()
            
            # 記錄到MCP記憶系統
            if self.mcp_available and record_ids:
                self._record_to_mcp_memory(analysis_result, record_ids[0])
            
            return record_ids[0] if record_ids else 0
    
    def query_reports(self, report_type: str = None, date_from: str = None, 
                     date_to: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """查詢報表記錄"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 構建查詢條件
            conditions = []
            params = []
            
            if report_type:
                conditions.append("report_type = ?")
                params.append(report_type)
            
            if date_from:
                conditions.append("fill_date >= ?")
                params.append(date_from)
            
            if date_to:
                conditions.append("fill_date <= ?")
                params.append(date_to)
            
            # 只查詢非封面工作表
            conditions.append("is_cover_sheet = FALSE")
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            
            query = f'''
                SELECT 
                    id, source_file_name as filename, report_type, fill_date, 
                    completion_date, actual_cost, contract_version, contract_amount,
                    quality_score, responsible_person, project_name, progress_value,
                    imported_at
                FROM report_data 
                WHERE {where_clause}
                ORDER BY imported_at DESC 
                LIMIT ?
            '''
            
            params.append(limit)
            cursor.execute(query, params)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_statistics(self) -> Dict[str, Any]:
        """獲取統計資訊"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 總記錄數
            cursor.execute("SELECT COUNT(*) FROM report_data WHERE is_cover_sheet = FALSE")
            total_records = cursor.fetchone()[0]
            
            # 按類型統計
            cursor.execute('''
                SELECT report_type, COUNT(*) 
                FROM report_data 
                WHERE is_cover_sheet = FALSE 
                GROUP BY report_type
            ''')
            type_stats = dict(cursor.fetchall())
            
            # 平均品質分數
            cursor.execute('''
                SELECT AVG(quality_score) 
                FROM report_data 
                WHERE is_cover_sheet = FALSE AND quality_score > 0
            ''')
            avg_quality = cursor.fetchone()[0] or 0
            
            # 契約版本分布
            cursor.execute('''
                SELECT contract_version, COUNT(*) 
                FROM report_data 
                WHERE is_cover_sheet = FALSE AND contract_version != '' 
                GROUP BY contract_version
            ''')
            contract_distribution = dict(cursor.fetchall())
            
            # 最近處理的檔案
            cursor.execute('''
                SELECT source_file_name, imported_at, quality_score
                FROM report_data 
                WHERE is_cover_sheet = FALSE 
                ORDER BY imported_at DESC 
                LIMIT 5
            ''')
            recent_files = [
                {'filename': row[0], 'imported_at': row[1], 'quality_score': row[2]}
                for row in cursor.fetchall()
            ]
            
            return {
                'total_records': total_records,
                'daily_reports': type_stats.get('daily', 0),
                'weekly_reports': type_stats.get('weekly', 0),
                'monthly_reports': type_stats.get('monthly', 0),
                'unknown_reports': type_stats.get('unknown', 0),
                'average_quality_score': round(avg_quality, 2),
                'contract_distribution': contract_distribution,
                'recent_files': recent_files,
                'database_size_mb': round(os.path.getsize(self.db_path) / 1024 / 1024, 2) if os.path.exists(self.db_path) else 0
            }
    
    def get_report_by_id(self, record_id: int) -> Optional[Dict[str, Any]]:
        """根據 ID 獲取報表記錄"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM report_data WHERE id = ?
            ''', (record_id,))
            
            row = cursor.fetchone()
            if row:
                result = dict(row)
                # 解析 JSON 欄位
                if result.get('analysis_result'):
                    try:
                        result['analysis_result'] = json.loads(result['analysis_result'])
                    except json.JSONDecodeError:
                        pass
                
                return result
            
            return None
    
    def delete_report(self, record_id: int) -> bool:
        """刪除報表記錄"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 刪除相關的格式差異記錄
            cursor.execute('DELETE FROM format_differences WHERE source_file_id = ?', (record_id,))
            
            # 刪除主記錄
            cursor.execute('DELETE FROM report_data WHERE id = ?', (record_id,))
            
            conn.commit()
            return cursor.rowcount > 0
    
    def update_template_matching(self, record_id: int, template_id: int, format_matched: bool):
        """更新範本匹配狀態"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE report_data 
                SET template_id = ?, format_matched = ? 
                WHERE id = ?
            ''', (template_id, format_matched, record_id))
            
            conn.commit()
    
    def _extract_field_value(self, field_data: Optional[Dict[str, Any]]) -> Optional[str]:
        """從欄位資料中擷取值"""
        if not field_data:
            return None
        
        value = field_data.get('value')
        if value:
            return str(value).strip()
        
        return None
    
    def _extract_numeric_value(self, field_data: Optional[Dict[str, Any]]) -> Optional[float]:
        """從欄位資料中擷取數值"""
        if not field_data:
            return None
        
        value = field_data.get('value')
        if value:
            try:
                # 移除常見的非數字字符
                import re
                cleaned = re.sub(r'[,\s$￥%]', '', str(value))
                return float(cleaned)
            except (ValueError, TypeError):
                pass
        
        return None
    
    def backup_database(self, backup_path: str) -> bool:
        """備份資料庫"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception:
            return False
    
    def restore_database(self, backup_path: str) -> bool:
        """還原資料庫"""
        try:
            import shutil
            shutil.copy2(backup_path, self.db_path)
            return True
        except Exception:
            return False
    
    def save_supervision_report(self, supervision_data: Dict[str, Any]) -> List[int]:
        """儲存監造報表資料到資料庫"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            file_info = supervision_data.get('file_info', {})
            key_data = supervision_data.get('key_data', {})
            
            # 提取監造報表特有資料 - 使用智能分析
            supervision_type = self._determine_supervision_type(
                file_info.get('filename', ''), 
                file_info.get('filepath', '')
            )
            supervisor_name = self._extract_field_value(key_data.get('supervisor_name'))
            construction_progress = self._extract_numeric_value(key_data.get('construction_progress'))
            quality_rating = self._extract_numeric_value(key_data.get('quality_rating'))
            
            # 智能日期提取 - 以日期為主要KEY
            report_date = self._extract_field_value(key_data.get('report_date'))
            
            if not report_date:
                # 優先從檔案名稱提取日期
                report_date = self._extract_date_from_filename(file_info.get('filename', ''))
            
            if not report_date:
                # 如果還是無法提取，嘗試從檔案內容中讀取
                report_date = self._extract_date_from_content(supervision_data)
            
            if not report_date:
                # 最後使用檔案修改時間
                import os
                try:
                    file_mtime = os.path.getmtime(file_info.get('filepath', ''))
                    from datetime import datetime
                    report_date = datetime.fromtimestamp(file_mtime).strftime('%Y-%m-%d')
                except:
                    # 真的無法取得日期時才使用當前日期
                    report_date = datetime.now().strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO supervision_reports (
                    filename, file_path, report_date, file_size, sheet_count, total_cells,
                    structure_hash, supervision_type, project_phase, supervisor_name,
                    construction_progress, quality_rating, raw_data, cell_data, analysis_result
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                file_info.get('filename', ''),
                file_info.get('filepath', ''),
                report_date,
                file_info.get('file_size', 0),
                len(supervision_data.get('sheets_analysis', [])),
                sum(sheet.get('dimensions', {}).get('total_cells', 0) for sheet in supervision_data.get('sheets_analysis', [])),
                file_info.get('file_hash', ''),
                supervision_type,
                self._extract_field_value(key_data.get('project_phase')),
                supervisor_name,
                construction_progress,
                quality_rating,
                json.dumps(supervision_data.get('raw_data', {}), ensure_ascii=False),
                json.dumps(supervision_data.get('cell_data', {}), ensure_ascii=False),
                json.dumps(supervision_data, ensure_ascii=False, default=str)
            ))
            
            supervision_id = cursor.lastrowid
            conn.commit()
            
            # 記錄到MCP記憶系統
            if self.mcp_available:
                self._record_supervision_to_mcp_memory(supervision_data, supervision_id)
            
            return supervision_id
    
    def query_supervision_reports(self, supervision_type: str = None, date_from: str = None, 
                                 date_to: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """查詢監造報表記錄"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            conditions = []
            params = []
            
            if supervision_type:
                conditions.append("supervision_type = ?")
                params.append(supervision_type)
            
            if date_from:
                conditions.append("report_date >= ?")
                params.append(date_from)
            
            if date_to:
                conditions.append("report_date <= ?")
                params.append(date_to)
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            
            query = f'''
                SELECT 
                    id, filename, supervision_type, report_date, supervisor_name,
                    construction_progress, quality_rating, created_at
                FROM supervision_reports 
                WHERE {where_clause}
                ORDER BY created_at DESC 
                LIMIT ?
            '''
            
            params.append(limit)
            cursor.execute(query, params)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def find_same_date_reports(self, target_date: str) -> Dict[str, List[Dict[str, Any]]]:
        """查找相同日期的監造和營造報表"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 查找監造報表
            cursor.execute('''
                SELECT id, filename, supervision_type, structure_hash, analysis_result
                FROM supervision_reports 
                WHERE report_date = ?
                ORDER BY created_at
            ''', (target_date,))
            supervision_reports = [dict(row) for row in cursor.fetchall()]
            
            # 查找營造報表
            cursor.execute('''
                SELECT id, source_file_name as filename, report_type, file_hash as structure_hash, analysis_result
                FROM report_data 
                WHERE fill_date = ? AND is_cover_sheet = FALSE
                ORDER BY imported_at
            ''', (target_date,))
            construction_reports = [dict(row) for row in cursor.fetchall()]
            
            return {
                'supervision_reports': supervision_reports,
                'construction_reports': construction_reports,
                'target_date': target_date
            }
    
    def save_diff_analysis(self, diff_data: Dict[str, Any]) -> int:
        """儲存差異分析結果"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO supervision_construction_diff (
                    target_date, supervision_report_id, construction_report_id,
                    diff_type, diff_severity, diff_details, similarity_score,
                    structure_changes, field_differences, data_inconsistencies
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                diff_data.get('target_date'),
                diff_data.get('supervision_report_id'),
                diff_data.get('construction_report_id'),
                diff_data.get('diff_type'),
                diff_data.get('diff_severity'),
                json.dumps(diff_data.get('diff_details', {}), ensure_ascii=False),
                diff_data.get('similarity_score'),
                json.dumps(diff_data.get('structure_changes', {}), ensure_ascii=False),
                json.dumps(diff_data.get('field_differences', {}), ensure_ascii=False),
                json.dumps(diff_data.get('data_inconsistencies', {}), ensure_ascii=False)
            ))
            
            diff_id = cursor.lastrowid
            conn.commit()
            return diff_id
    
    def _determine_supervision_type(self, filename: str, file_path: str = None) -> str:
        """智能判斷監造報表類型 - 整合TemplateAnalyzer"""
        
        # 優先使用MCP範本檢測
        if file_path and os.path.exists(file_path):
            try:
                # 使用MCP範本檢測器
                mcp_result = self.use_mcp_template_detection(file_path)
                if mcp_result.get('template_type') != '未知' and mcp_result.get('confidence', 0) > 0.7:
                    print(f"🔧 MCP檢測結果: {mcp_result.get('template_type')} (信心度: {mcp_result.get('confidence'):.2f})")
                    return mcp_result.get('template_type')
                
                # 備用：使用現有的TemplateAnalyzer
                from ..analysis.enhanced_template_analyzer import EnhancedTemplateAnalyzer
                analyzer = EnhancedTemplateAnalyzer()
                
                # 使用內容分析判斷類型
                template_spec = analyzer.analyze_template_from_file(file_path)
                if template_spec and template_spec.get('template_type') != '未知':
                    return template_spec.get('template_type')
                    
            except Exception as e:
                print(f"⚠️ 智能分析失敗，使用備用方法: {e}")
        
        # 備用方法：檔案名稱判斷（保持向後相容）
        filename_lower = filename.lower()
        
        # 營造報表判斷
        if ('營造' in filename or 'construction' in filename_lower or 
            ('_write' in filename_lower and '營造' in filename)):
            if '日報' in filename or 'daily' in filename_lower:
                return '營造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '營造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '營造月報'
            else:
                return '營造日報'  # 預設
        
        # 監造報表判斷
        elif ('監造' in filename or 'supervision' in filename_lower):
            if '日報' in filename or 'daily' in filename_lower:
                return '監造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '監造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '監造月報'
            else:
                return '監造日報'  # 預設
        
        # 路徑判斷（最後備用）
        elif '/營造日周月報表/' in filename or '\\營造日周月報表\\' in filename:
            return '營造日報'
        elif '/監造日周月報表/' in filename or '\\監造日周月報表\\' in filename:
            return '監造日報'
        else:
            return '未知' 
   
    # === 新增：完整資料驗證方法 ===
    
    def save_complete_excel_data(self, file_path: str, excel_data: Dict[str, Any]) -> bool:
        """儲存完整的Excel資料到資料庫"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                from pathlib import Path
                file_name = Path(file_path).name
                
                # 1. 儲存檔案元資料
                file_info = excel_data.get('file_info', {})
                cursor.execute('''
                    INSERT OR REPLACE INTO file_metadata (
                        file_name, file_path, file_size, file_hash, file_type,
                        created_date, modified_date, total_sheets, total_cells,
                        workbook_properties, custom_properties, report_type, report_date,
                        processing_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    file_name,
                    file_path,
                    file_info.get('file_size', 0),
                    file_info.get('file_hash', ''),
                    file_info.get('file_type', ''),
                    file_info.get('created_date'),
                    file_info.get('modified_date'),
                    len(excel_data.get('sheets', [])),
                    excel_data.get('total_cells', 0),
                    json.dumps(file_info.get('workbook_properties', {})),
                    json.dumps(file_info.get('custom_properties', {})),
                    excel_data.get('report_type', ''),
                    excel_data.get('report_date'),
                    'processing'
                ))
                
                # 2. 儲存每個工作表的結構資訊
                for sheet_data in excel_data.get('sheets', []):
                    cursor.execute('''
                        INSERT OR REPLACE INTO sheet_structure (
                            file_name, sheet_name, sheet_index, total_rows, total_columns,
                            used_range, max_row, max_column, sheet_properties,
                            print_settings, protection_info
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        file_name,
                        sheet_data.get('sheet_name', ''),
                        sheet_data.get('sheet_index', 0),
                        sheet_data.get('total_rows', 0),
                        sheet_data.get('total_columns', 0),
                        sheet_data.get('used_range', ''),
                        sheet_data.get('max_row', 0),
                        sheet_data.get('max_column', 0),
                        json.dumps(sheet_data.get('sheet_properties', {})),
                        json.dumps(sheet_data.get('print_settings', {})),
                        json.dumps(sheet_data.get('protection_info', {}))
                    ))
                    
                    # 3. 儲存每個儲存格的完整資料
                    for cell_data in sheet_data.get('cells', []):
                        cursor.execute('''
                            INSERT OR REPLACE INTO complete_cell_data (
                                file_name, sheet_name, row_index, column_index, cell_address,
                                cell_value, cell_type, cell_format, cell_style, font_info,
                                alignment_info, border_info, fill_info, is_merged, merge_range,
                                formula, hyperlink, comment
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            file_name,
                            sheet_data.get('sheet_name', ''),
                            cell_data.get('row', 0),
                            cell_data.get('column', 0),
                            cell_data.get('address', ''),
                            cell_data.get('value', ''),
                            cell_data.get('type', ''),
                            json.dumps(cell_data.get('format', {})),
                            json.dumps(cell_data.get('style', {})),
                            json.dumps(cell_data.get('font', {})),
                            json.dumps(cell_data.get('alignment', {})),
                            json.dumps(cell_data.get('border', {})),
                            json.dumps(cell_data.get('fill', {})),
                            cell_data.get('is_merged', False),
                            cell_data.get('merge_range', ''),
                            cell_data.get('formula', ''),
                            cell_data.get('hyperlink', ''),
                            cell_data.get('comment', '')
                        ))
                
                # 更新處理狀態
                cursor.execute('''
                    UPDATE file_metadata 
                    SET processing_status = 'completed' 
                    WHERE file_name = ?
                ''', (file_name,))
                
                conn.commit()
                print(f"✅ 完整Excel資料已儲存: {file_name}")
                return True
                
        except Exception as e:
            print(f"❌ 儲存Excel資料失敗: {str(e)}")
            return False
    
    def get_complete_excel_data(self, file_name: str) -> Optional[Dict[str, Any]]:
        """從資料庫讀取完整的Excel資料"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # 1. 讀取檔案元資料
                cursor.execute('''
                    SELECT * FROM file_metadata WHERE file_name = ?
                ''', (file_name,))
                
                file_row = cursor.fetchone()
                if not file_row:
                    return None
                
                file_info = dict(file_row)
                
                # 2. 讀取工作表結構
                cursor.execute('''
                    SELECT * FROM sheet_structure 
                    WHERE file_name = ? 
                    ORDER BY sheet_index
                ''', (file_name,))
                
                sheet_rows = cursor.fetchall()
                sheets = []
                
                for sheet_row in sheet_rows:
                    sheet_info = dict(sheet_row)
                    
                    # 3. 讀取該工作表的所有儲存格資料
                    cursor.execute('''
                        SELECT * FROM complete_cell_data 
                        WHERE file_name = ? AND sheet_name = ?
                        ORDER BY row_index, column_index
                    ''', (file_name, sheet_info['sheet_name']))
                    
                    cell_rows = cursor.fetchall()
                    cells = [dict(cell_row) for cell_row in cell_rows]
                    
                    sheet_info['cells'] = cells
                    sheets.append(sheet_info)
                
                return {
                    'file_info': file_info,
                    'sheets': sheets,
                    'total_cells': sum(len(sheet['cells']) for sheet in sheets)
                }
                
        except Exception as e:
            print(f"❌ 讀取Excel資料失敗: {str(e)}")
            return None
    
    def save_validation_result(self, validation_result: Dict[str, Any]) -> int:
        """儲存驗證結果"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 儲存驗證結果
                cursor.execute('''
                    INSERT INTO validation_results (
                        file_name, validation_type, original_file_path, rebuilt_file_path,
                        total_cells, different_cells, accuracy_score, processing_time,
                        validation_details, differences_summary, validation_status, error_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    validation_result.get('file_name', ''),
                    validation_result.get('validation_type', ''),
                    validation_result.get('original_file_path', ''),
                    validation_result.get('rebuilt_file_path', ''),
                    validation_result.get('total_cells', 0),
                    validation_result.get('different_cells', 0),
                    validation_result.get('accuracy_score', 0.0),
                    validation_result.get('processing_time', 0.0),
                    json.dumps(validation_result.get('validation_details', {})),
                    json.dumps(validation_result.get('differences_summary', {})),
                    validation_result.get('validation_status', 'completed'),
                    validation_result.get('error_message', '')
                ))
                
                validation_id = cursor.lastrowid
                
                # 儲存詳細的儲存格差異
                for diff in validation_result.get('cell_differences', []):
                    cursor.execute('''
                        INSERT INTO cell_differences (
                            validation_id, sheet_name, row_index, column_index, cell_address,
                            original_value, rebuilt_value, original_format, rebuilt_format,
                            difference_type, severity
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        validation_id,
                        diff.get('sheet_name', ''),
                        diff.get('row_index', 0),
                        diff.get('column_index', 0),
                        diff.get('cell_address', ''),
                        diff.get('original_value', ''),
                        diff.get('rebuilt_value', ''),
                        diff.get('original_format', ''),
                        diff.get('rebuilt_format', ''),
                        diff.get('difference_type', ''),
                        diff.get('severity', '')
                    ))
                
                conn.commit()
                
                # 記錄到MCP記憶系統
                if self.mcp_available:
                    self._record_validation_to_mcp_memory(validation_result, validation_id)
                
                return validation_id
                
        except Exception as e:
            print(f"❌ 儲存驗證結果失敗: {str(e)}")
            return 0
    
    def get_validation_statistics(self) -> Dict[str, Any]:
        """獲取驗證統計資訊"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 總驗證次數
                cursor.execute("SELECT COUNT(*) FROM validation_results")
                total_validations = cursor.fetchone()[0]
                
                # 成功驗證次數
                cursor.execute("SELECT COUNT(*) FROM validation_results WHERE validation_status = 'completed'")
                successful_validations = cursor.fetchone()[0]
                
                # 平均準確度
                cursor.execute("SELECT AVG(accuracy_score) FROM validation_results WHERE accuracy_score > 0")
                avg_accuracy = cursor.fetchone()[0] or 0
                
                # 總處理檔案數
                cursor.execute("SELECT COUNT(*) FROM file_metadata")
                total_files = cursor.fetchone()[0]
                
                # 總儲存格數
                cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
                total_cells = cursor.fetchone()[0]
                
                return {
                    'total_validations': total_validations,
                    'successful_validations': successful_validations,
                    'success_rate': (successful_validations / total_validations * 100) if total_validations > 0 else 0,
                    'average_accuracy': round(avg_accuracy, 4),
                    'total_files': total_files,
                    'total_cells': total_cells
                }
                
        except Exception as e:
            print(f"❌ 獲取驗證統計資訊失敗: {str(e)}")
            return {}    

    # === MCP系統整合方法 ===
    
    def _ensure_mcp_tools_initialized(self):
        """確保MCP工具已初始化（延遲初始化）"""
        if not self.mcp_available or self._mcp_tools_initialized:
            return
        
        try:
            from MCP_Toolbox.tools.template_detector import TemplateDetector
            # 注意：暫時跳過RealDataAnalyzer以避免循環依賴
            # from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
            
            self.template_detector = TemplateDetector()
            # self.data_analyzer = RealDataAnalyzer()  # 暫時註解
            self.data_analyzer = None  # 暫時設為None
            
            self._mcp_tools_initialized = True
            print("🔧 MCP工具延遲初始化完成")
            
        except Exception as e:
            print(f"⚠️ MCP工具延遲初始化失敗: {e}")
            self.template_detector = None
            self.data_analyzer = None
    
    def _record_to_mcp_memory(self, analysis_result: Dict[str, Any], record_id: int):
        """記錄分析結果到MCP記憶系統"""
        if not self.mcp_available:
            return
        
        try:
            file_info = analysis_result.get('file_info', {})
            key_data = analysis_result.get('key_data', {})
            
            memory_content = f"""
📊 報表分析完成:
- 檔案: {file_info.get('filename', '未知')}
- 類型: {analysis_result.get('report_type', '未知')}
- 工作表數: {len(analysis_result.get('sheets_analysis', []))}
- 品質分數: {analysis_result.get('quality_score', 0)}
- 資料庫ID: {record_id}
- 處理時間: {datetime.now().isoformat()}

關鍵資料:
- 填報日期: {self._extract_field_value(key_data.get('fill_date'))}
- 負責人: {self._extract_field_value(key_data.get('responsible_person'))}
- 專案名稱: {self._extract_field_value(key_data.get('project_name'))}
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'report_analysis',
                    'filename': file_info.get('filename'),
                    'report_type': analysis_result.get('report_type'),
                    'record_id': record_id,
                    'quality_score': analysis_result.get('quality_score', 0),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print(f"📝 已記錄到MCP記憶: {file_info.get('filename')}")
            
        except Exception as e:
            print(f"⚠️ MCP記憶記錄失敗: {str(e)}")
    
    def _record_supervision_to_mcp_memory(self, supervision_data: Dict[str, Any], supervision_id: int):
        """記錄監造報表到MCP記憶系統"""
        if not self.mcp_available:
            return
        
        try:
            file_info = supervision_data.get('file_info', {})
            key_data = supervision_data.get('key_data', {})
            
            memory_content = f"""
🏗️ 監造報表處理完成:
- 檔案: {file_info.get('filename', '未知')}
- 類型: {supervision_data.get('supervision_type', '未知')}
- 報表日期: {supervision_data.get('report_date', '未知')}
- 監造ID: {supervision_id}
- 處理時間: {datetime.now().isoformat()}

監造資訊:
- 監造人員: {self._extract_field_value(key_data.get('supervisor_name'))}
- 施工進度: {self._extract_field_value(key_data.get('construction_progress'))}
- 品質評分: {self._extract_field_value(key_data.get('quality_rating'))}
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'supervision_report',
                    'filename': file_info.get('filename'),
                    'supervision_type': supervision_data.get('supervision_type'),
                    'supervision_id': supervision_id,
                    'report_date': supervision_data.get('report_date'),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print(f"📝 已記錄監造報表到MCP記憶: {file_info.get('filename')}")
            
        except Exception as e:
            print(f"⚠️ MCP監造記憶記錄失敗: {str(e)}")
    
    def _record_validation_to_mcp_memory(self, validation_result: Dict[str, Any], validation_id: int):
        """記錄驗證結果到MCP記憶系統"""
        if not self.mcp_available:
            return
        
        try:
            memory_content = f"""
✅ 資料驗證完成:
- 檔案: {validation_result.get('file_name', '未知')}
- 驗證類型: {validation_result.get('validation_type', '未知')}
- 總儲存格數: {validation_result.get('total_cells', 0)}
- 差異儲存格數: {validation_result.get('different_cells', 0)}
- 準確度: {validation_result.get('accuracy_score', 0):.4f}
- 處理時間: {validation_result.get('processing_time', 0):.2f}秒
- 驗證ID: {validation_id}
- 驗證時間: {datetime.now().isoformat()}

驗證狀態: {validation_result.get('validation_status', '未知')}
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'data_validation',
                    'filename': validation_result.get('file_name'),
                    'validation_type': validation_result.get('validation_type'),
                    'validation_id': validation_id,
                    'accuracy_score': validation_result.get('accuracy_score', 0),
                    'validation_status': validation_result.get('validation_status'),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print(f"📝 已記錄驗證結果到MCP記憶: {validation_result.get('file_name')}")
            
        except Exception as e:
            print(f"⚠️ MCP驗證記憶記錄失敗: {str(e)}")
    
    def get_mcp_memory_summary(self) -> Dict[str, Any]:
        """獲取MCP記憶摘要"""
        if not self.mcp_available:
            return {'error': 'MCP系統不可用'}
        
        try:
            # 這裡可以實作從MCP記憶系統獲取摘要的邏輯
            return {
                'mcp_available': True,
                'memory_system_active': True,
                'last_update': datetime.now().isoformat()
            }
        except Exception as e:
            return {'error': f'獲取MCP記憶摘要失敗: {str(e)}'}
    
    def use_mcp_template_detection(self, file_path: str) -> Dict[str, Any]:
        """使用MCP範本檢測"""
        if not self.mcp_available:
            return {'template_type': '未知', 'confidence': 0.0}
        
        # 確保MCP工具已初始化
        self._ensure_mcp_tools_initialized()
        
        if not self.template_detector:
            return {'template_type': '未知', 'confidence': 0.0}
        
        try:
            # 使用MCP範本檢測器
            # 注意：TemplateDetector主要用於批量檢測，這裡提供基本檢測
            import os
            if os.path.exists(file_path):
                # 簡單的檔案類型判斷
                filename = os.path.basename(file_path)
                if '營造' in filename or 'construction' in filename.lower():
                    return {'template_type': '營造日報', 'confidence': 0.8}
                elif '監造' in filename or 'supervision' in filename.lower():
                    return {'template_type': '監造日報', 'confidence': 0.8}
                else:
                    return {'template_type': '未知', 'confidence': 0.5}
            else:
                return {'template_type': '未知', 'confidence': 0.0}
        except Exception as e:
            print(f"⚠️ MCP範本檢測失敗: {str(e)}")
            return {'template_type': '未知', 'confidence': 0.0}
    
    def use_mcp_data_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """使用MCP資料分析器"""
        if not self.mcp_available:
            return {'analysis_result': '無法分析'}
        
        # 確保MCP工具已初始化
        self._ensure_mcp_tools_initialized()
        
        if not self.data_analyzer:
            return {'analysis_result': 'MCP資料分析器暫時不可用（避免循環依賴）'}
        
        try:
            # 使用MCP資料分析器
            analysis_result = self.data_analyzer.analyze_data(data)
            return analysis_result
        except Exception as e:
            print(f"⚠️ MCP資料分析失敗: {str(e)}")
            return {'analysis_result': '分析失敗'}