#!/usr/bin/env python3
"""
資料庫結構適配器
為現有工具提供新舊資料結構的映射
遵循"不要重複造輪子"原則
"""

import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional

class DatabaseAdapter:
    """資料庫結構適配器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = Path(db_path)
        
        # 新舊表格映射
        self.table_mapping = {
            # 舊表格名 -> 新表格名
            "supervision_data": "reports",
            "construction_data": "reports", 
            "template_definitions": "templates",
            "complete_cell_data": "cell_data",
            "format_repository": "cell_formats"
        }
        
        # 欄位映射
        self.field_mapping = {
            "supervision_data": {
                "id": "id",
                "template_id": "template_id",
                "report_date": "report_date",
                "file_name": "files.file_name",  # 需要JOIN
                "sheet_name": "sheet_name",
                "cell_data": "supervision_details.supervision_content"  # 需要JOIN
            },
            "construction_data": {
                "id": "id",
                "template_id": "template_id", 
                "report_date": "report_date",
                "file_name": "files.file_name",  # 需要JOIN
                "sheet_name": "sheet_name",
                "material_data": "construction_details.material_data",  # 需要JOIN
                "personnel_data": "construction_details.personnel_data"  # 需要JOIN
            }
        }
    
    def get_supervision_data(self, conditions: str = "", params: tuple = ()) -> List[Dict]:
        """獲取監造資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    r.id,
                    r.template_id,
                    r.report_date,
                    f.file_name,
                    r.sheet_name,
                    sd.supervision_content as cell_data,
                    r.created_at
                FROM reports r
                JOIN files f ON f.id = r.file_id
                LEFT JOIN supervision_details sd ON sd.report_id = r.id
                WHERE r.report_type = 'supervision'
            """
            
            if conditions:
                query += f" AND {conditions}"
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取監造資料失敗: {e}")
            return []
    
    def get_construction_data(self, conditions: str = "", params: tuple = ()) -> List[Dict]:
        """獲取營造資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    r.id,
                    r.template_id,
                    r.report_date,
                    f.file_name,
                    r.sheet_name,
                    cd.material_data,
                    cd.personnel_data,
                    r.created_at
                FROM reports r
                JOIN files f ON f.id = r.file_id
                LEFT JOIN construction_details cd ON cd.report_id = r.id
                WHERE r.report_type = 'construction'
            """
            
            if conditions:
                query += f" AND {conditions}"
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取營造資料失敗: {e}")
            return []
    
    def get_template_definitions(self) -> List[Dict]:
        """獲取範本定義（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    id,
                    template_name,
                    template_type,
                    report_format,
                    created_at
                FROM templates
                WHERE is_active = 1
            """)
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取範本定義失敗: {e}")
            return []
    
    def get_cell_data(self, file_name: str = "", sheet_name: str = "") -> List[Dict]:
        """獲取儲存格資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    cd.id,
                    f.file_name,
                    r.sheet_name,
                    cd.cell_address,
                    cd.cell_value,
                    cf.font_info,
                    cf.fill_info,
                    cf.border_info,
                    cf.alignment_info,
                    cd.is_merged
                FROM cell_data cd
                JOIN reports r ON r.id = cd.report_id
                JOIN files f ON f.id = r.file_id
                LEFT JOIN cell_formats cf ON cf.report_id = cd.report_id 
                    AND cf.cell_address = cd.cell_address
                WHERE 1=1
            """
            
            params = []
            if file_name:
                query += " AND f.file_name = ?"
                params.append(file_name)
            if sheet_name:
                query += " AND r.sheet_name = ?"
                params.append(sheet_name)
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取儲存格資料失敗: {e}")
            return []
    
    def insert_report_data(self, file_name: str, sheet_name: str, 
                          report_type: str, report_date: str,
                          template_id: int = None, **kwargs) -> int:
        """插入報表資料（新介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 確保檔案記錄存在
            cursor.execute("""
                INSERT OR IGNORE INTO files (file_name, original_name)
                VALUES (?, ?)
            """, (file_name, file_name))
            
            # 獲取file_id
            cursor.execute("SELECT id FROM files WHERE file_name = ?", (file_name,))
            file_id = cursor.fetchone()[0]
            
            # 插入報表記錄
            cursor.execute("""
                INSERT INTO reports 
                (file_id, sheet_name, report_type, report_date, template_id, 
                 project_name, responsible_person, quality_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (file_id, sheet_name, report_type, report_date, template_id,
                  kwargs.get('project_name'), kwargs.get('responsible_person'),
                  kwargs.get('quality_score')))
            
            report_id = cursor.lastrowid
            
            # 根據報表類型插入詳細資料
            if report_type == 'supervision':
                cursor.execute("""
                    INSERT INTO supervision_details 
                    (report_id, supervision_type, supervisor_name, 
                     construction_progress, quality_rating, supervision_content)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (report_id, kwargs.get('supervision_type'),
                      kwargs.get('supervisor_name'), kwargs.get('construction_progress'),
                      kwargs.get('quality_rating'), kwargs.get('supervision_content')))
            
            elif report_type == 'construction':
                cursor.execute("""
                    INSERT INTO construction_details 
                    (report_id, contractor_name, material_data, 
                     personnel_data, construction_content)
                    VALUES (?, ?, ?, ?, ?)
                """, (report_id, kwargs.get('contractor_name'),
                      kwargs.get('material_data'), kwargs.get('personnel_data'),
                      kwargs.get('construction_content')))
            
            conn.commit()
            conn.close()
            
            return report_id
            
        except Exception as e:
            print(f"❌ 插入報表資料失敗: {e}")
            return 0
    
    def get_reports_summary(self) -> Dict:
        """獲取報表摘要統計"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 統計各類型報表數量
            cursor.execute("""
                SELECT 
                    report_type,
                    COUNT(*) as count,
                    MIN(report_date) as earliest_date,
                    MAX(report_date) as latest_date
                FROM reports
                GROUP BY report_type
            """)
            
            type_stats = {}
            for row in cursor.fetchall():
                type_stats[row[0]] = {
                    "count": row[1],
                    "earliest_date": row[2],
                    "latest_date": row[3]
                }
            
            # 統計檔案數量
            cursor.execute("SELECT COUNT(*) FROM files")
            file_count = cursor.fetchone()[0]
            
            # 統計範本數量
            cursor.execute("SELECT COUNT(*) FROM templates WHERE is_active = 1")
            template_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "file_count": file_count,
                "template_count": template_count,
                "report_types": type_stats,
                "total_reports": sum(stats["count"] for stats in type_stats.values())
            }
            
        except Exception as e:
            print(f"❌ 獲取報表摘要失敗: {e}")
            return {}

# 全域適配器實例
db_adapter = DatabaseAdapter()

# 便捷函數（向後相容）
def get_supervision_data(conditions: str = "", params: tuple = ()) -> List[Dict]:
    """獲取監造資料（相容舊介面）"""
    return db_adapter.get_supervision_data(conditions, params)

def get_construction_data(conditions: str = "", params: tuple = ()) -> List[Dict]:
    """獲取營造資料（相容舊介面）"""
    return db_adapter.get_construction_data(conditions, params)

def get_template_definitions() -> List[Dict]:
    """獲取範本定義（相容舊介面）"""
    return db_adapter.get_template_definitions()

def get_cell_data(file_name: str = "", sheet_name: str = "") -> List[Dict]:
    """獲取儲存格資料（相容舊介面）"""
    return db_adapter.get_cell_data(file_name, sheet_name)

if __name__ == "__main__":
    # 測試適配器
    print("🧪 測試資料庫適配器...")
    
    adapter = DatabaseAdapter()
    
    # 測試獲取監造資料
    supervision_data = adapter.get_supervision_data()
    print(f"監造資料: {len(supervision_data)} 筆")
    
    # 測試獲取營造資料
    construction_data = adapter.get_construction_data()
    print(f"營造資料: {len(construction_data)} 筆")
    
    # 測試獲取範本定義
    templates = adapter.get_template_definitions()
    print(f"範本定義: {len(templates)} 個")
    
    # 測試獲取報表摘要
    summary = adapter.get_reports_summary()
    print(f"報表摘要: {summary}")
    
    print("✅ 資料庫適配器測試完成")
